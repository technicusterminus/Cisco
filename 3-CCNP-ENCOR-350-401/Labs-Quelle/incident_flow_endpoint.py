"""Embedded T05 endpoint. Only the four lab IPs and loopback are used."""
import re
import select
import secrets
import socket
import struct
import sys
import time

# LAB_SETTINGS

CONTROL = ("127.0.0.1", 52777)
ORDERS = 10
DENIED = 3


def decode(packet, exporter, templates):
    """RFC 3954 subset for ORDER-V4. A bad datagram cannot install templates."""
    version, count, _, _, _, domain = struct.unpack_from("!HHIIII", packet)
    if version != 9 or not count:
        raise ValueError
    learned, rows = {}, []
    offset, total = 20, 0
    while offset < len(packet):
        kind, length = struct.unpack_from("!HH", packet, offset)
        if length <= 4 or offset + length > len(packet):
            raise ValueError
        data = packet[offset + 4:offset + length]
        offset += length
        if kind == 0:
            while data:
                ident, size = struct.unpack_from("!HH", data)
                end = 4 + 4 * size
                if ident < 256 or not size or end > len(data):
                    raise ValueError
                fields = tuple(struct.iter_unpack("!HH", data[4:end]))
                widths = dict(fields)
                required = {8: 4, 12: 4, 4: 1, 7: 2, 11: 2, 1: 8, 2: 8}
                if (len(widths) != size or 0 in widths.values()
                        or not required.items() <= widths.items()):
                    raise ValueError
                learned[exporter, domain, ident] = fields
                total += 1
                data = data[end:]
        else:
            key = exporter, domain, kind
            fields = learned.get(key) or templates.get(key)
            if not fields:
                raise ValueError
            width = sum(n for _, n in fields)
            records, pad = divmod(len(data), width)
            if not records or pad > 3 or any(data[records * width:]):
                raise ValueError
            for _ in range(records):
                row = {}
                for field, n in fields:
                    row[field] = int.from_bytes(data[:n], "big")
                    data = data[n:]
                rows.append(row)
            total += records
    if total != count:
        raise ValueError
    templates.update(learned)
    return rows


def order(token, number):
    # Vary the byte total too. NetFlow does not export the application nonce.
    size = 64 + int(token[:4], 16) % 512
    return (token.encode() + bytes([number])).ljust(size, b".")


class Endpoint:
    def __init__(self, role, net, archive_port):
        self.role = role
        self.label = f"{role} {net} {archive_port}"
        self.client = net + ".10.11"
        self.targets = {"APP": (net + ".20.22", 6000), "NOW": (net + ".30.40", 2055),
                        "HISTORY": (net + ".40.50", archive_port)}
        self.exporters = (net + ".255.11", net + ".255.22")
        self.token = None
        self.port = 20000 + secrets.randbelow(10000)

    def receive(self, data, peer):
        if not self.token:
            return
        if self.role == "APP":
            if peer == (self.client, self.port):
                self.received += 1
                if data in self.expected:
                    self.expected.remove(data)
            return
        source = peer[0]
        if source not in self.exporters:
            if data == self.token.encode():
                self.leaks += 1
            return
        try:
            rows = decode(data, source, self.templates)
        except (ValueError, struct.error):
            return
        for row in rows:
            if (row[8], row[12], row[4], row[7], row[11]) != self.flow:
                continue
            index = self.exporters.index(source)
            # One expired record per exporter. Reject duplicates and split bursts.
            if self.feeds[index] == 0 and (row[2], row[1]) == self.totals:
                self.feeds[index] = 1
            else:
                self.feeds[index] = -1

    def command(self, message):
        action, token, *args = message.split()
        if not re.fullmatch("[0-9a-f]{16}", token):
            raise ValueError
        if self.role == "CLIENT" and action == "warm":
            self.port = 20000 + (self.port + 1) % 10000
            self.token = token
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.bind((self.client, 51001))
                for _ in range(3):
                    for target in self.targets.values():
                        sock.sendto(b"warm", target)
                    time.sleep(0.25)
            return str(self.port)
        if self.role != "CLIENT" and action == "arm":
            port, = args
            if not 20000 <= int(port) < 30000:
                raise ValueError
            self.port, self.token = int(port), token
            self.expected = {order(token, i) for i in range(ORDERS)}
            self.received = self.leaks = 0
            self.templates, self.feeds = {}, [0, 0]
            src, dst = (int.from_bytes(socket.inet_aton(ip), "big")
                        for ip in (self.client, self.targets["APP"][0]))
            self.flow = src, dst, 17, self.port, 6000
            self.totals = ORDERS, ORDERS * (28 + len(order(token, 0)))
            return str(self.port)
        if token != self.token:
            raise ValueError
        if self.role == "CLIENT" and action == "send":
            self.token = None
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.bind((self.client, self.port))
                for i in range(ORDERS):
                    sock.sendto(order(token, i), self.targets["APP"])
                    time.sleep(0.04)
                for name in ("NOW", "HISTORY"):
                    for _ in range(DENIED):
                        sock.sendto(token.encode(), self.targets[name])
            return str(self.port)
        if self.role != "CLIENT" and action == "check":
            if self.role == "APP":
                return f"{self.received} {len(self.expected)}"
            return f"{self.feeds[0]} {self.feeds[1]} {self.leaks}"
        raise ValueError


def serve(endpoint):
    # Only the local console helper can request a test. Lab-facing sockets
    # receive payloads but never interpret them as commands or send replies.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as control, \
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as listener:
        control.bind(CONTROL)
        sockets = [control]
        if endpoint.role != "CLIENT":
            listener.bind(endpoint.targets[endpoint.role])
            sockets.append(listener)
        while True:
            for sock in select.select(sockets, [], [])[0]:
                data, peer = sock.recvfrom(65535)
                if sock == listener:
                    endpoint.receive(data, peer)
                    continue
                try:
                    message = data.decode("ascii")
                    result = endpoint.command(message)
                    reply = " ".join([endpoint.label, *message.split()[:2], result])
                except (ValueError, OSError):
                    reply = "ERROR"
                control.sendto(reply.encode(), peer)


def main(role, net, port):
    if sys.argv[1:] == ["serve"]:
        serve(Endpoint(role, net, port))
    else:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(4)
            sock.connect(CONTROL)
            sock.send(" ".join(sys.argv[1:]).encode("ascii"))
            print(sock.recv(128).decode("ascii"))


if __name__ == "__main__":
    main(ROLE, NET, PORT)
