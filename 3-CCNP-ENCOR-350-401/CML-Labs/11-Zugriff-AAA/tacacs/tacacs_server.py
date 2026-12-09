#!/usr/bin/env python3
"""Kleiner TACACS+-Server für das ENCOR-Lab 11 (RFC 8907). Nur Python-Standardbibliothek.

Er beherrscht genau das, was das Lab braucht:
- Authentisierung ASCII (Username/Password im Dialog) und PAP
- Autorisierung des Exec-Starts mit `priv-lvl` aus der Benutzerliste
- Accounting (Start/Stop/Watchdog) mit Eintrag im Protokoll

Aufruf: python3 tacacs_server.py [--bind 0.0.0.0] [--port 49] [--key TacKey123] [--log /var/log/tacacs-mini.log]
Nur für das isolierte Übungslab gedacht.
"""
import argparse
import hashlib
import socketserver
import struct
import sys
import time

BENUTZER = {
    # Name: (Kennwort, Privilege Level)
    "netadmin": ("Tac#Admin2026", 15),
    "netops": ("Tac#Ops2026", 5),
}
GESPERRT = {"gesperrt"}  # existiert auch lokal auf R1, der Server lehnt ihn aber ab

AUTHEN, AUTHOR, ACCT = 1, 2, 3
PASS, FAIL, GETUSER, GETPASS, ERROR = 1, 2, 4, 5, 7
ASCII, PAP = 1, 2
LOGIN = 1

KEY = b"TacKey123"
LOG = None


def protokoll(text):
    zeile = time.strftime("%Y-%m-%d %H:%M:%S ") + text
    print(zeile, flush=True)
    if LOG:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(zeile + "\n")


def pad(session_id, version, seq, laenge):
    out, vorher = b"", b""
    basis = struct.pack("!I", session_id) + KEY + bytes([version, seq])
    while len(out) < laenge:
        vorher = hashlib.md5(basis + vorher).digest()
        out += vorher
    return out[:laenge]


def verschleiern(session_id, version, seq, body, flags):
    if flags & 0x01:  # TAC_PLUS_UNENCRYPTED_FLAG
        return body
    p = pad(session_id, version, seq, len(body))
    return bytes(a ^ b for a, b in zip(body, p))


class Verbindung(socketserver.BaseRequestHandler):
    def lies(self, n):
        daten = b""
        while len(daten) < n:
            teil = self.request.recv(n - len(daten))
            if not teil:
                raise ConnectionError
            daten += teil
        return daten

    def paket_lesen(self):
        kopf = self.lies(12)
        version, typ, seq, flags, sid, laenge = struct.unpack("!BBBBII", kopf)
        body = verschleiern(sid, version, seq, self.lies(laenge), flags)
        return version, typ, seq, flags, sid, body

    def senden(self, version, typ, seq, flags, sid, body):
        roh = verschleiern(sid, version, seq, body, flags)
        self.request.sendall(struct.pack("!BBBBII", version, typ, seq, flags, sid, len(roh)) + roh)

    def authen_antwort(self, kopf, seq, status, meldung=b"", noecho=False):
        version, typ, _, flags, sid = kopf
        body = struct.pack("!BBHH", status, 1 if noecho else 0, len(meldung), 0) + meldung
        self.senden(version, typ, seq, flags, sid, body)

    def pruefe(self, user, kennwort, rem):
        if user in GESPERRT:
            protokoll(f"AUTHEN REJECT user={user} von {rem}: gesperrt")
            return FAIL
        soll = BENUTZER.get(user)
        if soll and soll[0] == kennwort:
            protokoll(f"AUTHEN PASS user={user} von {rem}")
            return PASS
        protokoll(f"AUTHEN FAIL user={user} von {rem}: falsches Kennwort oder unbekannt")
        return FAIL

    def authen(self, version, seq, flags, sid, body):
        kopf = (version, AUTHEN, seq, flags, sid)
        aktion, _priv, art, _dienst, ul, pl, rl, dl = struct.unpack("!8B", body[:8])
        pos = 8
        user = body[pos:pos + ul].decode(errors="replace"); pos += ul
        pos += pl
        rem = body[pos:pos + rl].decode(errors="replace"); pos += rl
        daten = body[pos:pos + dl]
        if aktion != LOGIN:
            return self.authen_antwort(kopf, seq + 1, ERROR, b"Nur Login wird unterstuetzt")
        if art == PAP:
            return self.authen_antwort(kopf, seq + 1, self.pruefe(user, daten.decode(errors="replace"), rem))
        if art != ASCII:
            return self.authen_antwort(kopf, seq + 1, ERROR, b"Nur ASCII und PAP")
        seq += 1
        if not user:
            self.authen_antwort(kopf, seq, GETUSER, b"Username: ")
            _, _, seq, _, _, cont = self.paket_lesen()
            n = struct.unpack("!H", cont[:2])[0]
            user = cont[5:5 + n].decode(errors="replace")
            seq += 1
        self.authen_antwort(kopf, seq, GETPASS, b"Password: ", noecho=True)
        _, _, seq, _, _, cont = self.paket_lesen()
        n = struct.unpack("!H", cont[:2])[0]
        kennwort = cont[5:5 + n].decode(errors="replace")
        self.authen_antwort(kopf, seq + 1, self.pruefe(user, kennwort, rem))

    def argumente(self, body, pos, anzahl, laengen):
        args = []
        for l in laengen:
            args.append(body[pos:pos + l].decode(errors="replace"))
            pos += l
        return args

    def author(self, version, seq, flags, sid, body):
        _m, _p, _a, _s, ul, pl, rl, ac = struct.unpack("!8B", body[:8])
        laengen = list(body[8:8 + ac])
        pos = 8 + ac
        user = body[pos:pos + ul].decode(errors="replace"); pos += ul + pl + rl
        args = self.argumente(body, pos, ac, laengen)
        if user in GESPERRT or user not in BENUTZER:
            status, antwort = 0x10, []
        elif "service=shell" in args and any(a.startswith("cmd") and a in ("cmd=", "cmd*") for a in args):
            status, antwort = 0x01, [f"priv-lvl={BENUTZER[user][1]}"]
        else:
            status, antwort = 0x01, []
        protokoll(f"AUTHOR {'PASS' if status == 1 else 'FAIL'} user={user} args={args} -> {antwort}")
        enc = [a.encode() for a in antwort]
        out = struct.pack("!BBHH", status, len(enc), 0, 0) + bytes(len(a) for a in enc) + b"".join(enc)
        self.senden(version, AUTHOR, seq + 1, flags, sid, out)

    def acct(self, version, seq, flags, sid, body):
        fl, _m, _p, _a, _s, ul, pl, rl, ac = struct.unpack("!9B", body[:9])
        laengen = list(body[9:9 + ac])
        pos = 9 + ac
        user = body[pos:pos + ul].decode(errors="replace"); pos += ul
        port = body[pos:pos + pl].decode(errors="replace"); pos += pl
        rem = body[pos:pos + rl].decode(errors="replace"); pos += rl
        args = self.argumente(body, pos, ac, laengen)
        art = {0x02: "START", 0x04: "STOP", 0x08: "WATCHDOG"}.get(fl & 0x0E, hex(fl))
        protokoll(f"ACCT {art} user={user} port={port} von {rem} args={args}")
        self.senden(version, ACCT, seq + 1, flags, sid, struct.pack("!HHB", 0, 0, 1))

    def handle(self):
        try:
            while True:
                version, typ, seq, flags, sid, body = self.paket_lesen()
                if typ == AUTHEN:
                    self.authen(version, seq, flags, sid, body)
                elif typ == AUTHOR:
                    self.author(version, seq, flags, sid, body)
                elif typ == ACCT:
                    self.acct(version, seq, flags, sid, body)
                else:
                    return
        except (ConnectionError, struct.error, OSError):
            return


class Server(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main(argv=None):
    global KEY, LOG
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=49)
    ap.add_argument("--bind", default="0.0.0.0")
    ap.add_argument("--key", default="TacKey123")
    ap.add_argument("--log")
    a = ap.parse_args(argv)
    KEY, LOG = a.key.encode(), a.log
    with Server((a.bind, a.port), Verbindung) as srv:
        protokoll(f"TACACS+-Server lauscht auf TCP {a.port}")
        srv.serve_forever()


if __name__ == "__main__":
    sys.exit(main())
