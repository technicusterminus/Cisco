"""Offline AAA model accompanying ENCOR 11B. No sockets, commands or secrets."""
from dataclasses import dataclass, field


REMOTE = {"leser": 1, "technik": 15, "revision": 5}
LOCAL = {"reserve": 15}
EVENTS = ("ACCEPT", "REJECT", "TIMEOUT")
PHASES = ("LOGIN", "EXEC", "CMD")


@dataclass(frozen=True)
class Step:
    account: str
    online: bool
    bound: bool
    task: str
    command: bool = False


STEPS = (
    Step("technik", True, False, "Untersuche die erste Sitzung von technik. Erwartet wird Stufe 15."),
    Step("technik", True, True, "Binde die vorgesehene EXEC-Liste an VTY 0 bis 4. Prüfe technik in einer neuen Sitzung."),
    Step("leser", True, True, "Vergleiche die wirksame Stufe von leser mit technik."),
    Step("reserve", True, True, "Prüfe das gültige lokale Konto reserve bei erreichbarem Server."),
    Step("reserve", False, True, "Simuliere einen Serverausfall. Wiederhole denselben Anmeldeversuch."),
    Step("technik", False, True, "Prüfe technik während des Ausfalls. Bleibt ein zentraler Zugriff verfügbar?"),
    Step("reserve", True, True, "Stelle den Server wieder her und prüfe reserve erneut."),
    Step("revision", True, True, "Untersuche, an welcher Entscheidung das zentrale Konto revision scheitert."),
    Step("technik", True, True, "Melde technik an. Prüfe mit client show running-config die Befehlsrechte und danach die Stufe.", True),
)

HELP = """R1-Konsole bleibt immer offen. Alle Befehle wirken nur im Modell.
  task                           aktuellen Auftrag lesen
  show running-config            globale Listen und VTY-Bindungen lesen
  show aaa servers               Summen und Differenzen der aktuellen Probe
  server down | server up        Testausfall und Wiederherstellung
  client login NAME              neue VTY-Sitzung mit gültigem Testnachweis
  client show privilege          wirksame Stufe belegen
  client show running-config     geschützte Diagnose anfordern
  client exit                    nur die VTY-Sitzung beenden
  diagnose CODE                  Befund nach der Messung einreichen
  score | help | quit            Fortschritt, Hilfe, Modell verlassen
  configure terminal             isolierter IOS-Ausschnitt für die VTY-Liste
  end                            zurück zur R1-Konsole
Codes für die letzte Probe
  DEFAULT    Login erfolgreich, nur Standardrechte der Leitung
  CENTRAL1   zentrale Stufe 1       CENTRAL15   zentrale Stufe 15
  REJECT     Anmeldung zentral abgelehnt
  LOCAL15    lokale Anmeldung und lokale EXEC-Stufe 15
  NOLOCAL    kein lokales Konto bei ausgebliebener Antwort
  EXECFAIL   Anmeldung akzeptiert, Sitzungsstart verweigert
  CMDFAIL    Befehl abgelehnt, Sitzung bleibt bestehen"""


@dataclass
class Session:
    account: str
    level: int


@dataclass
class Trial:
    account: str
    online: bool
    bound: bool
    before: dict
    local_before: int
    result: str = ""
    evidence: set = field(default_factory=set)


class Model:
    def __init__(self):
        self.online = True
        self.bound = False
        self.mode = "exec"
        self.session = None
        self.trial = None
        self.totals = {(phase, event): 0 for phase in PHASES for event in EVENTS}
        self.local_hits = 0
        self.done = []

    @property
    def prompt(self):
        return {"exec": "R1#", "config": "R1(config)#", "line": "R1(config-line)#"}[self.mode]

    def task(self):
        if len(self.done) == len(STEPS):
            return "Abgeschlossen. Der Server ist wieder erreichbar. Beende die Test-Session mit client exit."
        return f"Auftrag {len(self.done)+1}/{len(STEPS)} · {STEPS[len(self.done)].task}"

    def _server(self, phase, allowed):
        event = ("ACCEPT" if allowed else "REJECT") if self.online else "TIMEOUT"
        self.totals[phase, event] += 1
        return event

    def _login(self, account):
        if self.session is not None:
            return "Es besteht noch eine Sitzung. Zuerst client exit."
        if account not in REMOTE and account not in LOCAL:
            return "Nur Modellkonten verwenden. Keine Zugangsdaten eingeben."
        self.trial = Trial(account, self.online, self.bound, self.totals.copy(), self.local_hits)
        answer = self._server("LOGIN", account in REMOTE)
        if answer == "REJECT":
            self.trial.result = "REJECT"
            return "CLIENT · Anmeldung abgelehnt."
        if answer == "TIMEOUT":
            self.local_hits += 1
            if account not in LOCAL:
                self.trial.result = "NOLOCAL"
                return "CLIENT · Anmeldung abgelehnt."
        if not self.bound:
            level, self.trial.result = 1, "DEFAULT"
        else:
            answer = self._server("EXEC", account in REMOTE and account != "revision")
            if answer == "REJECT":
                self.trial.result = "EXECFAIL"
                return "CLIENT · Anmeldung akzeptiert. EXEC-Sitzung verweigert."
            if answer == "TIMEOUT":
                # With this fixed model only the valid local account gets this far.
                level, self.trial.result = LOCAL[account], "LOCAL15"
            else:
                level = REMOTE[account]
                self.trial.result = f"CENTRAL{level}"
        self.session = Session(account, level)
        return "CLIENT · Anmeldung akzeptiert. EXEC-Sitzung auf R1 geöffnet."

    def _command(self):
        if self.session is None:
            return "CLIENT · Keine aktive Sitzung."
        if self.session.level < 15:
            return "CLIENT · Stufe 15 erforderlich."
        decision = self._server("CMD", False)
        # Evidence must be observed again after the attempted command.
        self.trial.evidence.clear()
        if decision == "REJECT":
            self.trial.result = "CMDFAIL"
        else:
            self.trial.result = "CMDTIMEOUT"
        return "CLIENT · Befehl verweigert. Sitzung bleibt geöffnet."

    def _statistics(self):
        base = self.trial.before if self.trial else self.totals
        lines = ["MODELL · TACACS+ · Gesamtwert (+ seit letztem client login)",
                 "          ACCEPT        REJECT        TIMEOUT"]
        for phase in PHASES:
            row = []
            for event in EVENTS:
                count = self.totals[phase, event]
                row.append(f"{count} (+{count-base[phase, event]})")
            lines.append(f"{phase:<10}" + "".join(f"{cell:<14}" for cell in row))
        attempts = self.local_hits - self.trial.local_before if self.trial else 0
        lines.append(f"Lokale Login-Prüfungen  {self.local_hits} (+{attempts})")
        if self.trial:
            self.trial.evidence.add("stats")
        return "\n".join(lines)

    def _diagnose(self, code):
        trial = self.trial
        if len(self.done) == len(STEPS):
            return self.task()
        step = STEPS[len(self.done)]
        if (trial is None or (trial.account, trial.online, trial.bound) !=
                (step.account, step.online, step.bound) or
                (self.online, self.bound) != (step.online, step.bound)):
            return "Erzeuge eine frische Messung zum aktuellen Auftrag. " + self.task()
        if step.command and trial.result != "CMDFAIL":
            return "Die Befehlsautorisierung wurde in dieser Sitzung noch nicht belegt."
        if not step.command and trial.result.startswith("CMD"):
            return "Wiederhole den Login getrennt von der Befehlsprüfung."
        if "stats" not in trial.evidence:
            return "Lies die Zählerdifferenzen seit dem letzten Versuch."
        if trial.result in {"DEFAULT", "LOCAL15", "CENTRAL1", "CENTRAL15", "CMDFAIL"} and "level" not in trial.evidence:
            return "Belege zusätzlich die wirksame Stufe in der VTY-Sitzung."
        if trial.result != code.upper():
            return "Noch offen. Trenne Anmeldung, EXEC-Start und Befehlsfreigabe anhand der Differenzen."
        self.done.append(f"{trial.account} · {trial.result}")
        self.trial = None
        return "Belegt. " + self.task()

    def handle(self, raw):
        line = " ".join(raw.lower().split())
        if line == "help":
            return HELP
        if line == "task":
            return self.task()
        if line == "score":
            return "\n".join([f"{len(self.done)}/{len(STEPS)} belegt", *self.done])
        if line == "end":
            self.mode = "exec"
            return self.prompt
        if line == "exit" and self.mode != "exec":
            self.mode = "config" if self.mode == "line" else "exec"
            return self.prompt
        if self.mode != "exec":
            if line == "line vty 0 4":
                self.mode = "line"
                return self.prompt
            if self.mode == "line" and line in {"authorization exec ops", "no authorization exec ops"}:
                self.bound = not line.startswith("no ")
                return "Die Änderung gilt für neue Sitzungen."
            return "Nur die EXEC-Bindung der VTY-Leitungen ist im Modell änderbar. Mit end zurück."
        if line in {"configure terminal", "conf t"}:
            self.mode = "config"
            return self.prompt
        if line in {"show running-config", "show run"}:
            return ("aaa authentication login OPS group tacacs+ local\n"
                    "aaa authorization exec OPS group tacacs+ local\n"
                    "aaa authorization commands 15 CMD group tacacs+\n"
                    "line vty 0 4\n login authentication OPS\n"
                    + (" authorization exec OPS\n" if self.bound else "")
                    + " authorization commands 15 CMD")
        if line in {"server up", "server down"}:
            if self.session:
                return "Beende vor einem Zustandswechsel die Test-Sitzung mit client exit."
            self.online = line == "server up"
            self.trial = None
            return "MODELL · Server " + ("erreichbar" if self.online else "ohne Antwort")
        if line == "show aaa servers":
            return self._statistics()
        if line.startswith("client login "):
            return self._login(line[13:])
        if line == "client exit":
            self.session = None
            self.trial = None
            return "CLIENT · Getrennt. Die R1-Konsole bleibt offen."
        if line == "client show privilege":
            if not self.session:
                return "CLIENT · Keine aktive Sitzung."
            if self.trial:
                self.trial.evidence.add("level")
            return f"CLIENT · Current privilege level is {self.session.level}"
        if line == "client show running-config":
            if not self.trial:
                return "Starte eine neue Test-Sitzung."
            return self._command()
        if line.startswith("diagnose "):
            return self._diagnose(line[9:])
        return "Unbekannte Modelleingabe. help zeigt die verfügbaren Schritte."


def main():
    model = Model()
    print("AAA-Praxis · lokales Modell ohne CML, Netzwerk oder Kennwörter")
    print("Beginne mit show running-config. Nutze help für die Messschritte.")
    print(model.task())
    try:
        while True:
            command = input(model.prompt + " ")
            if command.strip().lower() == "quit":
                break
            print(model.handle(command))
    except (EOFError, KeyboardInterrupt):
        print()
    print(model.handle("score"))
    print("Modell geschlossen. Alle Änderungen verfallen.")


if __name__ == "__main__":
    main()
