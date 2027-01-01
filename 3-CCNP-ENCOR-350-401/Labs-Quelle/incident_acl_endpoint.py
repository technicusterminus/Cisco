"""Embedded CML guest. NAME, ADDRESSES and FLOWS are supplied by the lab."""
import errno
import re
import secrets
import selectors
import socket
import sys


_CONTROL = "\0encor-probe"


def _count(protocol, direction):
    """Include TCP SYNs even when the reverse path blocks the SYN-ACK."""
    header = protocol.title() + ":"
    key = direction + ("Segs" if protocol == "tcp" else "Datagrams")
    with open("/proc/net/snmp", encoding="ascii") as stats:
        for line in stats:
            if line.startswith(header):
                return int(next(stats).split()[line.split().index(key)])
    raise ValueError("Keine Empfangsstatistik")


def _port(sport, token):
    # Keep the separate listener on 64043 free.
    return sport or 49152 + int(token[:8], 16) % (64000 - 49152)


def _bound(proto, port):
    channel = socket.socket(socket.AF_INET, socket.SOCK_STREAM if proto == "tcp" else socket.SOCK_DGRAM)
    if proto == "tcp":
        channel.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if port == 443:
            # The service also initiates its own test connection from 443.
            channel.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
    channel.bind((ADDRESSES[NAME], port))
    return channel


def _exchange(flow, token, listeners):
    _, dst, proto, sport, dport = flow
    address = (ADDRESSES[dst], dport)
    if proto == "udp" and sport:
        listeners[proto, sport].sendto(token, address)
        return "sent"

    with _bound(proto, _port(sport, token)) as channel:
        channel.settimeout(0.8)
        try:
            channel.connect(address)
        except OSError as exc:
            # A local error alone never proves that a packet left this guest.
            if isinstance(exc, socket.timeout) or exc.errno in (
                    errno.EACCES, errno.EHOSTUNREACH, errno.ENETUNREACH):
                return "sent"
            raise
        channel.sendall(token)
        if proto == "tcp":
            with channel.makefile("rb") as stream:
                reply = stream.read(18)
        else:
            reply = channel.recv(128)
        return "reply" if reply == b"OK" + token else "invalid"


def _request(channel, key, last):
    proto, _ = key
    if proto == "tcp":
        conn, peer = channel.accept()
    else:
        conn = channel
    try:
        if proto == "tcp":
            conn.settimeout(1)
            with conn.makefile("rb") as stream:
                token = stream.read(16)
        else:
            token, peer = conn.recvfrom(128)
        if not re.fullmatch(b"[0-9a-f]{16}", token):
            return
        for i, (src, dst, kind, sport, dport) in FLOWS.items():
            if (dst == NAME and key == (kind, dport)
                    and peer == (ADDRESSES[src], _port(sport, token))):
                last[i] = token.decode("ascii")
                if proto == "tcp":
                    conn.sendall(b"OK" + token)
                elif not sport:
                    conn.sendto(b"OK" + token, peer)
                return
    finally:
        if proto == "tcp":
            conn.close()


def _command(request, serial, listeners, last):
    action, number, token = request.decode("ascii").split()
    index = int(number)
    flow = FLOWS[index]
    src, dst, proto, _, port = flow
    if not re.fullmatch("[0-9a-f]{16}", token):
        raise ValueError("Kennung")
    prefix = f"T3 {ADDRESSES[NAME]} {action} {number} {token} "
    if action == "send" and src == NAME:
        before = _count(proto, "Out")
        status = _exchange(flow, token.encode("ascii"), listeners)
        return prefix + f"{status} {_count(proto, 'Out') - before}"
    if action in ("pre", "post") and dst == NAME and (proto, port) in listeners:
        return prefix + f"{serial} {_count(proto, 'In')} {last.get(index, '-')}"
    raise ValueError("Kontakt")


def _serve():
    # Local control uses no IP, so it cannot change the measured IP counters.
    serial, listeners, last = secrets.token_hex(6), {}, {}
    events = selectors.DefaultSelector()
    for _, dst, proto, _, port in FLOWS.values():
        key = (proto, port)
        if dst == NAME and key not in listeners:
            channel = listeners[key] = _bound(proto, port)
            if proto == "tcp":
                channel.listen()
            events.register(channel, selectors.EVENT_READ, key)
    control = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    control.bind(_CONTROL)
    control.listen()
    events.register(control, selectors.EVENT_READ)
    while True:
        for key, _ in events.select():
            try:
                if key.data is None:
                    client, _ = control.accept()
                    with client:
                        client.settimeout(4)
                        response = _command(client.recv(128), serial, listeners, last)
                        client.sendall(response.encode("ascii"))
                else:
                    _request(key.fileobj, key.data, last)
            except (OSError, ValueError, KeyError):
                # Invalid or interrupted requests leave no usable evidence.
                continue


if __name__ == "__main__":
    if sys.argv[1:] == ["serve"]:
        _serve()
    else:
        with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as client:
            client.settimeout(5)
            client.connect(_CONTROL)
            client.sendall(" ".join(sys.argv[1:]).encode("ascii"))
            print(client.recv(128).decode("ascii"))
