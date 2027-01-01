"""Separate IOS and Ubuntu prompt handling on the CML serial console server."""
import re
import socket
import time

from pruefe_lab import CmlKonsole


_GUEST_PROMPT = re.compile(rb"(?:consoles>|login:|password:|[$#])\s*$", re.I)
_PROBE = re.compile(r"python3 /opt/probe\.py (?:(?:send|pre|post) \d+ [a-f0-9]{16}"
                    r"|(?:warm|check|send) [a-f0-9]{16}|arm [a-f0-9]{16} \d{5})")


class Console(CmlKonsole):
    def __init__(self, *args, guests, **kwargs):
        super().__init__(*args, **kwargs)
        self.guests = guests

    def _read(self, node, timeout=None):
        if node not in self.guests:
            return super()._read(node, timeout)
        channel = self.socks[node]
        channel.settimeout(0.35)
        until = time.monotonic() + (timeout or self.timeout)
        buf = b""
        while time.monotonic() < until:
            try:
                chunk = channel.recv(65535)
                if not chunk:
                    break
                buf += chunk
            except socket.timeout:
                if _GUEST_PROMPT.search(self._clean(buf)):
                    break
        return self._clean(buf).decode(errors="replace").replace("\r", "")

    def shell(self, node, cmd):
        if node not in self.guests or not _PROBE.fullmatch(cmd):
            raise ValueError("Unzulässige Gastmessung.")
        if node not in self.socks:
            self._connect(node)
            self._send(node, "")
            prompt = self._read(node, 12)
            for _ in range(3):
                if re.search(r"[$#]\s*$", prompt):
                    break
                if not re.search(r"(?:login|password):\s*$", prompt, re.I):
                    raise ValueError(f"{node} · Keine Ubuntu-Konsole.")
                self._send(node, "cisco")
                prompt = self._read(node, 15)
            if not re.search(r"[$#]\s*$", prompt):
                raise ValueError(f"{node} · Anmeldung fehlgeschlagen.")
            self._send(node, "systemctl is-active encor-probe")
            if not re.search(r"^active$", self._read(node, 10), re.M):
                raise ValueError(f"{node} · Dienst noch nicht aktiv.")
        # Distinguish echoed command, stdout and exit status, even on a narrow serial tty.
        self._send(node, "echo BEGIN; " + cmd + "; echo END-$?")
        text = self._read(node, 12)
        replies = re.findall(r"^BEGIN\n([^\n]+)\nEND-0$", text, re.M)
        if len(replies) != 1 or not re.search(r"[$#]\s*$", text):
            raise ValueError(f"{node} · Keine vollständige Antwort des Messdienstes.")
        return replies[0]
