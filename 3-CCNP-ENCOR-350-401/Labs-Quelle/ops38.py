"""Read-only SNMPv3 USM monitor for one isolated lab agent, SHA-1 authNoPriv."""
import hashlib
import hmac
import random
import socket
import time

SYSTEM = (1, 3, 6, 1, 2, 1, 1)
NAME = SYSTEM + (5, 0)
IFDESCR = (1, 3, 6, 1, 2, 1, 2, 2, 1, 2)
DIGEST = (1, 3, 6, 1, 6, 3, 15, 1, 1, 5, 0)
KEYS = {"A": b"Monitor38", "B": b"Retired38"}


def tlv(tag, data):
    n = len(data)
    length = bytes([n]) if n < 128 else b'\x82' + n.to_bytes(2, 'big')
    return bytes([tag]) + length + data


def seq(*parts):
    return tlv(48, b''.join(parts))


def integer(n):
    return tlv(2, n.to_bytes(n.bit_length() // 8 + 1, 'big'))


def string(data):
    return tlv(4, data)


def fields(data):
    parts = []
    while data:
        tag, size = data[:2]
        data = data[2:]
        if size >= 128:
            count = size - 128
            size = int.from_bytes(data[:count], 'big')
            data = data[count:]
        if size > len(data):
            raise ValueError("short BER")
        value, data = data[:size], data[size:]
        if tag in (48, 160, 161, 162, 168):
            value = fields(value)
        elif tag in (2, 65, 66, 67):
            value = int.from_bytes(value, 'big')
        elif tag == 6:
            oid, sub = [1, 3], 0
            for b in value[1:]:
                sub = (sub << 7) | (b & 127)
                if b < 128:
                    oid.append(sub)
                    sub = 0
            value = tuple(oid)
        elif tag >= 128:
            value = None
        parts.append(value)
    return parts


class Agent:
    def __init__(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.connect(("192.0.2.1", 161))
        self.sock.settimeout(3)
        self.engine, self.boots, self.clock = b"", 0, 0
        self.query(NAME, None)
        if not self.engine:
            raise RuntimeError("Engine discovery failed")
        self.keys = {}
        for label, password in KEYS.items():
            ku = hashlib.sha1((password * (1048576 // len(password) + 1))[:1048576]).digest()
            self.keys[label] = hashlib.sha1(ku + self.engine + ku).digest()

    def query(self, oid, profile, walk=False):
        # All requested OIDs start with 1.3 and have subidentifiers below 128.
        mid = random.randrange(1, 2**30)
        header = seq(integer(mid), integer(65507), string(bytes([5 if profile else 4])), integer(3))
        binding = seq(tlv(6, bytes([43, *oid[2:]])), tlv(5, b''))
        body = tlv(161 if walk else 160, integer(mid) + integer(0) + integer(0) + seq(binding))
        scoped = seq(string(self.engine), string(b""), body)
        def packet(auth):
            usm = seq(string(self.engine), integer(self.boots), integer(self.clock),
                      string(b"observer" if profile else b""), string(auth), string(b""))
            return seq(integer(3), header, string(usm), scoped)
        def sign(data):
            return hmac.new(self.keys[profile], data, "sha1").digest()[:12]
        self.sock.send(packet(sign(packet(bytes(12))) if profile else b""))
        raw = self.sock.recv(65535)
        version, response, usm, scoped = fields(raw)[0]
        if version != 3 or response[0] != mid:
            raise RuntimeError("Unexpected response ID")
        engine, boots, clock, username, auth, _ = fields(usm)[0]
        if not profile:
            self.engine, self.boots, self.clock = engine, boots, clock
            return
        reqid, status, _, bindings = scoped[2]
        key, value = bindings[0]
        if key == DIGEST and not auth:
            return key, "wrongDigest REPORT"
        if (status or reqid != mid or engine != self.engine or username != b"observer"
                or len(auth) != 12 or not hmac.compare_digest(auth, sign(raw.replace(auth, bytes(12), 1)))):
            raise RuntimeError(f"USM or PDU error: {key} status={status}")
        self.boots, self.clock = boots, clock
        return key, value


def measure(agent, profile, instance, subtree):
    oid = SYSTEM + (5,) + ((0,) if instance == "0" else ())
    key, name = agent.query(oid, profile)
    print("GET", key, name if name is not None else "noSuchInstance/object")
    correct_name = key == oid and key_name_ok(key, name)
    if key == DIGEST:
        return False, False
    root = current = IFDESCR if subtree == "ifDescr" else SYSTEM
    rows = []
    for _ in range(24):
        key, value = agent.query(current, profile, walk=True)
        if key[:len(root)] != root or value is None or key <= current:
            break
        print("WALK", key, value)
        rows.append(value)
        current = key
    return (correct_name, root == IFDESCR and
            {b"GigabitEthernet1", b"Loopback38", b"Loopback39"}.issubset(rows))


def key_name_ok(oid, value):
    return oid == NAME and value in (b"CSR1", b"CSR1.lab.local")


def exercise():
    agent = Agent()
    fault = random.choice(["profile", "instance", "subtree", "clean"])
    values = ["B" if fault == "profile" else "A", "none" if fault == "instance" else "0",
              "system" if fault == "subtree" else "ifDescr"]
    print("Ticket · sysName.0 = CSR1[.lab.local] · ifDescr = GigabitEthernet1 + Loopback38 + Loopback39")
    print("Active profile / instance / subtree", *values)
    try:
        measure(agent, *values)
    except socket.timeout:
        print("Timeout • UDP/161. Check CSR1 / show snmp user / show snmp")
    start = time.monotonic()
    diagnosis = input("Abweichung / mismatch [profile/instance/subtree/clean] > ").strip()
    choice = input("Profil / instance / subtree [A|B 0|none ifDescr|system] > ").split()
    if len(choice) != 3 or any(v not in options for v, options in zip(
            choice, [KEYS, ["0", "none"], ["ifDescr", "system"]])):
        print("Format • 3 values separated by spaces")
        return
    name, table = measure(agent, *choice)
    if not (name and table):
        print("FAIL • GET", name, "WALK", table)
        return
    try:
        key, result = agent.query(NAME, "B")
        rejected = key == DIGEST
        print("B", key, result)
    except socket.timeout:
        rejected = False
        print("B timeout • INCOMPLETE / Gegenprobe wiederholen, kein Ursachenbeweis")
    healthy = key_name_ok(*agent.query(NAME, "A"))
    results = {"diagnosis": diagnosis == fault, "GET": name, "WALK": table,
               "B no data": rejected, "A recheck": healthy}
    print(results, "PASS" if all(results.values()) else "FAIL",
          round(time.monotonic() - start), "s / 900 s")


if __name__ == "__main__":
    try:
        exercise()
    except (OSError, RuntimeError, ValueError, IndexError) as exc:
        print("INCOMPLETE", exc, "Check ping, UDP/161, OBS and observer.")
