# Lab 21 – Design-Fallstudien: Campus, WAN, SD-WAN, SD-Access, Virtualisierung, Catalyst Center

[Campus & WAN](../Trainer/architektur.html) · 21 interaktive Fälle zu Architektur, QoS, SD-Access und SD-WAN mit Gegenproben und Prüfungsmodus.

[Automatische Bewertung](Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 21` starten.

[Interaktiver Fall 21B im Browser](20-Python-REST-Drills/controller_lab/README.md) · Unterscheide KI-Hinweis, Task-Status und tatsächlich wirksame Änderung.

[Weiter zu A–C](Transfer.md) · OMP und TLOC, Clientumzug in der Fabric und KI-Empfehlungen mit Messdaten überprüfen.

**Erster Durchgang:** Ohne CML. Lies Fall 1 zum Campus mit sechs Gebäuden. Skizziere die Standorte und schreibe eine Anforderung auf, die deine Wahl zwischen zwei und drei Ebenen beeinflusst.

**Dauer:** ca. 3 h · **Art:** Fallstudien ohne CML (Papier-/Denkaufgaben mit Lösungsschlüssel)

Zehn Fälle zu Architektur, Virtualisierung und Controller-Betrieb. Beantworte jeden Fall schriftlich. Die Lösungsschlüssel stehen getrennt in `21-Design-Fallstudien-Loesungen.md`.

**Lernziele:** Nach diesen Fällen kannst du …

- Einen Campus-Entwurf (2-Tier oder 3-Tier) mit Oversubscription und Verfügbarkeit begründen.
- SD-WAN und SD-Access in Ebenen und Komponenten zerlegen und ihre Grenzen nennen.
- Hypervisor-Typen, virtuelles Switching und die Rolle von Catalyst Center erklären.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::1.1.a` | Campus-, Fabric- und Cloud-Design | 30 |
| `Ziel::1.1.b` | Redundanz, FHRP und SSO | 26 |
| `Ziel::1.2.a` | SD-WAN: Ebenen und Komponenten | 35 |
| `Ziel::1.2.b` | SD-WAN: Nutzen und Grenzen | 22 |
| `Ziel::1.3.a` | SD-Access: Ebenen und Komponenten | 31 |
| `Ziel::1.3.b` | Fabric und klassischer Campus | 19 |
| `Ziel::2.1.a` | Hypervisor-Typen | 10 |
| `Ziel::2.1.b` | Virtuelle Maschinen | 10 |
| `Ziel::2.1.c` | Virtuelles Switching | 16 |
| `Ziel::4.5` | Catalyst Center und KI-Workflows | 22 |

Warum ohne CML? SD-WAN, SD-Access, Hypervisor und Next-Generation-Firewalls brauchen Controller, Lizenzen oder Hardware, die sich in einer kostenfreien Lab-Umgebung nicht sinnvoll nachbauen lassen. Du übst hier stattdessen das, was die Prüfung fragt: Komponenten zuordnen, Entwurf begründen, Konfigurationen und Ausgaben lesen, Fehler im Entwurf finden.

## Fall 1: Campus mit sechs Gebäuden: 2-Tier oder 3-Tier?

**Szenario.** Ein Campus hat sechs Gebäude mit je ca. 400 Nutzern. Alle Gebäude sind per Glasfaser höchstens 2 km vom Rechenzentrum entfernt. Jedes Gebäude hat 8 Access-Switches (48 × 1G Kupfer, 2 × 10G Uplinks).

**Aufgaben**

1. Berechne die Oversubscription eines Access-Switches (Nutzerports : Uplink). Ist das für den Access-Layer üblich?
2. Pro Gebäude gibt es 8 Access-Switches an einem Distribution-Paar. Wie viel Bandbreite läuft rechnerisch von den Access-Switches zur Distribution (nur Uplinks), und welche Uplinks zum Core brauchst du für 4:1 Oversubscription?
3. Wähle 2-Tier (Collapsed Core) oder 3-Tier und begründe mit Anzahl der Gebäude, Entfernung, Wachstum und Betrieb.
4. Nenne drei Entwurfsprinzipien, die du beim Layer-2-/Layer-3-Übergang anwendest.

**Lösung:** in [`21-Design-Fallstudien-Loesungen.md`](21-Design-Fallstudien-Loesungen.md) unter „Fall 1: Campus mit sechs Gebäuden: 2-Tier oder 3-Tier?“. Erst nach eigener Bearbeitung öffnen.

## Fall 2: Verfügbarkeit rechnen und Ausfalldomänen erkennen

**Szenario.** Ein Standort hängt an einem einzelnen WAN-Router (99,9 % Verfügbarkeit) und einem einzelnen Core-Switch (99,9 %). Die Geschäftsleitung fordert 99,99 %.

**Aufgaben**

1. Wie hoch ist die Gesamtverfügbarkeit in Reihe (ein Pfad)? Wie viele Minuten Ausfall pro Jahr sind das?
2. Wie ändert sich das, wenn beide Komponenten doppelt (parallel) vorhanden sind? Rechne je Stufe `1 − (1 − a)²`.
3. Welche Techniken nutzt du für Gerätefehler (FHRP, StackWise, SSO/NSF), Linkfehler (EtherChannel, ECMP) und Standortfehler (Dual-Site)?
4. Wo steckt trotz doppelter Geräte noch ein Single Point of Failure (Stromversorgung, gemeinsames Gehäuse, Software-Bug, gemeinsame Glasfaserstrecke)?

**Lösung:** in [`21-Design-Fallstudien-Loesungen.md`](21-Design-Fallstudien-Loesungen.md) unter „Fall 2: Verfügbarkeit rechnen und Ausfalldomänen erkennen“. Erst nach eigener Bearbeitung öffnen.

## Fall 3: Branch mit zwei Internetleitungen: DMVPN oder SD-WAN?

**Szenario.** Ein Unternehmen betreibt 120 Filialen mit je zwei Internetanschlüssen. Gefordert: Sprache muss bei Verlust >1 % oder Latenz >150 ms automatisch auf den anderen Anschluss wechseln, Zero-Touch-Rollout neuer Filialen, zentrale Richtlinien.

**Aufgaben**

1. Ordne die SD-WAN-Komponenten den Ebenen zu: Orchestration, Management, Control Plane, Data Plane (WAN Edge, Controller, Manager, Validator).
2. Wie erreicht SD-WAN den Wechsel bei Verlust/Latenz (BFD-Messung, Application-Aware Routing/SLA-Klassen)? Welche Rolle spielt OMP und TLOC?
3. Welche Vorteile bringt SD-WAN gegenüber einem klassischen Hub-and-Spoke mit statisch konfigurierten VPNs?

**Lösung:** in [`21-Design-Fallstudien-Loesungen.md`](21-Design-Fallstudien-Loesungen.md) unter „Fall 3: Branch mit zwei Internetleitungen: DMVPN oder SD-WAN?“. Erst nach eigener Bearbeitung öffnen.

## Fall 4: Wann passt SD-WAN nicht?

**Szenario.** Drei Standorte: (A) kleines Büro mit einem einzigen Anschluss, kein Wachstum; (B) Fabrik mit strikt getrenntem OT-Netz, keine Internetanbindung; (C) 400 Filialen, wechselnde Provider, Cloud-Anwendungen.

**Aufgaben**

1. Beurteile für jeden Standort, ob SD-WAN sinnvoll ist, und begründe.
2. Nenne drei Grenzen/Risiken von SD-WAN (Lizenzkosten, Abhängigkeit vom Controller, Aufwand für Policy-Design, Fehlerbild bei Controller-Ausfall).

**Lösung:** in [`21-Design-Fallstudien-Loesungen.md`](21-Design-Fallstudien-Loesungen.md) unter „Fall 4: Wann passt SD-WAN nicht?“. Erst nach eigener Bearbeitung öffnen.

## Fall 5: SD-Access: Komponenten und Verantwortlichkeiten

**Szenario.** Ein Campus soll auf Cisco SD-Access umgestellt werden: Edge-Switches mit Catalyst 9300, Border zum Rechenzentrum, Cisco ISE vorhanden.

**Aufgaben**

1. Beschreibe die Rollen Catalyst Center, ISE, Fabric Control Plane Node, Border Node, Edge Node, Intermediate Node.
2. Welche Protokolle/Technologien übernehmen Control Plane (LISP), Data Plane (VXLAN) und Policy Plane (SGT/TrustSec)? Wo liegt der Anycast-Gateway?
3. Was passiert, wenn ein Endgerät an einem Edge angeschlossen und per 802.1X authentifiziert wird (Ablauf: Registrierung beim Control Plane, VN/SGT-Zuweisung)?

**Lösung:** in [`21-Design-Fallstudien-Loesungen.md`](21-Design-Fallstudien-Loesungen.md) unter „Fall 5: SD-Access: Komponenten und Verantwortlichkeiten“. Erst nach eigener Bearbeitung öffnen.

## Fall 6: Fabric oder klassischer Campus?

**Szenario.** Ein Krankenhaus mit häufig umziehenden Endgeräten (Geräte, Laptops), strengen Segmentierungsanforderungen und kleiner Netzwerkmannschaft.

**Aufgaben**

1. Gib drei Argumente für SD-Access und drei dagegen.
2. Welche Alternativen gibt es, falls SD-Access (noch) nicht passt (EVPN-VXLAN-Campus, klassisches Design mit TrustSec/ISE)?

**Lösung:** in [`21-Design-Fallstudien-Loesungen.md`](21-Design-Fallstudien-Loesungen.md) unter „Fall 6: Fabric oder klassischer Campus?“. Erst nach eigener Bearbeitung öffnen.

## Fall 7: Hypervisor-Typen und Virtual Switching

**Szenario.** Auf einem ESXi-Host laufen zwei VMs im VLAN 10 und eine im VLAN 20, Uplinks gehen mit zwei NICs an ein Switch-Paar.

**Aufgaben**

1. Klassifiziere ESXi, Hyper-V, KVM, VirtualBox und VMware Workstation als Typ-1 oder Typ-2.
2. Wie arbeitet der Standard-vSwitch (Layer 2, Portgruppen mit VLAN-ID, Uplinks)? Nimmt er an STP teil? Wohin müssen die Uplinks (Trunk, PortFast)?
3. NIC-Teaming `Route based on IP hash`: Was muss auf dem physischen Switch konfiguriert sein, und was passiert sonst (MAC-Flapping)?
4. Warum nutzt man für virtuelle Router paravirtualisierte vNICs (VMXNET3/virtio) und reserviert vCPU/RAM (Overcommitment)?

**Lösung:** in [`21-Design-Fallstudien-Loesungen.md`](21-Design-Fallstudien-Loesungen.md) unter „Fall 7: Hypervisor-Typen und Virtual Switching“. Erst nach eigener Bearbeitung öffnen.

## Fall 8: Virtuelle Maschinen: Ressourcen und Netzanbindung

**Szenario.** Eine virtuelle Firewall soll 5 Gbit/s Durchsatz liefern. Der Host hat zwei 10G-NICs, vier VMs laufen darauf.

**Aufgaben**

1. Welche Komponenten gehören zu einer VM (vCPU, RAM, vNIC, virtuelle Disk, Snapshots)? Was ist ein Snapshot nicht (ein Backup)?
2. Wann hilft SR-IOV oder PCI-Passthrough? Welche Funktionen gehen dabei verloren (vMotion, vSwitch-Funktionen)?
3. Skizziere den Datenpfad VM → vNIC → vSwitch → pNIC → Access-Switch.

**Lösung:** in [`21-Design-Fallstudien-Loesungen.md`](21-Design-Fallstudien-Loesungen.md) unter „Fall 8: Virtuelle Maschinen: Ressourcen und Netzanbindung“. Erst nach eigener Bearbeitung öffnen.

## Fall 9: Catalyst Center: Automation und Assurance

**Szenario.** Ein Betreiber will 300 Switches mit Day-0-Provisioning (PnP), Software-Image-Management und einer einheitlichen Sicht auf den Netzzustand betreiben.

**Aufgaben**

1. Welche Funktionsbereiche von Catalyst Center (Design, Policy, Provision, Assurance, Platform/API) decken diese Anforderungen ab?
2. Was sind Health Scores, Path Trace und Issues, und wie hilft die KI-gestützte Ursachenanalyse (AI Network Analytics, Machine Reasoning)?
3. Wie integrierst du Catalyst Center in eigene Automation (REST-API mit Token, Intent API, Event-Webhooks)?

**Lösung:** in [`21-Design-Fallstudien-Loesungen.md`](21-Design-Fallstudien-Loesungen.md) unter „Fall 9: Catalyst Center: Automation und Assurance“. Erst nach eigener Bearbeitung öffnen.

## Fall 10: Cloud oder On-Premises? Entwurf einer hybriden Anbindung

**Szenario.** Ein Unternehmen verlagert Anwendungen in die Public Cloud, behält aber ein Rechenzentrum. Mitarbeiter greifen aus Filialen zu.

**Aufgaben**

1. Nenne Entscheidungskriterien für Cloud vs. On-Premises (Latenz, Compliance, Kosten, Skalierung, Betriebsmodell).
2. Wie bindest du die Cloud an (Internet-VPN, dedizierte Leitung/Direct Connect, SD-WAN-Cloud-Onramp)?

**Lösung:** in [`21-Design-Fallstudien-Loesungen.md`](21-Design-Fallstudien-Loesungen.md) unter „Fall 10: Cloud oder On-Premises? Entwurf einer hybriden Anbindung“. Erst nach eigener Bearbeitung öffnen.

