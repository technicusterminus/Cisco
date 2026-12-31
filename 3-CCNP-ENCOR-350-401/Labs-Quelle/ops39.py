"""OPS • NETCONF 1.0 over the Ubuntu OpenSSH client."""
import random
import signal
import subprocess
import time
import xml.etree.ElementTree as ET

NC = "urn:ietf:params:xml:ns:netconf:base:1.0"
XE = "http://cisco.com/ns/yang/Cisco-IOS-XE-native"
END = b"]]>]]>"
CAP = "urn:ietf:params:netconf:base:1.0"
HELLO = f'<hello xmlns="{NC}"><capabilities><capability>{CAP}</capability></capabilities></hello>'
FILTER = f'<native xmlns="{XE}"><interface><Loopback/></interface></native>'
READ = f'<get-config><source><running/></source><filter type="subtree">{FILTER}</filter></get-config>'


def edit(number, value):
    return (f'<edit-config><target><running/></target><config><native xmlns="{XE}">'
            f'<interface><Loopback><name>{number}</name><description>{value}</description>'
            '</Loopback></interface></native></config></edit-config>')


def rpc(session, text):
    signal.alarm(60)
    session.stdin.write(text.encode() + END)
    session.stdin.flush()
    raw = bytearray()
    while not raw.endswith(END):
        chunk = session.stdout.read(1)
        if not chunk:
            raise RuntimeError("SSH disconnected. Check RSA, AAA, TCP/830.")
        raw += chunk
    signal.alarm(0)
    root = ET.fromstring(raw[:-len(END)].strip())
    if root.find(f'{{{NC}}}rpc-error') is not None:
        raise RuntimeError(ET.tostring(root, encoding="unicode"))
    return root


def state(reply):
    found = {}
    for lo in reply.iter(f'{{{XE}}}Loopback'):
        key = lo.findtext(f'{{{XE}}}name')
        address = lo.findtext(f'.//{{{XE}}}primary/{{{XE}}}address')
        if key in found:
            raise RuntimeError("Ambiguous Loopback name")
        found[key] = (lo.findtext(f'{{{XE}}}description'), address)
    if any(not all(found.get(i, (None,))) for i in ['38', '39']):
        raise RuntimeError("Missing Loopback name/description/IP. Check get-config and CSR1.")
    return found


def exercise(session):
    def request(mid, body):
        return rpc(session, f'<rpc xmlns="{NC}" message-id="{mid}">{body}</rpc>')
    hello = rpc(session, HELLO)
    caps = [x.text for x in hello.iter(f'{{{NC}}}capability')]
    print("hello", [c for c in caps if c in [CAP, "urn:ietf:params:netconf:capability:writable-running:1.0"]])
    if "urn:ietf:params:netconf:capability:writable-running:1.0" not in caps:
        raise RuntimeError("Server lacks :writable-running")
    print("get-config → running", FILTER)
    before = state(request(1, READ))
    print("Loopback → description, IPv4", before)
    target, control = random.sample(['38', '39'], 2)
    name = "SITE-" + str(random.randrange(100, 1000))
    while name == before[target][0]:
        name = "SITE-" + str(random.randrange(100, 1000))
    fault = random.choice(['key', 'leaf', 'clean'])
    number = control if fault == 'key' else target
    value = "SITE-000" if fault == 'leaf' else name
    print(f"Ticket · Loopback{target} → description {name} · KEEP all IPv4 + Loopback{control}")
    print("Entwurf / proposal", edit(number, value))
    start = time.monotonic()
    diagnosis = input("Abweichung / mismatch [key/leaf/clean] > ").strip()
    key = input("Loopback name [38/39] > ").strip()
    leaf = input("description [SITE-nnn] > ").strip()
    if diagnosis != fault:
        print("FAIL • Diagnose erneut prüfen / wrong diagnosis, write blocked.")
        return
    if (key, leaf) != (target, name):
        print("FAIL • Scope or value mismatch. Keine Änderung / write blocked.")
        return
    print("TX", edit(key, leaf))
    reply = request(2, edit(key, leaf))
    ok = reply.find(f'{{{NC}}}ok') is not None
    after = state(request(3, READ))
    print("get-config → running", after)
    results = {"diagnosis": diagnosis == fault, "edit-config <ok/>": ok,
               "target": after.get(target) == (name, before[target][1]),
               "control": {k: v for k, v in after.items() if k != target} ==
                          {k: v for k, v in before.items() if k != target}}
    print(results, "PASS" if all(results.values()) else "FAIL",
          round(time.monotonic() - start), "s / 900 s")
    request(4, "<close-session/>")


if __name__ == "__main__":
    def timeout(*_):
        raise TimeoutError("NETCONF reply timeout")
    signal.signal(signal.SIGALRM, timeout)
    print("SSH → CSR1 / admin · Lab#2026! · NETCONF TCP/830")
    with subprocess.Popen(["ssh", "-T", "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=30",
                           "-o", "StrictHostKeyChecking=accept-new", "-s", "-p", "830",
                           "admin@192.0.2.1", "netconf"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as process:
        try:
            exercise(process)
        except (RuntimeError, OSError, ET.ParseError) as exc:
            print("INCOMPLETE", exc)
        finally:
            signal.alarm(0)
            process.terminate()
