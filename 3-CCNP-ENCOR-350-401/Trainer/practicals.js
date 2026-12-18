const chains=[["3.1.a","SW1 must carry VLAN 70 to SW2. Use a static trunk and retain all existing VLANs.","show interfaces Gi1 switchport","Gi1 static access","interface Gi1;switchport mode trunk","show interfaces trunk","Gi1 allowed 10,20","interface Gi1;switchport trunk allowed vlan add 70","Ein Trunk allein reicht ohne Freigabe des VLANs nicht."],
["3.2.b","Restore OSPF 1 on Gi2 in area 0. Peer uses default Ethernet timers.","show ip ospf interface Gi2","Area 2, Hello 20, Dead 40","interface Gi2;ip ospf 1 area 0","show ip ospf neighbor","Empty. Peer Hello 10, Dead 40","interface Gi2;no ip ospf hello-interval","Area und Timer verhindern unabhängig voneinander die Nachbarschaft."],
["3.3.b","PAT rule exists for ACL 7 via Gi2. Assign NAT roles to Gi1 LAN then Gi2 WAN.","show running-config interface Gi1","LAN up, no NAT role","interface Gi1;ip nat inside","show running-config interface Gi2","WAN up, no NAT role","interface Gi2;ip nat outside","Die Übersetzung benötigt beide Seiten."],
["4.4","Probe 11 must test 192.0.2.11 every 15 seconds forever. Existing echo is correct but unscheduled. Track 11 must follow it.","show ip sla configuration 11","frequency 60, not scheduled","ip sla 11;frequency 15;exit;ip sla schedule 11 life forever start-time now","show track 11","Tracking SLA 1, no dependencies","no track 11;track 11 ip sla 11 reachability","Probe und Tracking müssen auf dieselbe Nummer verweisen."],
["5.1.a","R1 already has SSH keys and local users, no AAA. Secure VTY 0 through 4 using SSH only and local logins.","show running-config | section line vty","transport input all, login","line vty 0 4;transport input ssh","show running-config | section line vty","login still uses line password","line vty 0 4;login local","Transport und Identitätsprüfung werden getrennt konfiguriert."],
["3.1.b","Build Po2 from unused access links Gi1 and Gi2. Remote is LACP passive. Enable Gi1 first and then match Gi2 speed to 1000.","show etherchannel summary","No groups. Gi1 fixed 1000 full","interface Gi1;channel-group 2 mode active","show interfaces Gi2 status","Gi2 fixed 100 full, both ends support 1000","interface Gi2;speed 1000;channel-group 2 mode active","Aktive Aushandlung und gleiche Geschwindigkeit sind erforderlich."],
["3.2.c","Under BGP 65100 peer directly with 10.1.1.2 AS 65200, then originate installed 172.16.0.0/16. Default IPv4 activation.","show ip bgp summary","No neighbor configured","router bgp 65100;neighbor 10.1.1.2 remote-as 65200","show ip bgp","Local prefix missing from BGP","router bgp 65100;network 172.16.0.0 mask 255.255.0.0","Die Sitzung erzeugt noch keine lokale Ankündigung."],
["3.3.c","On D2 Vlan20, group 20 must beat priority 110 by 5 and reclaim after a 30 second minimum delay.","show standby brief","D2 standby priority 100","interface Vlan20;standby 20 priority 115","show standby Vlan20","Preemption disabled","interface Vlan20;standby 20 preempt delay minimum 30","Priorität und verzögerte Übernahme erfüllen zwei Bedingungen."],
["4.3","Use local SPAN session 1. Capture both directions of Gi1 on unused Gi4. Remove stale session first.","show monitor session 1","Source Gi2 rx. No destination","no monitor session 1;monitor session 1 source interface Gi1 both","show monitor session 1","Gi1 both, destination unset","monitor session 1 destination interface Gi4","Quelle und Analyseport sind getrennte Sitzungsparameter."],
["5.1.b","OPS login and EXEC method lists already exist. Bind both to VTY 5 through 15, login first.","show running-config | section line vty","line vty 5 15 uses default","line vty 5 15;login authentication OPS","show running-config | section line vty","Login OPS, EXEC default","line vty 5 15;authorization exec OPS","Die zweite Liste bestimmt die Shell-Rechte."],
["3.1.c","Set SW3 as preferred root for VLAN 40 with priority 4096. Harden host port Gi9 against BPDUs and enable immediate forwarding.","show spanning-tree vlan 40","Local priority base 32768, other 8192","spanning-tree vlan 40 priority 4096","show running-config interface Gi9","Access VLAN 40, no edge protection","interface Gi9;spanning-tree portfast;spanning-tree bpduguard enable","Kleinere Priorität gewinnt. BPDU Guard schützt den Edge-Port."],
["3.2.b","R3 must peer on Gi1 in process 3. Remote MTU is 1500. Restore Hello transmission then align IP MTU.","show ip protocols","OSPF 3 passive Gi1","router ospf 3;no passive-interface Gi1","show ip interface Gi1","Local IP MTU 1400, remote IP MTU 1500","interface Gi1;ip mtu 1500","Erst nach Hellos wird der DBD-Konflikt sichtbar."],
["3.3.a","Configure time source 10.0.0.8 then source requests from Loopback8. Remove obsolete peer 10.0.0.9.","show ntp associations","10.0.0.9 reach 0","no ntp server 10.0.0.9;ntp server 10.0.0.8","show running-config | include ntp","Server correct. Source not pinned","ntp source Loopback8","Die Serveradresse bestimmt das Ziel, die Loopback die stabile Quelle."],
["4.2","Attach existing monitor EDGE inbound on Gi3. Use existing exporter OUT and set its destination to 10.9.0.9 on UDP 2055.","show flow interface Gi3","No IPv4 monitor","interface Gi3;ip flow monitor EDGE input","show flow exporter OUT","Destination unset, transport unset","flow exporter OUT;destination 10.9.0.9;transport udp 2055","Der Monitor erfasst am Eingang, der Exporter transportiert Datensätze."],
["5.2.a","Named extended ACL WEB ends with sequence 30 deny ip any any. Permit only HTTPS from host 10.0.0.9 to 10.0.1.8 at 10. Apply to Gi1 LAN ingress.","show ip access-lists WEB","30 deny ip any any","ip access-list extended WEB;10 permit tcp host 10.0.0.9 host 10.0.1.8 eq 443","show ip interface Gi1","Inbound access list not set","interface Gi1;ip access-group WEB in","Der Treffer muss vor dem Deny stehen und am Eingang wirken."],
["3.1.a","Provision VLAN 130 named VOICE. Assign it as the phone VLAN on access port Gi5 without changing data VLAN 10.","show vlan brief","Only VLAN 10 exists for users","vlan 130;name VOICE","show interfaces Gi5 switchport","Access 10, Voice none","interface Gi5;switchport voice vlan 130","Das Sprach-VLAN ergänzt das ungetaggte Datennetz."],
["3.2.d","Route map PARTNER exists. Bind it to LAN ingress Gi6 and separately to router-generated traffic.","show ip policy","No ingress policy","interface Gi6;ip policy route-map PARTNER","show ip local policy","Local policy unset","ip local policy route-map PARTNER","Eigene Pakete passieren die Eingangsrichtlinie nicht."],
["3.3.b","Publish 10.8.0.5 TCP 443 as 192.0.2.5 TCP 8443. Gi2 outside is correct. Mark Gi1 then add static port translation.","show ip nat statistics","Inside interfaces empty","interface Gi1;ip nat inside","show ip nat translations","No static entry","ip nat inside source static tcp 10.8.0.5 443 192.0.2.5 8443","Die interne Adresse und der interne Port stehen zuerst."],
["4.6","On a supported IOS XE router enable NETCONF over SSH and RESTCONF over HTTPS. Keys and AAA exist. Begin with NETCONF.","show running-config | include netconf","No NETCONF server","netconf-yang","show running-config | include http","HTTPS disabled. RESTCONF disabled","ip http secure-server;restconf","NETCONF und RESTCONF sind unabhängige Dienste."],
["5.2.b","Existing class map SSH and policy CPU. Police SSH at 96000 bps, transmit conforming traffic and drop excess. Bind to control plane.","show policy-map CPU","Class SSH has no policer","policy-map CPU;class SSH;police 96000 conform-action transmit exceed-action drop","show policy-map control-plane","No policy bound","control-plane;service-policy input CPU","Erst die Bindung aktiviert den Schutz der CPU."],
["3.1.c","Enable MST globally. Region CAMPUS revision 8 must map VLANs 20 and 30 to instance 2. No other mappings exist.","show spanning-tree summary","Mode rapid-pvst","spanning-tree mode mst","show spanning-tree mst configuration","Name empty, revision 0, all VLANs instance 0","spanning-tree mst configuration;name CAMPUS;revision 8;instance 2 vlan 20,30","Die gemeinsame Region verlangt passende Namen, Revision und Zuordnung."],
["3.2.b","Advertise Gi3 in OSPF 20 area 5 without sending Hellos. Make the interface passive before enabling OSPF.","show ip protocols","OSPF 20 active by default","router ospf 20;passive-interface Gi3","show running-config interface Gi3","Connected network absent from OSPF","interface Gi3;ip ospf 20 area 5","Passiv schützt den Anschluss. Die Area-Bindung kündigt sein Netz an."],
["3.3.c","HSRP group 5 requires virtual IP 10.5.0.1 on Gi5 and decrement 35 for existing track 7.","show standby brief","No group on Gi5","interface Gi5;standby 5 ip 10.5.0.1","show standby Gi5","Tracking not configured","interface Gi5;standby 5 track 7 decrement 35","Die Gateway-Adresse allein erkennt keinen Ausfall hinter dem Port."],
["4.3","Set up switch SW1 as RSPAN source. VLAN 901 exists. Session 2 should copy traffic received on Gi6 into that VLAN.","show vlan id 901","Remote SPAN disabled","vlan 901;remote-span","show monitor session 2","No session","monitor session 2 source interface Gi6 rx;monitor session 2 destination remote vlan 901","Das Remote-VLAN trägt Kopien zum zweiten Switch."],
["5.1.b","Use named group HQ for AAA login OPS with local fallback. Then apply to line vty 0 15. AAA and HQ exist.","show running-config | include aaa authentication","OPS missing","aaa authentication login OPS group HQ local","show running-config | section line vty","No list assigned","line vty 0 15;login authentication OPS","Die Gruppe hat Vorrang. Local greift bei einem Serverfehler."],
["3.1.b","Po4 must remain active with at least two members. First restore shut member Gi4. Then enforce minimum links on Po4.","show ip interface brief","Gi4 administratively down","interface Gi4;no shutdown","show running-config interface Port-channel4","Two members, minimum links unset","interface Port-channel4;port-channel min-links 2","Der Mindestwert schützt vor einer zu kleinen Restkapazität."],
["3.2.c","For BGP 65010, create prefix list OWN sequence 5 permitting exactly 10.40.0.0/16. Apply outbound to 10.1.0.2 using classic IPv4 mode.","show ip prefix-list OWN","List absent","ip prefix-list OWN seq 5 permit 10.40.0.0/16","show running-config | section router bgp","Neighbor established, export filter absent","router bgp 65010;neighbor 10.1.0.2 prefix-list OWN out","Ohne ge oder le gilt die genaue Länge. Out begrenzt den Export."],
["3.3.d","Enable IPv4 multicast routing on IOS XE. Activate PIM sparse mode on Gi7 toward the existing RP.","show running-config | include multicast-routing","Not enabled","ip multicast-routing","show ip pim interface","Gi7 missing","interface Gi7;ip pim sparse-mode","Multicast benötigt die globale Funktion und PIM am beteiligten Anschluss."],
["4.4","Build new ICMP echo operation 22 to 10.0.22.1 sourced from Gi2. Use frequency 30 and start immediately forever.","show ip sla configuration 22","Operation missing","ip sla 22;icmp-echo 10.0.22.1 source-interface Gi2;frequency 30","show ip sla statistics 22","No attempts, not scheduled","ip sla schedule 22 life forever start-time now","Die Definition legt den Messpfad fest. Der Zeitplan startet die Probe."],
["5.1.a","Enforce SSH version 2 on a configured router and limit VTY 0 to 4 idle time to 90 seconds.","show ip ssh","Compatibility mode","ip ssh version 2","show running-config | section line vty","exec-timeout 0 0","line vty 0 4;exec-timeout 1 30","Die SSH-Version und die Leerlaufgrenze sind unabhängig."]]
const visuals=[["1.3.a","Fabric path","Locate the roles on the path from an endpoint to an external DC.","Host ingress=Fabric Edge","Mapping lookup=Control Plane Node","External routes=Border","Fusion","Der Edge kapselt, die Control Plane löst auf und der Border übergibt."],
["2.3.b","VXLAN header","Trace a packet from VTEP .11 to VTEP .22, segment 10200.","Outer source=.11","Outer target=.22","VXLAN key=10200","200","Die äußere IP transportiert die VNI zwischen den Tunnelendpunkten."],
["3.1.c","STP triangle","S1 is root. Equal links. S2 has lower BID than S3. Assign roles on A=S2 to S1, B=S2 to S3, C=S3 to S2.","S2 uplink=Root port","S2 crosslink=Designated","S3 crosslink=Alternate","Disabled","S2 gewinnt den Querlink beim Kosten-Gleichstand."],
["4.3","RSPAN","Map the traffic copy path from SW1 Gi2 across VLAN 808 to SW2 Gi9.","SW1 Gi2=Source interface","VLAN 808=Remote VLAN","SW2 Gi9=Analyzer port","ERSPAN ID","Das dedizierte VLAN verbindet beide Sitzungen."],
["5.4.d","Policy path","Apply identity permissions across a protected access link.","Classification=SGT","Group decision=SGACL","Link encryption=MACsec","VRF import","Identität, Regel und Verschlüsselung haben getrennte Aufgaben."],
["6.5","REST transaction","An automated client creates a job, polls it and later removes an object. Assign HTTP methods.","Create job=POST","Read status=GET","Remove=DELETE","PATCH","POST legt an, GET liest und DELETE entfernt."],
["1.2.a","Branch control","Place each SD-WAN component by primary responsibility.","Edge admission=Validator","Policy routes=Controller","User forwarding=WAN Edge","Manager","Die Aufnahme, Steuerung und Weiterleitung sind getrennt."],
["2.1.c","Virtual host","Follow a guest Ethernet frame to the physical network.","Guest adapter=vNIC","Local forwarding=vSwitch","Host egress=pNIC","vCPU","Die virtuelle Netzkarte führt über den Switch zum physischen Adapter."],
["3.2.b","OSPF chain","R1 to R2 costs 3, R2 to R3 costs 8, R3 to R4 costs 4. Place cumulative costs from R1.","R2=3","R3=11","R4=15","12","Die gerichteten Kosten addieren sich entlang des Pfads."],
["4.2","Telemetry","Build the flow reporting pipeline.","Keys=Record","Cache binding=Monitor","UDP delivery=Exporter","Sampler","Schlüssel definieren den Flow, der Monitor verwaltet ihn und der Exporter versendet Daten."],
["5.1.b","Admin session","Administrative login succeeds, rights are checked, then usage is recorded.","Who=Authentication","May execute=Authorization","Session log=Accounting","Encryption","AAA trennt Identität, Berechtigung und Protokoll."],
["6.3","YANG tree","Model a device with a single interfaces parent, repeated keyed entries and a scalar name.","Interfaces=container","Interface=list","Name=leaf","leaf-list","Container gruppiert, List wiederholt, Leaf trägt einen Wert."],
["1.4","Scheduler","60 Mbps parent. Assign the minimum budgets in Mbps.","Voice 15%=9","ERP 25%=15","Bulk 35%=21","30","Jeder Anteil bezieht sich auf 60 Mbit/s."],
["2.3.a","LISP exchange","Follow an uncached outgoing lookup and subsequent delivery.","Query initiator=ITR","Request intake=Map Resolver","Decapsulation=ETR","Map Notify","Der ITR fragt den Resolver und sendet anschließend zum ETR."],
["3.3.b","NAT flow","10.4.1.2 becomes 192.0.2.6 when reaching unchanged server 203.0.113.5.","Inside local=10.4.1.2","Inside global=192.0.2.6","Outside global=203.0.113.5","192.0.2.1","Die interne Adresse wird umgesetzt. Das Ziel bleibt bestehen."],
["4.4","Delay chart","Threshold 100 ms, timeout 500 ms. Classify each reply or missing reply.","88 ms=Within threshold","125 ms=Over threshold","No response=Timeout","DNS failure","Eine Überschreitung ist noch kein Timeout."],
["5.2.a","ACL order","Order the clauses to permit HTTPS to H, deny other traffic to H and permit all remaining destinations.","First=Permit HTTPS to H","Second=Deny IP to H","Last=Permit IP any any","Deny IP any any","Die engste Ausnahme muss vor der Sperre und diese vor der allgemeinen Freigabe stehen."],
["6.1","Python indexes","v = [4,9,12,17]. Evaluate each expression.","v[-1]=17","v[1:3]=[9,12]","sum(v[:2])=13","21","Der Slice endet exklusiv und negative Indizes zählen vom Ende."],
["1.1.a","Three tiers","Place campus functions from the workstation toward the backbone.","Host attachment=Access","Aggregation=Distribution","Fast transit=Core","Provider edge","Die Verteilung bündelt die Zugänge vor dem Core."],
["2.2.b","Tunnel stack","Trace packet construction for GRE protected by ESP transport mode.","Original=Passenger IP","Multiprotocol wrapper=GRE","Encryption=ESP","AH","GRE kapselt den Passagier und ESP schützt die GRE-Nutzlast."],
["3.3.c","Gateway change","HSRP D1 starts at 125, D2 at 110 with preemption. Track loss subtracts 25 on D1. D1 preempts after recovery. Match active priorities.","Normal=125","Failure=110","Failed D1 score=100","105","D1 fällt auf 100. D2 übernimmt mit 110."],
["4.1","Trace","A to B direct. B to C direct. C to host D direct. Identify TTL outcomes from A with ordinary replies.","TTL 1=B expiry","TTL 2=C expiry","TTL 3=D receives","B receives data","Jeder Transitrouter vermindert die TTL um eins."],
["5.4.b","Access lifecycle","Order these endpoint controls during initial admission and remediation.","Identify type=Profiling","Check patches=Posture","Restore compliance=Remediation","PAT","Gerätetyp, Zustand und Korrektur sind getrennte Schritte."],
["6.4","Deployment","Match the evidence from an asynchronous controller change.","Before=Inventory ID","While pending=Task progress","After=Observed config","New token only","Inventar, Auftrag und Rücklesen bilden die Kontrollkette."],
["1.1.b","Failure scope","Select the mechanism addressing each independent risk.","Supervisor loss=SSO","Gateway loss=FHRP","Trench cut=Physical diversity","Longer timer","Die Schutzmaßnahme muss zur betroffenen Ressource passen."],
["2.1.b","Guest metrics","Identify the first resource to investigate.","CPU ready=vCPU scheduling","Swap pressure=RAM","Volume full=Virtual disk","NIC teaming","Wartezeit, Auslagerung und Kapazität weisen auf unterschiedliche Ressourcen."],
["3.2.c","BGP sequence","Map successive tie breakers in IOS when weight is compared, then local preference, then local origination is tied. No other optional steps.","First=Weight","Second=Local preference","Next after tie=AS path length","MED","Weight und Local Preference gehen der Pfadlänge voraus."],
["4.6","NETCONF timeline","Mark the operations for a controlled configuration session.","Capabilities=hello","Change=edit-config","Read config=get-config","kill-session","Auf den Austausch der Fähigkeiten folgen Änderung und Kontrolle."],
["5.3","API protection","Match safeguards in the path to a controller.","Server identity=Certificate check","Client access=Bearer credential","Allowed methods=Authorization","QoS marking","Die Gegenstelle wird geprüft, der Client authentisiert und sein Zugriff begrenzt."],
["6.6","EEM execution","Map a syslog-triggered diagnostic applet to the event and actions.","Detect=event syslog","Execute=cli command","Notify=syslog msg","event none","Der Detektor startet das Applet. Aktionen führen aus und melden."],
["1.2.b","Application routing","Loss limit 1%, delay limit 100 ms. Identify the only violation per transport or the eligible path.","A 2% 70ms=Loss","B 0% 110ms=Delay","C 0.4% 85ms=Eligible","Both violated","Nur C erfüllt beide Schwellen."],
["2.2.a","Route isolation","A router has BLUE default Gi1, RED default Gi2 and global default Gi3. No leaks. Map unmatched lookups.","RED client=Gi2","Global source=Gi3","BLUE client=Gi1","All drop","Der Kontext bestimmt die verwendete Standardroute."],
["3.3.a","Time hierarchy","A stratum 1 source feeds R1, then R2 and then R3. Each has one source.","R1=2","R2=3","R3=4","1","Mit jeder Stufe steigt der Wert um eins."],
["4.5","Campus health","Separate the investigation phases after a controller alert.","Anomaly=Baseline deviation","Evidence=Client telemetry","Validation=Repeat service test","Delete history","Die Abweichung braucht Messdaten und eine unabhängige Gegenprobe."],
["5.2.b","CPU path","A 96 kbps policer drops excess in steady state. Match drop rates in kbps.","Offered 64=0","Offered 128=32","Offered 256=160","96","Nur der Anteil über 96 kbit/s wird verworfen."],
["6.7","Automation loop","Choose the characteristic behavior of each model.","Agent pull=Local check-in","Agentless push=Controller SSH","Idempotent run=No further changes","Duplicate entries","Initiator und Wiederholbarkeit sind unterschiedliche Merkmale."]]
const written=[["6.1","Python","Write the printed result.\nrows=[{\"up\":True,\"mtu\":1400},{\"up\":False,\"mtu\":9000},{\"up\":True,\"mtu\":1500}]\nprint(sum(r[\"mtu\"] for r in rows if r[\"up\"]))","2900","Nur aktive Interfaces gehen in die Summe ein."],
["6.2","JSON","Submit one object containing only hostname R1, integer vlan 30 and Boolean enabled set to true.","{\"hostname\":\"R1\",\"vlan\":30,\"enabled\":true}","Zahl und Wahrheitswert dürfen keine Zeichenketten sein."],
["6.3","YANG","Write a YANG leaf named mtu with type uint16. No extra statements.","leaf mtu { type uint16; }","Ein einzelner Wert wird als leaf mit Typ modelliert."],
["6.6","EEM","Write an applet named ALIVE triggered every 60 seconds by watchdog. Action 1.0 must log the literal OK.","event manager applet ALIVE;event timer watchdog time 60;action 1.0 syslog msg \"OK\"","Watchdog wiederholt die Aktion periodisch."],
["6.1","Python","Write the JSON-compatible output.\nports={\"a\":2,\"b\":7,\"c\":5}\nprint(sorted(v for v in ports.values() if v>3))","[5,7]","Der Filter entfernt 2 und sorted sortiert aufsteigend."],
["6.2","JSON","Create only a sites array in an object with one entry containing id 7 and tags array with string edge.","{\"sites\":[{\"id\":7,\"tags\":[\"edge\"]}]}","Die Listen sind von den enthaltenen Objekten zu unterscheiden."],
["6.3","YANG","Write only the YANG statement for a leaf-list named peer of type string.","leaf-list peer { type string; }","Eine Blattliste wiederholt skalare Werte."],
["6.6","EEM","Write applet PORT triggered by syslog pattern DOWN. Action 1.0 logs CHECK.","event manager applet PORT;event syslog pattern \"DOWN\";action 1.0 syslog msg \"CHECK\"","Pattern ist der Auslöser und msg die Meldung."],
["6.1","Python","Write the final integer.\nn=0\nfor v in [2,3,4,7]:\n    if v%2: n+=v*2\nprint(n)","20","Nur 3 und 7 erfüllen die Bedingung."],
["6.2","JSON","Return an object with only name Loopback0, addresses as an empty array and description as JSON null.","{\"name\":\"Loopback0\",\"addresses\":[],\"description\":null}","Null und eine leere Liste haben unterschiedliche Bedeutung."],
["6.3","YANG","Write a YANG container named health holding only a leaf named up of type boolean.","container health { leaf up { type boolean; } }","Die Klammern legen die Eltern-Kind-Beziehung fest."],
["6.6","EEM","Create manual applet SNAP with event none. Actions 1.0 and 2.0 must run enable and show clock respectively.","event manager applet SNAP;event none;action 1.0 cli command \"enable\";action 2.0 cli command \"show clock\"","Event none erlaubt den manuellen Start."],
["6.1","Python","What JSON-compatible list is printed?\nx=[1,3,5,7,9]\nprint(x[::-2])","[9,5,1]","Die negative Schrittweite liest rückwärts jedes zweite Element."],
["6.2","JSON","Create only key policy with nested object permit false and ports array of integers 22 then 443.","{\"policy\":{\"permit\":false,\"ports\":[22,443]}}","Die Array-Reihenfolge und Boolesche Typisierung sind Teil der Vorgabe."],
["6.3","YANG","Write a YANG list named link with key name and only leaf name of type string. Place key before leaf.","list link { key \"name\"; leaf name { type string; } }","Key verweist auf ein direktes Blatt der Liste."],
["6.6","EEM","Create applet AUDIT with event none. Action 1.0 runs show users. Action 2.0 logs the CLI result variable.","event manager applet AUDIT;event none;action 1.0 cli command \"show users\";action 2.0 syslog msg \"$_cli_result\"","Die Variable enthält die letzte CLI-Ausgabe."],
["6.1","Python","Enter the output number.\nx={\"count\":4}\nprint(x.get(\"lost\",2)**x[\"count\"])","16","Der Ersatzwert 2 wird mit Exponent 4 potenziert."],
["6.2","JSON","Write a top-level array of two objects. Each has only key vrf, first value RED and second BLUE.","[{\"vrf\":\"RED\"},{\"vrf\":\"BLUE\"}]","Hier steht das Array auf oberster Ebene."],
["6.3","YANG","Write a read-only YANG leaf named drops with type counter-style uint64. Put type before config false.","leaf drops { type uint64; config false; }","Config false kennzeichnet den operativen Wert."],
["6.6","EEM","Write applet POLL triggered every 120 seconds by watchdog. Action 1.0 enters enable and 2.0 runs show ip route.","event manager applet POLL;event timer watchdog time 120;action 1.0 cli command \"enable\";action 2.0 cli command \"show ip route\"","Die Labels ordnen die Befehle nach dem Timer-Ereignis."],
["6.1","Python","Enter the output number.\nitems=[{\"x\":3},{},{\"x\":7}]\nprint(sum(v.get(\"x\",1) for v in items))","11","Beim leeren Dictionary wird 1 addiert."],
["6.2","JSON","Write only key interfaces containing one object in an array. The object has name Gi1 and integer speed 1000.","{\"interfaces\":[{\"name\":\"Gi1\",\"speed\":1000}]}","Auch ein einzelnes Interface steht hier in einer Liste."],
["6.3","YANG","Write a mandatory YANG leaf named site of type string. Put type before mandatory.","leaf site { type string; mandatory true; }","Mandatory true macht das Blatt verpflichtend."],
["6.6","EEM","Write applet LOSS triggered by syslog pattern LOST. Action 1.0 enters enable and action 2.0 runs show ip interface brief.","event manager applet LOSS;event syslog pattern \"LOST\";action 1.0 cli command \"enable\";action 2.0 cli command \"show ip interface brief\"","Das Ereignis startet den Abruf der Schnittstellenübersicht."]]
const inspections=[["Inspect Gi1 switchport attributes.","List trunks and their VLAN lists."],
["Inspect OSPF interface settings for Gi2.","List OSPF neighbors."],
["Read the running interface stanza for Gi1.","Read the running interface stanza for Gi2."],
["Inspect SLA operation 11 configuration.","Inspect tracking object 11."],
["Read the VTY section of the running configuration.","Recheck the same VTY section."],
["Summarize EtherChannel groups and member flags.","Read the port status table for Gi2 only."],
["Summarize IPv4 BGP sessions.","Display the IPv4 BGP table."],
["Summarize HSRP groups.","Read detailed HSRP state on Vlan20."],
["Inspect mirror session 1.","Recheck mirror session 1."],
["Read the VTY section of the running configuration.","Recheck the same VTY section."],
["Inspect the spanning tree for VLAN 40.","Read the running interface stanza for Gi9."],
["List active IP routing protocol settings.","Inspect IPv4 interface details for Gi1."],
["List NTP associations.","Filter running configuration lines containing ntp."],
["Inspect flow monitors bound to Gi3.","Inspect flow exporter OUT."],
["Read IPv4 ACL WEB.","Inspect IPv4 interface details for Gi1."],
["List VLANs and member ports in brief format.","Inspect Gi5 switchport attributes."],
["List interface policy routing bindings.","Read the local policy routing binding."],
["Inspect NAT statistics and interface roles.","Display the NAT translations table."],
["Filter running configuration lines containing netconf.","Filter running configuration lines containing http."],
["Read the policy map named CPU.","Inspect policy statistics on the control plane."],
["Summarize spanning tree mode and defaults.","Inspect the MST region configuration."],
["List active IP routing protocol settings.","Read the running interface stanza for Gi3."],
["Summarize HSRP groups.","Read detailed HSRP state on Gi5."],
["Inspect VLAN ID 901 only.","Inspect mirror session 2."],
["Filter running configuration lines containing aaa authentication.","Read the VTY section of the running configuration."],
["List interface IP addresses in brief format.","Read the running interface stanza for Port-channel4."],
["Inspect IPv4 prefix list OWN.","Read the router bgp section of the running configuration."],
["Filter running configuration lines containing multicast-routing.","Inspect IPv4 PIM interfaces."],
["Inspect SLA operation 22 configuration.","Read SLA statistics for operation 22."],
["Inspect SSH server status.","Read the VTY section of the running configuration."]]
function build(form){
 const qs=examBank[form].map(([header,prompt,right,b,c,why,wrongB,wrongC,...more])=>{
  const [code,...title]=header.split(' ')
  const opts=[right,b,c,...more.filter((_,i)=>i%2===0)]
  const x={code,title:title.join(' '),prompt,opts,why,answer:0,order:shuffle(opts.map((_,i)=>i)),text:'Choose the best answer.'}
  if(more.length){
   x.multi=opts.length===4?[0,3]:[0,3,4]
   x.selected=[]
   x.text=(opts.length===4?'Choose two.':'Choose three.')+' Select the complete set for credit. Select again to remove.'
  }
  return x
 })
 for(const [code,prompt,cmd1,out1,cmd2,cmd3,out2,cmd4,why] of chains.slice(form*5,form*5+5)){
  qs.push({code,inspect:inspections[form*5+qs.length-45],title:'Incident response',prompt,steps:[cmd1,cmd2,cmd3,cmd4],outputs:[out1,'Change recorded. Inspect the remaining issue.',out2,'Sequence submitted.'],why,attempts:[],draft:'',text:'Enter IOS commands. Begin each fix in global configuration mode. Use one command per line. No configuration wrappers. A wrong step locks in a miss. You can still complete the incident.'})
 }
 for(const [code,title,prompt,...r] of visuals.slice(form*6,form*6+6)){
  const tuples=r.slice(0,3).map(t=>t.split('='))
  qs.push({code,title,prompt,targets:tuples.map(x=>x[0]),opts:[...tuples.map(x=>x[1]),r[3]],order:shuffle([0,1,2,3]),places:[0,1,2],why:r[4],a:[null,null,null],text:'Drag one item to each labeled position. One item is unused.'})
 }
 for(const [code,title,prompt,key,why] of written.slice(form*4,form*4+4)){
  qs.push({code,title,prompt,key,why,draft:'',text:title==='EEM'?'Enter one command per line.':'Type the requested result. Do not include markdown.'})
 }
 return shuffle(qs.map((x,i)=>({...x,version:3,id:letter(form)+'-'+(i+1),ms:0})))
}
function ios(s){
 return s.trim().toLowerCase().replace(/\b(?:gigabitethernet|gi)\s*(?=\d)/g,'gi')
 .replace(/\b(?:port-channel|po)\s*(?=\d)/g,'port-channel')
 .replace(/\bint(?:erfaces?)?\b/g,'interface')
 .replace(/\b(vlan|loopback)\s+(?=\d)/g,(v,i,at,txt)=>txt.slice(0,at).endsWith('interface ')?i:v)
 .replace(/\bsh(?=\s)/g,'show')
 .replace(/\bbr(?:i|ie)?\b/g,'brief').replace(/\brun\b/g,'running-config')
 .replace(/\bconf t\b/g,'configure terminal').replace(/\bno shut\b/g,'no shutdown')
 .replace(/\b(?:sec|sect)\b/g,'section').replace(/\binc\b/g,'include')
 .replace(/\s*\|\s*/g,' | ').replace(/eq https\b/g,'eq 443')
 .split(/[;\n]+/).map(x=>x.trim().replace(/\s+/g,' ')).filter(x=>x&&x!=='configure terminal'&&x!=='end').join(';')
}
function cliMatch(given,expected){
 // Named objects and pipe filters must retain their configured spelling.
 const sensitive=string=>[...string.matchAll(/(?:\|\s*(?:include|inc|section|sec|sect)\s+|(?:prefix-list|route-map|exporter|flow monitor|policy-map|class|group|authentication login|login authentication|authorization exec|access-group|access-list extended|access-lists|name|service-policy input)\s+)([a-z][\w.-]*)/gi)].map(m=>m[1]).filter(s=>!/^(?:line|router|aaa|ntp|http|netconf|multicast-routing|control-plane)$/i.test(s))
 if(JSON.stringify(sensitive(given))!==JSON.stringify(sensitive(expected)))return false
 const clean=s=>ios(s).replace(/(?:;exit)+$/,'')
  .replace(/\b(?:lo|loopback)\s*(?=\d)/g,'loopback')
  .replace(/(interface |standby )(?:vl|vlan)\s*(?=\d)/g,'$1vlan')
  .replace(/\b(?:etherch|etherchan)\b/g,'etherchannel')
  .replace(/\bsumm?(?=;|$)/g,'summary')
  .replace(/^(show )ip bgp\b/,'$1bgp ipv4 unicast')
  .replace(/^(show ip ospf )nei(?:gh)?$/,'$1neighbor')
  .replace(/(\d+\.\d+\.\d+\.\d+) 0\.0\.0\.0(?= |;|$)/g,'host $1')
  .replace(/(^|;)monitor session 1 source interface gi1(?=;|$)/g,'$1monitor session 1 source interface gi1 both')

  .replace(/;(instance 2 vlan|switchport trunk allowed vlan) (\d+(?:,\d+)*)$/,(_,prefix,list)=>';'+prefix+' '+[...new Set(list.split(',').map(Number))].sort((x,y)=>x-y).join(','))
 const a=clean(given),b=clean(expected)
 if(a===b)return true
 // Compare the resulting set only when the initial allowed list is known.
 for(const [initial,added] of [[[10,20],70],[[10,20,91],318]]){
  const target=';switchport trunk allowed vlan '+[...initial,added].join(',')
  const add=';switchport trunk allowed vlan add '+added
  if(!b.endsWith(target)&&!b.endsWith(add))continue
  const prefix=b.split(';')[0]
  if(added===318&&prefix!=='interface gi0/2')continue
  if(a===prefix+target||a===prefix+add)return true
 }
 if(b==='ip http secure-server;restconf'&&a==='restconf;ip http secure-server')return true
 if(b==='flow exporter out;destination 10.9.0.9;transport udp 2055'&&a==='flow exporter out;transport udp 2055;destination 10.9.0.9')return true
 if(b==='show ip access-lists web'&&a==='show access-lists web')return true
 if(b==='interface gi2;no ip ospf hello-interval'&&a==='interface gi2;ip ospf hello-interval 10')return true
 const lines=b.split(';')
 return lines.length===3&&/^interface /.test(lines[0])&&/^(standby|spanning-tree)/.test(lines[1])&&a===[lines[0],lines[2],lines[1]].join(';')
}
function canonical(v){
 if(Array.isArray(v))return v.map(canonical)
 if(v!==null&&typeof v==='object')return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]))
 return v
}
function accepts(x){
 try{
  if(x.title==='Python'||x.title==='JSON')return JSON.stringify(canonical(JSON.parse(x.draft)))===JSON.stringify(canonical(JSON.parse(x.key)))
  const tokens=s=>s.match(/"[^"]*"|[{};]|[^\s{};"]+|"/g)||[]
  if(x.title==='YANG')return JSON.stringify(tokens(x.draft).map(t=>t==='"name"'?'name':t))===JSON.stringify(tokens(x.key).map(t=>t==='"name"'?'name':t))
  const eem=s=>s.trim().split(/[;\n]+/).map(l=>l.trim().replace(/\s+/g,' ').replace(/"(.*)"$/,(_,v)=>'"'+(v.startsWith('sh ')?ios(v):v)+'"')).join(';')
  return eem(x.draft)===eem(x.key)
 }catch{return false}
}
function placed(x){
 if(x.multi)return x.selected.length===x.multi.length
 if(x.steps)return x.attempts.length===4
 if(x.key)return !!x.draft.trim()
 return x.targets?!x.a.includes(null):x.pick!=null
}
function solved(x){
 if(!placed(x))return false
 if(x.multi)return x.multi.every(i=>x.selected.includes(i))
 if(x.steps)return !x.miss&&x.steps.every((s,j)=>cliMatch(x.attempts[j],s))
 if(x.key)return accepts(x)
 return x.targets?x.a.every((v,i)=>v===i):x.pick===x.answer
}
function runStep(){
 if(!exam||Date.now()>=exam.end)return clock()
 const x=exam.q[exam.i],j=x.attempts.length
 if(!x.draft.trim()||j>=4)return
 if(cliMatch(x.draft,x.steps[j])){
  x.attempts.push(x.draft);x.draft='';x.retry=false
 }else{x.miss=x.retry=true;x.errors??=[];if(x.errors.length<8)x.errors.push([j,x.draft.slice(0,400)])}
 examScreen()
}
function plot(x){
 const bars={'Scheduler':[15,25,35],'Delay chart':[88,125,0],'CPU path':[64,128,256],'Application routing':[70,110,85]}[x.title]
 if(bars){
  const threshold={'Delay chart':100,'CPU path':96}[x.title]
  const y=v=>110-85*v/Math.max(...bars)
  return '<svg viewBox="0 0 390 154" aria-label="'+esc(x.title)+'">'+bars.map((v,i)=>'<rect x="'+(36+130*i)+'" y="'+y(v)+'" width="58" height="'+(110-y(v))+'" rx="4" fill="#087569"/><text x="'+(65+130*i)+'" y="127">'+'ABC'[i]+'</text><text x="'+(65+130*i)+'" y="144" style="font-size:12px">'+esc(x.targets[i])+'</text>').join('')+(threshold?'<path stroke="#df803e" stroke-width="2" stroke-dasharray="6 3" d="M6 '+y(threshold)+' H384"/><text x="196" y="15">Limit '+threshold+'</text>':'')+'</svg>'
 }
 if(['VXLAN header','Tunnel stack','YANG tree','Virtual host','Three tiers','ACL order','Time hierarchy','Route isolation'].includes(x.title)){
  return '<svg viewBox="0 0 390 147" aria-label="'+esc(x.title)+'">'+x.targets.map((t,i)=>'<rect x="'+(10+18*i)+'" y="'+(4+48*i)+'" width="'+(370-36*i)+'" height="42" rx="6" fill="'+['#d2f1eb','#b1e2dc','#91cec5'][i]+'"/><text x="195" y="'+(30+48*i)+'">'+'ABC'[i]+' · '+esc(t)+'</text>').join('')+'</svg>'
 }
 const tri=x.title==='STP triangle'
 const coords=tri?[[195,30],[70,130],[320,130]]:[[68,55],[195,55],[322,55]]
 const label=tri?['S1 · root','S2','S3']:x.targets
 return '<svg viewBox="0 0 390 '+(tri?166:104)+'" aria-label="'+esc(x.title)+'"><path stroke="#007668" stroke-width="3" fill="none" d="'+(tri?'M195 30 L70 130 H320 Z':'M68 55 H322')+'"/>'+coords.map(([u,v],j)=>'<rect x="'+(u-59)+'" y="'+(v-24)+'" width="118" height="48" rx="10" fill="#d2f1eb"/><text x="'+u+'" y="'+(v-4)+'">'+(tri?label[j]:'ABC'[j])+'</text><text x="'+u+'" y="'+(v+14)+'" style="font-size:10px">'+(tri?'':esc(label[j]))+'</text>').join('')+(tri?'<text x="105" y="78">A</text><text x="142" y="120">B</text><text x="243" y="120">C</text>':'')+'</svg>'
}
function inputPart(x){
 if(x.targets)return (x.holdout?'':plot(x))+'<div class="tiles" id="valuePool"></div><div class="tiles" id="valueZones"></div>'
 if(x.key||x.steps){
  const j=x.attempts?.length
  const info=x.steps?'<pre>'+esc(x.attempts.map((cmd,k)=>'> '+cmd+'\n'+x.outputs[k]).join('\n'))+'</pre>':''
  if(j===4)return info
  return info+(x.steps?'<b>Step '+(j+1)+' / 4 · '+(j%2?'Apply the fix':esc(x.inspect?.[j/2]||'Inspect state'))+'</b>':'')+'<textarea spellcheck="false" aria-label="Answer" style="width:100%;padding:12px;font:16px monospace" rows="5" oninput="exam.q[exam.i].draft=this.value;persist()">'+esc(x.draft)+'</textarea>'+(x.steps?'<button id="execute" onclick="runStep()">Run</button> '+(x.retry?'Check the command. Expected prefix: '+esc(x.steps[j].split(' ').slice(0,2).join(' '))+' …':''):'')
 }
 return (x.multi?'<p>'+x.selected.length+' / '+x.multi.length+' selected</p>':'')+x.order.map(i=>'<p><button style="width:100%" aria-pressed="'+marked(x,i)+'" onclick="pick('+i+')" '+(x.multi&&!marked(x,i)&&placed(x)?'disabled':'')+'>'+(marked(x,i)?'✓ ':'')+esc(x.opts[i])+'</button></p>').join('')
}
function detail(x,j){
 const actual=x.steps?x.attempts.join('\n')+(x.miss?'\nFehlversuch registriert':''):x.key?x.draft:x.targets?x.a.map((v,i)=>x.targets[i]+' → '+(x.opts[v]??'—')).join('\n'):x.multi?x.selected.map(i=>x.opts[i]).join('\n'):x.opts[x.pick]
 const answer=x.steps?x.steps.join('\n').replaceAll(';','\n'):x.key?x.key.replaceAll(x.title==='EEM'?';':'\u0000','\n'):x.targets?x.targets.map((t,k)=>t+' → '+x.opts[k]).join('\n'):answers(x)
 return '<details><summary class="'+(solved(x)?'':'bad')+'">'+(j+1)+' · '+x.code+' · '+esc(x.title)+' · '+(solved(x)?'Richtig':placed(x)?'Falsch':'Offen')+'</summary><article>'+esc(x.prompt)+'</article>Deine Antwort<pre>'+esc(actual||'—')+'</pre>Lösung<pre>'+esc(answer)+'</pre>'+(x.version>=3?debrief(x):esc(x.why))+studyLinks(x.code)+'</details>'
}