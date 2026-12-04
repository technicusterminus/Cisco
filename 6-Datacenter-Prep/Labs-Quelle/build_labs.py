"""Erzeugt die Lab-Dateien in ../labs/*.json.

Aufruf: python3 Labs-Quelle/build_labs.py
Jedes Lab: Startkonfiguration (APIC-JSON), simulierte Hosts/Router, Aufgaben,
automatische Pruefungen und Musterloesung.
"""
import json
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'labs')
L101, L102, L103, L104 = 'SAL1931LA01', 'SAL1931LA02', 'SAL1931LA03', 'SAL1931LA04'


# ----------------------------------------------------------------------------
# Bausteine
# ----------------------------------------------------------------------------

def mo(cls, attrs=None, *children):
    body = {'attributes': attrs or {}}
    if children:
        body['children'] = [c for c in children if c]
    return {cls: body}


def access(pool, vfrom, vto, dom, aaep, ipg, ifp, sel, pfrom, pto, swp, nfrom, nto, l3=False, pg_cls='infraAccPortGrp',
           pg_extra=(), extra_infra=()):
    domcls = 'l3extDomP' if l3 else 'physDomP'
    domdn = ('uni/l3dom-%s' if l3 else 'uni/phys-%s') % dom
    pgrn = ('accportgrp-%s' if pg_cls == 'infraAccPortGrp' else 'accbundle-%s') % ipg
    return mo('polUni', {},
              mo('infraInfra', {},
                 mo('fvnsVlanInstP', {'name': pool, 'allocMode': 'static'},
                    mo('fvnsEncapBlk', {'from': 'vlan-%d' % vfrom, 'to': 'vlan-%d' % vto})),
                 mo('infraAttEntityP', {'name': aaep}, mo('infraRsDomP', {'tDn': domdn})),
                 *extra_infra,
                 mo('infraFuncP', {}, mo(pg_cls, dict({'name': ipg}, **({'lagT': 'node'} if pg_cls == 'infraAccBndlGrp' else {})),
                                         mo('infraRsAttEntP', {'tDn': 'uni/infra/attentp-%s' % aaep}), *pg_extra)),
                 mo('infraAccPortP', {'name': ifp},
                    mo('infraHPortS', {'name': sel, 'type': 'range'},
                       mo('infraPortBlk', {'name': 'block2', 'fromPort': str(pfrom), 'toPort': str(pto)}),
                       mo('infraRsAccBaseGrp', {'tDn': 'uni/infra/funcprof/%s' % pgrn}))),
                 mo('infraNodeP', {'name': swp},
                    mo('infraLeafS', {'name': '%d-%d' % (nfrom, nto), 'type': 'range'},
                       mo('infraNodeBlk', {'name': 'blk', 'from_': str(nfrom), 'to_': str(nto)})),
                    mo('infraRsAccPortP', {'tDn': 'uni/infra/accportprof-%s' % ifp}))),
              mo(domcls, {'name': dom}, mo('infraRsVlanNs', {'tDn': 'uni/infra/vlanns-[%s]-static' % pool})))


def bd(name, vrf, subnet=None, scope='private', l3out=None, **kw):
    a = {'name': name}
    a.update(kw)
    return mo('fvBD', a, mo('fvRsCtx', {'tnFvCtxName': vrf}),
              mo('fvSubnet', {'ip': subnet, 'scope': scope}) if subnet else None,
              mo('fvRsBDToOut', {'tnL3extOutName': l3out}) if l3out else None)


def path(node, port):
    return 'topology/pod-1/paths-%d/pathep-[%s]' % (node, port)


def epg(name, bdname, dom='uni/phys-PhysDom-Server', ports=(), prov=(), cons=()):
    kids = [mo('fvRsBd', {'tnFvBDName': bdname})]
    if dom:
        kids.append(mo('fvRsDomAtt', {'tDn': dom}))
    for tdn, vlan in ports:
        kids.append(mo('fvRsPathAtt', {'tDn': tdn, 'encap': 'vlan-%d' % vlan, 'mode': 'regular'}))
    kids += [mo('fvRsProv', {'tnVzBrCPName': c}) for c in prov]
    kids += [mo('fvRsCons', {'tnVzBrCPName': c}) for c in cons]
    return mo('fvAEPg', {'name': name}, *kids)


def filt(name, *entries):
    return mo('vzFilter', {'name': name}, *[mo('vzEntry', e) for e in entries])


def contract(name, filters, scope='context', rev='yes'):
    return mo('vzBrCP', {'name': name, 'scope': scope},
              mo('vzSubj', {'name': 'subj', 'revFltPorts': rev}, *[mo('vzRsSubjFiltAtt', {'tnVzFilterName': f}) for f in filters]))


def host(name, mac, ip, gw, vlan, links, bond='none', descr=''):
    return {'name': name, 'mac': mac, 'ip': ip, 'gw': gw, 'vlan': vlan, 'links': links, 'bond': bond, 'descr': descr}


def router(name, serial, port, ip, proto, vlan=0, mtu=1500, area='0.0.0.1', asn='65100', peer_as='65001',
           networks=('8.8.8.0/24', '1.1.1.0/24'), advertise=('0.0.0.0/0',), static_back=(), rid='172.16.255.1'):
    return {'name': name, 'serial': serial, 'port': port, 'vlan': vlan, 'ip': ip, 'mtu': mtu, 'protocol': proto,
            'routerId': rid,
            'ospf': {'area': area, 'areaType': 'regular', 'hello': 10, 'dead': 40, 'nwT': 'bcast', 'mtuIgnore': False},
            'bgp': {'asn': asn, 'peerAs': peer_as}, 'networks': list(networks), 'advertise': list(advertise),
            'staticBack': list(static_back)}


SERVER_ACCESS = access('VLAN-Pool-Server', 100, 199, 'PhysDom-Server', 'AAEP-Server', 'IPG-Server-Access',
                       'IntProf-Leaf101-102', 'Server-Ports', 1, 10, 'SwProf-Leaf101-102', 101, 102)

WEB1 = host('web1', '00:50:56:10:10:11', '10.10.10.11/24', '10.10.10.1', 110, [[L101, 'eth1/1']], descr='Webserver')
APP1 = host('app1', '00:50:56:10:20:11', '10.10.20.11/24', '10.10.20.1', 120, [[L102, 'eth1/2']], descr='Applikationsserver')
JUMP1 = host('jump1', '00:50:56:10:40:11', '10.10.40.11/24', '10.10.40.1', 140, [[L101, 'eth1/5']], descr='Jump-Host der Admins')


def shop_tenant(with_contracts=False, with_mgmt=False, web_l3out=None):
    kids = [mo('fvCtx', {'name': 'Prod'}),
            bd('BD-Web', 'Prod', '10.10.10.1/24', 'public' if web_l3out else 'private', web_l3out),
            bd('BD-App', 'Prod', '10.10.20.1/24')]
    if with_mgmt:
        kids.append(bd('BD-Mgmt', 'Prod', '10.10.40.1/24'))
    web_cons = ['web-to-app'] if with_contracts else []
    app_prov = ['web-to-app'] if with_contracts else []
    eps = [epg('Web', 'BD-Web', ports=[(path(101, 'eth1/1'), 110)], cons=web_cons),
           epg('App', 'BD-App', ports=[(path(102, 'eth1/2'), 120)], prov=app_prov)]
    if with_mgmt:
        eps.append(epg('Mgmt', 'BD-Mgmt', ports=[(path(101, 'eth1/5'), 140)]))
    kids.append(mo('fvAp', {'name': 'Webshop'}, *eps))
    if with_contracts:
        kids.append(filt('tcp-8080', {'name': 'tcp-8080', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '8080', 'dToPort': '8080'}))
        kids.append(contract('web-to-app', ['tcp-8080', 'icmp']))
    return mo('fvTenant', {'name': 'Shop'}, *kids)


def check(desc, typ, **kw):
    d = {'desc': desc, 'type': typ}
    d.update(kw)
    return d


def task(title, text, hint=None):
    t = {'title': title, 'text': text}
    if hint:
        t['hint'] = hint
    return t


LABS = []
BGP_TREE = mo('polUni', {}, mo('fabricInst', {}, mo('bgpInstPol', {'name': 'default'}, mo('bgpAsP', {'asn': '65001'}),
                                                    mo('bgpRRP', {}, mo('bgpRRNodePEp', {'id': '201'}), mo('bgpRRNodePEp', {'id': '202'})))))


def lab(**kw):
    LABS.append(kw)


# ----------------------------------------------------------------------------
# Lab 00 - Day 0: APIC-Ersteinrichtung
# ----------------------------------------------------------------------------
SETUP00 = {'fabricName': 'DC-FRA', 'fabricId': '1', 'ctrlCount': '1', 'podId': '1', 'standby': 'NO', 'ctrlId': '1',
           'ctrlName': 'apic1', 'tepPool': '10.0.0.0/16', 'infraVlan': '3967', 'gipo': '225.0.0.0/15',
           'oobIp': '192.168.10.1/24', 'oobGw': '192.168.10.254', 'speed': 'auto', 'strong': 'Y', 'pwd': 'Fabric!2026'}
lab(id='00-day0-apic-setup', title='00 Day 0: APIC-Ersteinrichtung', topic='Fabric-Inbetriebnahme', level='Einstieg',
    duration='20 min', fabric='factory', kind='requirements', modes=['guided', 'exam'],
    prerequisites=[], tools=['APIC-Konsole (Setup-Dialog)', 'Fabric > Inventory > Fabric Membership',
                             'CLI: cat /data/data_admin/sam_exported.config, acidiag avread, show controller'],
   
    goals=['Den Setup-Dialog des APIC an der Konsole durchlaufen', 'Wissen, welche Werte sich später nicht mehr ändern lassen '
           '(TEP-Pool, Infra-VLAN, Fabric-Name, Pod-ID)', 'Die Werte am APIC per CLI verifizieren'],
    intro='Der APIC steht frisch ausgepackt im Rack, die Konsole (CIMC-KVM) ist offen. Nach dem Laden des Labs startet der '
          '**Setup-Dialog** – die GUI ist erst danach erreichbar.\n\n**Vorgaben aus dem Low-Level-Design:**\n'
          '- Fabric Name **DC-FRA**, Fabric ID 1, **ein** Controller, Pod 1, Controller-Name apic1\n'
          '- TEP-Pool **10.0.0.0/16**, Infra-VLAN **3967**, GIPo 225.0.0.0/15\n'
          '- OOB **192.168.10.1/24**, Gateway **192.168.10.254**\n'
          '- Admin-Passwort **Fabric!2026** (Strong Passwords an)\n\n'
          'Ordne vor der Eingabe die Netze zu: Über OOB (Out-of-Band) erreichst du die Verwaltung. Aus dem TEP-Pool '
          'erhalten die Tunnelendpunkte der Fabric ihre IP-Adressen. Das Infra-VLAN verbindet unter anderem den APIC mit den Leaves. '
          'Der GIPo-Bereich enthält Multicast-Gruppen für die Verteilung von Verkehr innerhalb der Fabric.',
    requirements=['Der APIC ist nach den Vorgaben des Designs eingerichtet; der Cluster ist mit einem Controller vollständig (Fully Fit).', 'Der Admin-Zugang ist mit dem neuen Passwort gesichert, das Standardpasswort funktioniert nicht mehr.', 'leaf101 (SAL1931LA01) und leaf102 (SAL1931LA02) sind als Node 101 und 102 registriert und aktiv.'],
    limits=['Der Setup-Dialog ist nachgebaut; Hardware-Checks, CIMC und Cluster-Synchronisation mit mehreren APICs fehlen.'],
    hints=['**Konzept:** Einige Werte aus dem Setup-Dialog sind später nicht mehr änderbar (Fabric-Name, TEP-Pool, Infra-VLAN, Pod-ID). Die Vorschläge in eckigen Klammern passen nicht immer zum Design.', '**Wo:** Konsole des APIC (Setup-Dialog), danach GUI-Login und *Fabric > Inventory > Fabric Membership*.', '**Prüfschritte:** Die Zusammenfassung vor dem Anwenden genau lesen. Danach `cat /data/data_admin/sam_exported.config` und `acidiag avread`.', '**Lösung:** Fabric DC-FRA, ID 1, **1** aktiver Controller (Vorschlag ist 3), Pod 1, apic1, TEP 10.0.0.0/16, Infra-VLAN 3967, GIPo 225.0.0.0/15, OOB 192.168.10.1/24 GW .254, Strong Passwords Y, Passwort Fabric!2026. Danach die beiden Leafs registrieren.'],
    cause='Der APIC ist im Werkszustand.',
    tasks=[],
    checks=[check('Fabric Name DC-FRA', 'setup', attrs={'fabricName': 'DC-FRA'}),
            check('Ein Controller im Cluster', 'setup', attrs={'ctrlCount': '1'}),
            check('TEP-Pool 10.0.0.0/16 und Infra-VLAN 3967', 'setup', attrs={'tepPool': '10.0.0.0/16', 'infraVlan': '3967'}),
            check('OOB 192.168.10.1/24 mit Gateway 192.168.10.254', 'setup', attrs={'oobIp': '192.168.10.1/24', 'oobGw': '192.168.10.254'}),
            check('leaf101 aktiv (101)', 'node', serial=L101, id=101, name='leaf101'),
            check('leaf102 aktiv (102)', 'node', serial=L102, id=102, name='leaf102'),
            check('Strong Passwords aktiv', 'setup', attrs={'strong': 'Y'}, category='security'),
            check('admin meldet sich mit dem neuen Passwort an', 'login', user='admin', pwd='Fabric!2026', role='admin', category='security'),
            check('Das Standardpasswort funktioniert nicht mehr', 'login', user='admin', pwd='admin', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Welche Werte lassen sich nach dem Setup nur durch Neuaufsetzen ändern?', 'options': ['Fabric-Name, TEP-Pool, Infra-VLAN, Pod-ID', 'OOB-Adresse und Gateway', 'Das Admin-Passwort', 'Alle'], 'answer': 0, 'explain': 'Deshalb kommen sie aus dem Low-Level-Design und nicht aus dem Bauch.'}, {'id': 'q2', 'q': 'Was passiert, wenn man bei einem einzelnen APIC „3 active controllers“ übernimmt?', 'options': ['Der Cluster wird nie Fully Fit, weil zwei Controller fehlen', 'Nichts', 'Der APIC startet nicht', 'Es entstehen drei virtuelle APICs'], 'answer': 0, 'explain': '`acidiag avread` zeigt den Zustand des Clusters.'}],
    solution='Setup-Antworten: Fabric name **DC-FRA**, fabric ID 1, number of active controllers **1**, POD ID 1, controller ID 1, '
             'name apic1, TEP pool 10.0.0.0/16, infra VLAN 3967, GIPo 225.0.0.0/15, OOB 192.168.10.1/24, Gateway 192.168.10.254, '
             'Strong Passwords Y, Passwort Fabric!2026. Danach im Fabric Membership die beiden Leafs registrieren.')

# ----------------------------------------------------------------------------
# Lab 01 - Fabric Discovery
# ----------------------------------------------------------------------------
lab(id='01-fabric-discovery', title='01 Fabric Discovery: physische und logische Sicht', topic='Fabric-Inbetriebnahme',
    level='Einstieg', duration='30 min', fabric='empty', kind='requirements', modes=['guided', 'exam'],
    prerequisites=[], tools=['Fabric > Inventory > Fabric Membership', 'Fabric > Inventory > Topology', 'System > System Settings',
                             'CLI: acidiag fnvread, show lldp neighbors, show vrf, show endpoint'],
    goals=['Die Reihenfolge der Fabric Discovery verstehen (APIC-Leaf, Spines, übrige Leafs)',
           'Physische Sicht (Switches, Links) und logische Sicht (Tenant, VRF, BD, EPG) auseinanderhalten',
           'Sehen, dass die logische Konfiguration erst wirkt, wenn die physische Fabric steht'],
    intro='Die Fabric ist frisch verkabelt, aber noch kein Switch ist registriert. Der APIC sieht per LLDP zunächst nur die Leafs, an '
          'denen er direkt hängt. Ein Discovery-Schritt dauert im Simulator 20 Sekunden (einstellbar unter *Simulation > Einstellungen*).\n\n'
          'Die Konfiguration des Webshops liegt schon auf dem APIC: Tenant Shop mit VRF Prod, den BDs Web und App, den EPGs Web und App '
          'und dem Contract web-to-app (TCP 8080, Ping). web1 hängt an leaf101 eth1/1, app1 an leaf102 eth1/2.\n\n'
          '**Namensplan:**\n\n| Seriennummer | Node ID | Name |\n|---|---|---|\n| SAL1931LA01 | 101 | leaf101 |\n'
          '| SAL1931LA02 | 102 | leaf102 |\n| SAL1931LA03 | 103 | leaf103 |\n| SAL1931LA04 | 104 | leaf104 |\n'
          '| FDO2219SP01 | 201 | spine201 |\n| FDO2219SP02 | 202 | spine202 |\n\nDie Fabric nutzt das AS 65001.',
    requirements=['Alle sechs Switches sind nach dem Namensplan registriert und aktiv.',
                  'Die Fabric kann externe Routen intern verteilen (AS 65001, beide Spines übernehmen diese Rolle).',
                  'Der Webshop funktioniert: web1 erreicht app1 auf TCP 8080 und per Ping.',
                  'An der Policy des Webshops wird nichts geändert.'],
    limits=['Discovery ist vereinfacht: LLDP-Nachbarschaft, Registrierung, Zustände discovering/active. DHCP, TEP-Vergabe im Detail '
            'und Firmware-Abgleich beim Join werden nicht gezeigt.'],
    hints=['**Konzept:** Physisch entdeckt die Fabric sich schrittweise: Erst wenn ein Switch registriert und aktiv ist, sieht der APIC '
           'dessen Nachbarn. Logisch ist der Tenant nur eine Beschreibung – deployed wird er erst auf aktive Leafs, an denen seine '
           'Endpoints hängen.',
           '**Wo:** *Fabric > Inventory > Fabric Membership* (Nodes Pending Registration), *Fabric > Inventory > Topology*, '
           '*System > System Settings > BGP Route Reflector*.',
           '**Prüfschritte:** `acidiag fnvread` auf dem APIC. Auf leaf101 `show lldp neighbors`. Nach der Registrierung: `show vrf` '
           'auf leaf101 und leaf103 vergleichen – wo ist die VRF Shop:Prod deployed und warum?',
           '**Lösung:** Erst leaf101 und leaf102 registrieren, dann spine201 und spine202, dann leaf103 und leaf104 (jeweils nach '
           'Namensplan). BGP Route Reflector: AS 65001, Nodes 201 und 202. Den Tenant nicht anfassen; web1 und app1 werden gelernt, '
           'sobald ihre Leafs aktiv sind.'],
    cause='Kein Switch ist registriert. Die Tenant-Konfiguration kann deshalb nirgends deployed werden, web1 und app1 sind nicht gelernt.',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True)], hosts=[WEB1, APP1], tasks=[],
    checks=[check('leaf101 aktiv (101)', 'node', serial=L101, id=101, name='leaf101'),
            check('leaf102 aktiv (102)', 'node', serial=L102, id=102, name='leaf102'),
            check('spine201 aktiv (201)', 'node', serial='FDO2219SP01', id=201, name='spine201'),
            check('spine202 aktiv (202)', 'node', serial='FDO2219SP02', id=202, name='spine202'),
            check('leaf103 aktiv (103)', 'node', serial=L103, id=103, name='leaf103'),
            check('leaf104 aktiv (104)', 'node', serial=L104, id=104, name='leaf104'),
            check('Fabric-AS 65001', 'exists', dn='uni/fabric/bgpInstP-default/as', attrs={'asn': '65001'}),
            check('spine201 verteilt Routen in der Fabric', 'exists', dn='uni/fabric/bgpInstP-default/rr/node-201'),
            check('spine202 verteilt Routen in der Fabric', 'exists', dn='uni/fabric/bgpInstP-default/rr/node-202'),
            check('web1 → app1 TCP 8080', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('web1 → app1 Ping', 'traffic', src='web1', dst='app1', proto='icmp', expect=True),
            check('web1 → app1 SSH bleibt blockiert', 'traffic', src='web1', dst='app1', proto='tcp', port=22, expect=False,
                  reason='POLICY_', category='security'),
            check('Policy unverändert: Web → App nur TCP 8080 und Ping', 'exposure', src='web1', dst='app1',
                  allow=['tcp/8080', 'icmp'], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum erscheinen die Spines erst, nachdem leaf101 aktiv ist?',
                'options': ['Der APIC sieht nur direkte LLDP-Nachbarn aktiver Switches; die Spines hängen an den Leafs, nicht am APIC',
                            'Spines werden immer zuletzt registriert, egal wie verkabelt', 'Weil die Spines ein anderes Image brauchen',
                            'Weil die Route Reflector Policy fehlt'],
                'answer': 0, 'explain': 'Discovery folgt der Verkabelung: APIC → Leaf → Spine → übrige Leafs.'},
               {'id': 'q2', 'q': 'Nach der Registrierung: Auf welchen Leafs ist die VRF Shop:Prod deployed?',
                'options': ['Auf leaf101 und leaf102 – dort hängen Endpoints ihrer EPGs', 'Auf allen vier Leafs', 'Nur auf den Spines',
                            'Nur auf dem APIC'],
                'answer': 0, 'explain': 'Die ACI deployed VRF, BD und EPG nur dort, wo sie gebraucht werden (`show vrf` auf leaf103 zeigt sie nicht).'},
               {'id': 'q3', 'q': 'Was ist physisch, was logisch?',
                'options': ['Physisch: Switches, Links, Ports. Logisch: Tenant, VRF, BD, EPG, Contract',
                            'Physisch: BD und VRF. Logisch: Ports', 'Alles ist logisch', 'EPGs sind physische Ports'],
                'answer': 0, 'explain': 'Die Access Policies verbinden beide Welten: Sie sagen, welche Ports welche VLANs für welche Domain tragen.'}],
    solution='Fabric Membership: die sechs Seriennummern in der Reihenfolge leaf101/leaf102 → spine201/spine202 → '
             'leaf103/leaf104 registrieren. Per REST geht das mit `POST /api/mo/uni/controller/nodeidentpol.json` und '
             '`{"fabricNodeIdentP":{"attributes":{"serial":"SAL1931LA01","nodeId":"101","name":"leaf101"}}}`.\n\n'
             'BGP Route Reflector: `uni/fabric/bgpInstP-default/as` mit `asn=65001`, darunter `rr/node-201` und `rr/node-202`.')

# ----------------------------------------------------------------------------
# Lab 02 - Access Policies
# ----------------------------------------------------------------------------
lab(id='02-access-policies', title='02 Access Policies: vom VLAN zum Port', topic='Access Policies',
    level='Einstieg', duration='30 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Fabric ist registriert (Lab 01 oder Ausgangszustand „discovered“)'],
    tools=['Fabric > Access Policies', 'Tab Faults an der EPG', 'Traffic-Test', 'CLI auf dem Leaf: show vlan extended, show endpoint'],
    goals=['Verstehen, warum eine EPG mit Static Port allein noch keinen Endpoint lernt',
           'Die Access-Policy-Kette vom VLAN bis zum physischen Port aufbauen', 'Fault F0467 lesen und als Diagnose nutzen'],
    intro='Der Tenant **Lab02** ist fertig: Die EPG **Server** verweist auf die Physical Domain **PhysDom-Server** und hat Static Ports '
          'auf leaf101 eth1/1 und leaf102 eth1/1 mit **vlan-100**. Die Hosts **h1** (10.0.100.11) und **h2** (10.0.100.12) sind '
          'angeschlossen und senden mit VLAN 100.\n\nTrotzdem lernt die Fabric keinen Endpoint, und die EPG meldet einen Fault. '
          'Schau dir zuerst den Fault an und teste h1 → h2.',
    requirements=['h1 und h2 werden in der EPG Server gelernt und erreichen sich per Ping.',
                  'Die EPG Server meldet keinen F0467 mehr.',
                  'Die Physical Domain heißt **PhysDom-Server** (darauf verweist die EPG). Alle anderen Namen sind frei wählbar.',
                  'Die Freigabe für PhysDom-Server umfasst genau eth1/1 bis eth1/10 auf leaf101 und leaf102 sowie die statischen VLANs 100 bis 199.',
                  'An einem freien Server-Port (h9 an leaf101 eth1/5) darf niemand in die EPG Server kommen.'],
    limits=['Die VLAN-Vergabe wird statisch modelliert; dynamische Pools gibt es nur für VMM.',
            'Interface-Policies wie CDP, LLDP oder Link Level werden gespeichert, beeinflussen das Lernen aber nicht.'],
    hints=['**Konzept:** Eine EPG sagt nur, *welches* VLAN auf *welchem* Port zu ihr gehört. Ob der Port dieses VLAN überhaupt '
           'benutzen darf, entscheiden die **Access Policies**. Über die Domain ist beides verbunden.',
           '**Beteiligte Objekte:** VLAN Pool → Physical Domain → Attachable Access Entity Profile (AAEP) → Interface Policy Group → '
           'Interface Profile mit Port Selector → Switch Profile mit Leaf Selector. Die Domain verbindet Pool und EPG.',
           '**Prüfschritt:** Der F0467 an der EPG nennt den Grund (z. B. *invalid-vlan* oder *invalid-path*). Unter '
           '**Fabric > Access Policies**: Pools > VLAN, Physical and External Domains, Policies > Global > AAEP, '
           'Interfaces > Leaf Interfaces > Policy Groups und Profiles, Switches > Leaf Switches > Profiles. Auf leaf101 '
           '`show vlan extended` – taucht vlan-100 auf?',
           '**Lösung:** VLAN Pool (static, vlan-100 bis vlan-199) → Physical Domain **PhysDom-Server** mit dem Pool → AAEP mit der '
           'Domain → Leaf Access Port Policy Group mit dem AAEP → Interface Profile mit Port Selector 1/1-10 und der Policy Group → '
           'Switch Profile mit Leaf Selector 101-102 und dem Interface Profile. Das Interface Profile hängt am Switch Profile, '
           'nicht am Leaf Selector.'],
    cause='Im Ausgangszustand gibt es keine Access Policies: Die Domain PhysDom-Server existiert nicht, kein Pool, kein AAEP, kein '
          'Port ist freigeschaltet. Der Traffic-Test endet mit EP_NOT_LEARNED, die EPG meldet F0467.',
    config=[mo('fvTenant', {'name': 'Lab02'}, mo('fvCtx', {'name': 'VRF1'}), bd('BD-Server', 'VRF1', '10.0.100.1/24'),
               mo('fvAp', {'name': 'AP1'}, epg('Server', 'BD-Server', ports=[(path(101, 'eth1/1'), 100), (path(102, 'eth1/1'), 100)])))],
    hosts=[host('h1', '00:50:56:02:00:01', '10.0.100.11/24', '10.0.100.1', 100, [[L101, 'eth1/1']]),
           host('h2', '00:50:56:02:00:02', '10.0.100.12/24', '10.0.100.1', 100, [[L102, 'eth1/1']]),
           host('h9', '00:50:56:02:00:09', '10.0.100.19/24', '10.0.100.1', 100, [[L101, 'eth1/5']], descr='Fremdgerät an einem freien Server-Port')],
    tasks=[],
    checks=[check('h1 in EPG Server gelernt', 'endpoint', host='h1', epg='uni/tn-Lab02/ap-AP1/epg-Server'),
            check('h2 in EPG Server gelernt', 'endpoint', host='h2', epg='uni/tn-Lab02/ap-AP1/epg-Server'),
            check('Ping h1 → h2', 'traffic', src='h1', dst='h2', proto='icmp', expect=True),
            check('Kein F0467 mehr im Tenant Lab02', 'nofaults', under='uni/tn-Lab02', code='F0467'),
            check('Physical Domain PhysDom-Server vorhanden', 'exists', dn='uni/phys-PhysDom-Server'),
            check('PhysDom-Server auf allen vorgesehenen Serverports', 'accessports', domain='uni/phys-PhysDom-Server',
                  nodes=[101, 102], first=1, last=10),
            check('Statischer VLAN-Bereich der Physical Domain', 'staticvlans', domain='uni/phys-PhysDom-Server', first=100, last=199),
            check('Fremdgerät h9 an leaf101 eth1/5 (ohne EPG-Bindung) bekommt keinen Zugang', 'traffic', src='h9', dst='h1', proto='icmp', expect=False,
                  reason='EP_NOT_LEARNED', category='security')],
    questions=[{'id': 'q1', 'q': 'Warum hat der Static Port an der EPG allein nicht gereicht?',
                'options': ['Der Static Port war falsch geschrieben', 'Ohne Access Policies darf der Port das VLAN nicht benutzen – die Domain verbindet EPG und Pool',
                            'Es fehlte ein Contract', 'Die Bridge Domain hatte kein Subnetz'],
                'answer': 1, 'explain': 'Die EPG-Seite (Tenant) und die Port-Seite (Access Policies) werden über die Domain zusammengeführt. '
                                        'Fehlt die Port-Seite, meldet die EPG F0467 und lernt nichts.'},
               {'id': 'q2', 'q': 'Was verbindet der AAEP?',
                'options': ['VLAN Pool und Bridge Domain', 'Interface Policy Group und Domain(s)', 'Switch Profile und Leaf', 'EPG und Contract'],
                'answer': 1, 'explain': 'Der AAEP sagt, welche Domains (und damit VLANs) an den Ports einer Policy Group erlaubt sind.'},
               {'id': 'q3', 'q': 'h9 hängt an eth1/5, ein freigeschalteter Port, und sendet VLAN 100. Warum wird er trotzdem nicht gelernt?',
                'options': ['Die Access Policies erlauben nur VLAN und Port – erst die EPG-Bindung (Static Port) ordnet den Verkehr einer EPG zu',
                            'VLAN 100 ist nur auf leaf102 erlaubt', 'h9 hat die falsche IP', 'Ein Taboo Contract blockiert ihn'],
                'answer': 0, 'explain': 'Access Policies schalten frei, was ein Port darf. Die Zuordnung zu einer EPG kommt erst aus dem Tenant. '
                                        'Deshalb gehört eine Bindung nur an die Ports, an denen der Server wirklich hängt.'}],
    solution='Die komplette Kette als JSON (POST an /api/mo/uni.json):\n\n`' + json.dumps(SERVER_ACCESS) + '`')

# ----------------------------------------------------------------------------
# Lab 03 - Tenant
# ----------------------------------------------------------------------------
lab(id='03-tenant-epg', title='03 Tenant, VRF, Bridge Domains und EPGs', topic='Tenant-Design', level='Einstieg',
    duration='30 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 02: Access Policies'], tools=['Tenants > Add Tenant', 'Traffic-Test', 'CLI: show zoning-rule, show endpoint'],
    goals=['Einen Tenant mit VRF, Bridge Domains und Subnetzen anlegen', 'Endpoints über die EPG an Ports und VLANs binden',
           'Erleben, dass Routing zwischen EPGs ohne Contract an der Policy endet'],
    intro='Die Access Policies sind vorhanden: Server-Ports 1-10 auf leaf101 und leaf102, VLANs 100-199, Physical Domain '
          '**PhysDom-Server**. Baue den Tenant für einen Webshop.\n\n- **web1**: 10.10.10.11/24, Gateway 10.10.10.1, leaf101 eth1/1, '
          'sendet mit VLAN 110\n- **app1**: 10.10.20.11/24, Gateway 10.10.20.1, leaf102 eth1/2, sendet mit VLAN 120',
    requirements=['Namenskonvention: Tenant **Shop**, VRF **Prod**, Bridge Domains **BD-Web** und **BD-App**, Application Profile '
                  '**Webshop**, EPGs **Web** und **App** (die folgenden Labs bauen darauf auf).',
                  'web1 gehört zur EPG Web, app1 zur EPG App, beide werden gelernt.',
                  'Beide Hosts erreichen ihr Default Gateway in der ACI.',
                  'Zwischen Web und App gibt es noch keine Freigabe.'],
    limits=['Policy Enforcement ist Ingress (Default), die Wirkung von Ingress/Egress wird nicht unterschieden.'],
    hints=['**Konzept:** Ein Tenant enthält das Routing (VRF), die Layer-2-Domänen mit Gateways (Bridge Domains) und die '
           'Sicherheitsgruppen (EPGs). Eine EPG ist kein VLAN: Das VLAN gilt nur am Port und ordnet den Verkehr dort der EPG zu.',
           '**Beteiligte Objekte:** VRF, Bridge Domain mit Subnetz (= Gateway-IP), Application Profile, EPG mit Bridge Domain, '
           'Domain-Zuordnung und Port-Bindung mit VLAN-Encap.',
           '**Prüfschritt:** Nach dem Anlegen im Tab *Operational* der EPG nachsehen, ob der Host gelernt wird. Falls nicht: Fault '
           'F0467 an der EPG lesen (fehlt die Domain? stimmt das VLAN?). Traffic-Test web1 → 10.10.10.1.',
           '**Lösung:** Tenant Shop → VRF Prod → BD-Web (Subnetz 10.10.10.1/24) und BD-App (10.10.20.1/24) im VRF Prod → AP Webshop '
           '→ EPG Web (BD-Web) und EPG App (BD-App), beide mit Domain PhysDom-Server → Static Ports: Web leaf101 eth1/1 vlan-110, '
           'App leaf102 eth1/2 vlan-120. web1 → app1 bleibt blockiert: Implicit Deny, CLI `show zoning-rule` zeigt nur die Default-Regeln.'],
    cause='Im Ausgangszustand gibt es den Tenant noch nicht.',
    config=[SERVER_ACCESS], hosts=[WEB1, APP1], tasks=[],
    checks=[check('VRF Shop/Prod', 'exists', dn='uni/tn-Shop/ctx-Prod'),
            check('BD-Web mit 10.10.10.1/24 im VRF Prod', 'exists', dn='uni/tn-Shop/BD-BD-Web/subnet-[10.10.10.1/24]'),
            check('BD-App mit 10.10.20.1/24', 'exists', dn='uni/tn-Shop/BD-BD-App/subnet-[10.10.20.1/24]'),
            check('web1 gelernt in EPG Web', 'endpoint', host='web1', epg='uni/tn-Shop/ap-Webshop/epg-Web'),
            check('app1 gelernt in EPG App', 'endpoint', host='app1', epg='uni/tn-Shop/ap-Webshop/epg-App'),
            check('web1 pingt sein Gateway', 'traffic', src='web1', dst='10.10.10.1', expect=True),
            check('app1 pingt sein Gateway', 'traffic', src='app1', dst='10.10.20.1', expect=True),
            check('web1 → app1 ist ohne Contract durch die Policy blockiert', 'traffic', src='web1', dst='app1', expect=False,
                  reason='POLICY_', category='security'),
            check('Least Privilege: noch keine Freigabe Web → App', 'exposure', src='web1', dst='app1', allow=[], category='security')],
    questions=[{'id': 'q1', 'q': 'web1 erreicht sein Gateway, aber nicht app1. Woran liegt es?',
                'options': ['Zwischen BD-Web und BD-App fehlt eine Route', 'Zwischen den EPGs Web und App gibt es keinen Contract',
                            'app1 ist nicht gelernt', 'VLAN 110 und 120 sind nicht verbunden'],
                'answer': 1, 'explain': 'Die Pervasive Route zwischen den BD-Subnetzen existiert im VRF. Der Traffic-Test zeigt das Routing grün '
                                        'und endet an der Policy (Implicit Deny).'},
               {'id': 'q2', 'q': 'Was stimmt für eine EPG?',
                'options': ['Eine EPG ist dasselbe wie ein VLAN', 'Dasselbe VLAN kann an verschiedenen Ports zu verschiedenen EPGs gehören',
                            'Eine Bridge Domain kann immer nur eine EPG haben', 'Jeder Tenant hat genau ein VRF'],
                'answer': 1, 'explain': 'Die Zuordnung VLAN → EPG gilt pro Port (bzw. pro Leaf). Eine BD kann viele EPGs enthalten, ein Tenant viele VRFs.'}],
    solution='Tenant-JSON:\n\n`' + json.dumps(shop_tenant()) + '`\n\nOhne Contract greift im VRF der Implicit Deny '
             '(Zoning-Rule `any_any_any(21)` mit `deny,log`).')

# ----------------------------------------------------------------------------
# Lab 04 - Contracts
# ----------------------------------------------------------------------------
vzany_solution = [filt('ssh', {'name': 'ssh', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '22', 'dToPort': '22'}),
                  contract('mgmt-ssh', ['ssh'])]
lab(id='04-contracts', title='04 Contracts, Filter und vzAny', topic='Policy / Contracts', level='Mittel',
    duration='35 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 03', 'Lab 32 (Least Privilege) ist eine gute Vorübung'],
    tools=['Tenant Shop > Contracts', 'VRF > EPG Collection for VRF', 'Traffic-Test', 'CLI: show zoning-rule'],
    goals=['Filter, Contracts und Subjects passend zu mehreren Anforderungen bauen', 'Die Verbindungsrichtung in Rollen übersetzen',
           'Eine Freigabe für alle EPGs eines VRF mit einer einzigen Beziehung bauen'],
    intro='Der Tenant **Shop** aus Lab 03 steht. Zusätzlich gibt es die EPG **Mgmt** mit dem Jump-Host **jump1** (10.10.40.11). '
          'Jetzt kommt die Policy.',
    requirements=['web1 erreicht app1 auf **TCP 8080** und per **Ping**.',
                  'app1 baut von sich aus keine Verbindung zu web1 auf.',
                  'jump1 erreicht **jede** EPG im VRF Prod per **SSH (TCP 22)** – auch EPGs, die später dazukommen, ohne dass man sie '
                  'einzeln anfassen muss.',
                  'Sonst bleibt alles zu: Web nicht per SSH zu App, die EPGs nicht zu jump1.'],
    limits=['ICMP wird nicht nach Type unterschieden: Ein ICMP-Filter in beide Richtungen erlaubt auch Pings in der Gegenrichtung.',
            'Contract-Prioritäten folgen dem Contract Guide (EPG-to-EPG vor vzAny, Deny vor Permit nur bei gleicher Priorität); '
            'priorityOverride wirkt nicht.',
            'Ob die SSH-Freigabe auch für künftige EPGs gilt, kann die Bewertung nicht prüfen. Eine Lösung mit Provider-Beziehung an '
            'jeder einzelnen EPG wird ebenfalls als bestanden gewertet.'],
    hints=['**Konzept:** Freigaben sind gerichtet: Wer den Dienst anbietet und wer ihn nutzt, entscheidet über die Regeln. Für '
           '„alle EPGs eines VRF“ gibt es ein eigenes Objekt, das stellvertretend für alle EPGs steht.',
           '**Beteiligte Objekte:** Filter (tcp/8080, tcp/22; für Ping gibt es im Tenant common den Filter **icmp**), zwei Contracts '
           'mit Subject, die Rollen Consumer/Provider an den EPGs, und **vzAny** (*VRF > EPG Collection for VRF*).',
           '**Prüfschritt:** Traffic-Test web1 → app1 TCP 8080 und app1 → web1 TCP 8080. In `show zoning-rule` auf leaf101 die '
           'Richtungen *bi-dir* und *uni-dir-ignore* suchen. Für SSH: Wer baut die Verbindung auf – jump1 oder die anderen EPGs?',
           '**Lösung:** Filter tcp-8080 → Contract web-to-app mit den Filtern tcp-8080 und icmp → Web konsumiert, App stellt bereit. '
           'Filter ssh (tcp/22) → Contract mgmt-ssh → vzAny im VRF Prod **stellt bereit**, die EPG Mgmt **konsumiert**. Weil nur '
           'Mgmt konsumiert, kommt Web nicht per SSH zu App.'],
    cause='Im Ausgangszustand gibt es keinen Contract: alles zwischen den EPGs ist Implicit Deny.',
    config=[SERVER_ACCESS, shop_tenant(with_mgmt=True)], hosts=[WEB1, APP1, JUMP1], tasks=[],
    checks=[check('web1 → app1 TCP 8080 erlaubt', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('web1 → app1 Ping erlaubt', 'traffic', src='web1', dst='app1', proto='icmp', expect=True),
            check('jump1 → web1 SSH erlaubt', 'traffic', src='jump1', dst='web1', proto='tcp', port=22, expect=True),
            check('jump1 → app1 SSH erlaubt', 'traffic', src='jump1', dst='app1', proto='tcp', port=22, expect=True),
            check('web1 → app1 TCP 22 durch die Policy blockiert', 'traffic', src='web1', dst='app1', proto='tcp', port=22,
                  expect=False, reason='POLICY_', category='security'),
            check('app1 baut keine Verbindung zu web1 auf TCP 8080 auf', 'traffic', src='app1', dst='web1', proto='tcp', port=8080,
                  expect=False, reason='POLICY_', category='security'),
            check('Least Privilege Web → App: nur tcp/8080 und Ping', 'exposure', src='web1', dst='app1', allow=['tcp/8080', 'icmp'], category='security'),
            check('Least Privilege jump1 → Web: nur SSH', 'exposure', src='jump1', dst='web1', allow=['tcp/22'], category='security'),
            check('Web baut keine Verbindung zu jump1 auf', 'exposure', src='web1', dst='jump1', allow=[], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum darf web1 nach der Lösung nicht per SSH zu app1, obwohl vzAny den SSH-Contract bereitstellt?',
                'options': ['Weil vzAny nur für neue EPGs gilt', 'Weil nur die EPG Mgmt den Contract konsumiert – Web ist kein Consumer',
                            'Weil SSH grundsätzlich blockiert ist', 'Weil App eine andere BD hat'],
                'answer': 1, 'explain': 'Eine Regel entsteht nur zwischen Consumer und Provider. vzAny stellt für alle EPGs bereit, konsumiert '
                                        'aber nur Mgmt.'},
               {'id': 'q2', 'q': 'Was zeigt `show zoning-rule` für den Contract web-to-app mit Reverse Filter Ports?',
                'options': ['Eine Regel bi-dir (Consumer → Provider) und eine uni-dir-ignore (Antwort)', 'Nur eine Regel permit any',
                            'Zwei Regeln deny', 'Gar nichts, Contracts erscheinen dort nicht'],
                'answer': 0, 'explain': 'Die Gegenrichtung wird mit vertauschten Ports als eigene Regel programmiert.'}],
    solution='Contract web-to-app: `' + json.dumps(contract('web-to-app', ['tcp-8080', 'icmp'])) + '`\n\nvzAny: '
             '`POST /api/mo/uni/tn-Shop/ctx-Prod/any.json` mit `{"vzRsAnyToProv":{"attributes":{"tnVzBrCPName":"mgmt-ssh"}}}`, '
             'an der EPG Mgmt `fvRsCons` mit `tnVzBrCPName=mgmt-ssh`.')

# ----------------------------------------------------------------------------
# Lab 05 - vPC
# ----------------------------------------------------------------------------
lab(id='05-vpc-lacp', title='05 vPC mit LACP für einen Datenbankserver', topic='Access Policies / vPC', level='Mittel',
    duration='35 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 02 und 03'], tools=['Fabric > Access Policies', 'Tenant Shop', 'Traffic Inspector',
                                            'CLI: show vpc brief, show port-channel summary, show endpoint'],
    goals=['Einen Server mit LACP redundant über zwei Leafs anbinden', 'Die Access-Kette für ein Bundle über zwei Switches bauen',
           'Erkennen, warum ein LACP-Server ohne passendes Gegenstück verschwindet'],
    intro='Der Datenbankserver **db1** (10.10.30.11/24, Gateway 10.10.30.1, VLAN 130) hat zwei NICs im Bond mit **LACP active**: '
          'eine an **leaf103 eth1/10**, eine an **leaf104 eth1/10**. Der Server ist fertig konfiguriert und wird nicht verändert.\n\n'
          'Der Tenant Shop mit Web, App und Contract web-to-app läuft. Für leaf103 und leaf104 gibt es noch keine Access Policies.',
    requirements=['db1 wird in einer neuen EPG **DB** (Tenant Shop, AP Webshop) gelernt, mit eigenem Subnetz 10.10.30.0/24 in der VRF Prod.',
                  'Beide Links von db1 sind aktiv und bilden **ein** Bundle über leaf103 und leaf104 – fällt ein Leaf aus, bleibt db1 erreichbar.',
                  'app1 erreicht db1 auf TCP 3306 (MySQL).',
                  'Sonst darf niemand zur Datenbank, auch nicht Web. Die Datenbank baut selbst keine Verbindungen auf.'],
    limits=['LACP wird vereinfacht: aktiv/passiv, Bundle ja/nein und suspendierte Links. Timer, System-Priority und Hashing fehlen.',
            'Ein Leaf-Ausfall wird hier nicht durchgespielt; bewertet wird, dass der Server über ein vPC-Bundle gelernt ist.'],
    hints=['**Konzept:** Ein Bond über zwei Switches braucht auf der ACI-Seite einen vPC: Die zwei Leafs werden ein vPC-Paar, und die '
           'Ports beider Leafs hängen an derselben Policy Group vom Typ vPC. Sendet der Server LACP, muss auch die ACI LACP sprechen.',
           '**Objekte:** Switch Policies (vPC-Paar 103/104), Interface Policies (LACP), eine PC/VPC Interface Policy Group mit dem AAEP, '
           'Interface- und Switch-Profil für 103/104. Im Tenant: BD, EPG DB mit Domain und Static Port auf den vPC-Pfad, Contract.',
           '**Prüfschritte:** Auf leaf103 `show vpc brief` und `show port-channel summary`. Ist db1 nicht gelernt, nennt der Traffic '
           'Inspector den Grund (z. B. „LACP: ACI erwartet …“ oder „Links nicht im selben vPC-Pfad“).',
           '**Lösung:** Explicit vPC Protection Group 103/104 (z. B. ID 34), Port Channel Policy mit Mode LACP Active, vPC Policy Group '
           'mit AAEP-Server und dieser Policy, Selector für Port 1/10 auf 103/104. Im Tenant BD-DB 10.10.30.1/24, EPG DB mit '
           'PhysDom-Server und Static Port `protpaths-103-104/pathep-[<Policy Group>]` vlan-130. Contract für tcp/3306: DB stellt bereit, App konsumiert.'],
    cause='Für leaf103/104 fehlt die ganze Access-Kette, das vPC-Paar und die EPG DB; ohne LACP auf der ACI-Seite bleibt der Bond suspendiert.',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True)],
    hosts=[WEB1, APP1, host('db1', '00:50:56:10:30:11', '10.10.30.11/24', '10.10.30.1', 130,
                            [[L103, 'eth1/10'], [L104, 'eth1/10']], 'lacp-active', 'Datenbank mit LACP-Bond')],
    tasks=[],
    checks=[check('db1 gelernt in EPG DB', 'endpoint', host='db1', epg='uni/tn-Shop/ap-Webshop/epg-DB'),
            check('db1 hängt als ein Bundle an leaf103 und leaf104', 'endpoint', host='db1', pathType='vpc'),
            check('app1 → db1 TCP 3306', 'traffic', src='app1', dst='db1', proto='tcp', port=3306, expect=True),
            check('web1 → db1 TCP 3306 blockiert', 'traffic', src='web1', dst='db1', proto='tcp', port=3306, expect=False,
                  reason='POLICY_', category='security'),
            check('Least Privilege App → DB: nur TCP 3306', 'exposure', src='app1', dst='db1', allow=['tcp/3306'], category='security'),
            check('Die Datenbank baut keine Verbindungen zu App auf', 'exposure', src='db1', dst='app1', allow=[], category='security')],
    questions=[{'id': 'q1', 'q': 'Die Port Channel Policy steht auf „Static Channel - Mode On“, der Server sendet LACP. Was passiert?',
                'options': ['Der Server bekommt keine LACP-Antwort, suspendiert seine Links und db1 wird nicht gelernt',
                            'Es funktioniert genauso', 'Nur ein Link wird genutzt', 'Der APIC meldet einen Fault an der EPG'],
                'answer': 0, 'explain': 'Mode On sendet keine LACP-PDUs. Ein LACP-Server nimmt die Links dann nicht ins Bundle.'},
               {'id': 'q2', 'q': 'Warum reicht je ein Static Port auf leaf103 eth1/10 und leaf104 eth1/10 nicht?',
                'options': ['Zwei Einzelports sind zwei Pfade – der Bond des Servers braucht einen gemeinsamen vPC-Pfad',
                            'Weil Static Ports nur auf einem Leaf gehen', 'Das reicht', 'Weil VLAN 130 fehlt'],
                'answer': 0, 'explain': 'Der Server sieht zwei Links zu „einem“ Partner. Das bildet in der ACI erst der vPC ab.'}],
    solution='Access-Teil: `' + json.dumps(access('VLAN-Pool-Server', 100, 199, 'PhysDom-Server', 'AAEP-Server', 'IPG-vPC-db1',
                                                 'IntProf-Leaf103-104', 'db1', 10, 10, 'SwProf-Leaf103-104', 103, 104,
                                                 pg_cls='infraAccBndlGrp',
                                                 pg_extra=[mo('infraRsLacpPol', {'tnLacpLagPolName': 'LACP-Active'})],
                                                 extra_infra=[mo('lacpLagPol', {'name': 'LACP-Active', 'mode': 'active'})])) +
             '`\n\nvPC-Paar: `fabricExplicitGEp` vpc-103-104, ID 34, Nodes 103 und 104 unter `uni/fabric/protpol`.\n\n'
             'Static Port der EPG DB: `topology/pod-1/protpaths-103-104/pathep-[IPG-vPC-db1]`, vlan-130. Filter mysql (tcp/3306), '
             'Contract app-to-db: DB stellt bereit, App konsumiert.')

# ----------------------------------------------------------------------------
# Lab 06 - L3Out OSPF
# ----------------------------------------------------------------------------
wan_router = router('wan1', L103, 'eth1/48', '172.16.0.2/30', 'ospf')
lab(id='06-l3out-ospf', title='06 L3Out mit OSPF ins WAN', topic='External Routing', level='Fortgeschritten',
    duration='45 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 02 und 32'], tools=['Tenant > Networking > L3Outs', 'Simulation > Externe Router', 'Traffic Inspector',
                                            'CLI: show ip ospf neighbors vrf, show ip route vrf'],
    goals=['Ein L3Out mit OSPF und Routed Interface bauen', 'Eine hängende OSPF-Nachbarschaft diagnostizieren',
           'External EPG, Contract und Routenankündigung zusammenbringen', 'Verstehen, wie externe Routen zu den anderen Leafs kommen'],
    intro='Der WAN-Router **wan1** hängt an **leaf103 eth1/48**: Routed Interface 172.16.0.2/30, OSPF Area **0.0.0.1** (regular), '
          'Interface-MTU **1500**. Er kennt das Internet (8.8.8.0/24, 1.1.1.0/24) und kündigt eine Default Route an. wan1 gehört dem '
          'Provider und wird nicht verändert. Die ACI-Seite des Transfernetzes ist 172.16.0.1/30.\n\n'
          'Der Tenant Shop mit Web, App und Contract web-to-app läuft. Für leaf103 gibt es noch keine Access Policies. '
          'web1 hängt an leaf101, app1 an leaf102.',
    requirements=['Die OSPF-Nachbarschaft zu wan1 kommt stabil hoch.',
                  'web1 erreicht das Internet per Ping und HTTPS.',
                  'Von Web nach außen ist nichts anderes erlaubt.',
                  'app1 bleibt ohne Internetzugang, und das App-Netz 10.10.20.0/24 wird nach außen nicht angekündigt.'],
    limits=['OSPF ist vereinfacht: Nachbarschaftszustände, MTU-Abgleich, Area-Typ und Timer. LSA-Typen und SPF werden nicht modelliert.',
            'Die Router ID 1.1.1.103 ist ein Vorschlag; jede eindeutige ID funktioniert.'],
    hints=['**Konzept:** Ein L3Out hat drei Teile: das Routing zum Nachbarn (Node, Interface, Protokoll), die Klassifizierung '
           'externer Netze (External EPG) und die Policy (Contract). Damit andere Leafs die externen Routen kennen, verteilt die Fabric '
           'sie intern per MP-BGP – dafür braucht es Route Reflectors auf den Spines.',
           '**Objekte:** L3 Domain mit VLAN Pool, AAEP, Policy Group und Profile für leaf103 eth1/48. L3Out mit VRF, Domain, OSPF-Area, '
           'Node Profile, Interface Profile (Routed Interface), External EPG und Contract. Am BD-Web: Scope und L3Out-Verknüpfung. '
           '*System > System Settings > BGP Route Reflector*.',
           '**Prüfschritte:** `show ip ospf neighbors vrf Shop:Prod` auf leaf103: Bleibt es bei EXSTART, die MTU beider Seiten vergleichen. '
           'Traffic Inspector web1 → 8.8.8.8: Scheitert „Routing“ auf leaf101, fehlt die Route dort – `show ip route vrf Shop:Prod` auf '
           'leaf101 und leaf103 vergleichen. Kennt wan1 10.10.10.0/24 (*Simulation > Externe Router*)?',
           '**Lösung:** Access-Kette mit L3Dom-WAN (VLAN 300–399), L3Out WAN (VRF Prod, OSPF Area 0.0.0.1), Node 103 mit Router ID, '
           'Routed Interface eth1/48 172.16.0.1/30 mit **MTU 1500** (oder OSPF Interface Policy mit MTU ignore), External EPG 0.0.0.0/0, '
           'Contract nur mit icmp und tcp/443 (Internet stellt bereit, Web konsumiert), BD-Web Subnetz Advertised Externally und mit '
           'dem L3Out verknüpft, BGP Route Reflector (AS 65001, spine201/202). BD-App bleibt privat.'],
    cause='Es gibt weder Access Policies noch L3Out für leaf103. Die ACI nutzt MTU 9000, wan1 1500 (OSPF hängt in EXSTART). '
          'Ohne BGP Route Reflector kennen leaf101/102 die externen Routen nicht.',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True)], hosts=[WEB1, APP1], routers=[wan_router], tasks=[],
    checks=[check('OSPF-Nachbarschaft zu wan1 ist FULL', 'router', name='wan1', adj='FULL'),
            check('web1 → 8.8.8.8 Ping', 'traffic', src='web1', dst='8.8.8.8', proto='icmp', expect=True),
            check('web1 → 1.1.1.1 HTTPS', 'traffic', src='web1', dst='1.1.1.1', proto='tcp', port=443, expect=True),
            check('wan1 kennt 10.10.10.0/24', 'learned', router='wan1', prefix='10.10.10.0/24', expect=True),
            check('web1 → 8.8.8.8 SSH blockiert', 'traffic', src='web1', dst='8.8.8.8', proto='tcp', port=22, expect=False,
                  reason='POLICY_', category='security'),
            check('Least Privilege Web → Internet: nur Ping und HTTPS', 'exposure', src='web1', dst='8.8.8.8',
                  allow=['icmp', 'tcp/443'], category='security'),
            check('app1 → 8.8.8.8 blockiert', 'traffic', src='app1', dst='8.8.8.8', proto='icmp', expect=False, category='security'),
            check('10.10.20.0/24 wird nicht angekündigt', 'learned', router='wan1', prefix='10.10.20.0/24', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Die Nachbarschaft bleibt in EXSTART. Was ist die wahrscheinlichste Ursache?',
                'options': ['Unterschiedliche Interface-MTU (ACI 9000, Router 1500)', 'Falsche Area', 'Kein Contract', 'Falsches VLAN'],
                'answer': 0, 'explain': 'Beim Austausch der Database Descriptions passen die MTUs nicht; Area- oder Timer-Fehler '
                                        'verhindern schon den Zustand 2-WAY.'},
               {'id': 'q2', 'q': 'leaf103 kennt 8.8.8.0/24, leaf101 nicht. Was fehlt?',
                'options': ['MP-BGP in der Fabric (BGP Route Reflector Policy)', 'Ein zweites L3Out auf leaf101', 'Ein Contract',
                            'OSPF auf leaf101'],
                'answer': 0, 'explain': 'Der Border Leaf verteilt externe Routen per MP-BGP über die Spines (Route Reflectors) an die anderen Leafs.'}],
    solution='Wichtige Objekte: `l3extOut WAN` mit `l3extRsEctx(Prod)`, `l3extRsL3DomAtt(uni/l3dom-L3Dom-WAN)`, '
             '`ospfExtP areaId=0.0.0.1`; `l3extRsNodeL3OutAtt tDn=topology/pod-1/node-103 rtrId=1.1.1.103`; '
             '`l3extRsPathL3OutAtt tDn=topology/pod-1/paths-103/pathep-[eth1/48] ifInstT=l3-port addr=172.16.0.1/30 '
             'mtu=1500` plus `ospfIfP`; `l3extInstP Internet` mit `l3extSubnet 0.0.0.0/0` und `fvRsProv web-to-internet`; '
             'BD-Web: `fvSubnet scope=public` und `fvRsBDToOut WAN`. Dazu die BGP Route Reflector Policy (AS 65001, RR 201/202).')

# ----------------------------------------------------------------------------
# Lab 07 - Troubleshooting
# ----------------------------------------------------------------------------
ops_access = access('VLAN-Pool-Ops', 100, 149, 'PhysDom-Ops', 'AAEP-Ops', 'IPG-Ops', 'IntProf-Ops', 'Ops-Ports', 1, 10,
                    'SwProf-Ops', 101, 102)
OD = 'uni/phys-PhysDom-Ops'
ops_tenant = mo('fvTenant', {'name': 'Ops'},
                mo('fvCtx', {'name': 'Ops'}),
                bd('BD-Web', 'Ops', '10.20.10.1/24'),
                bd('BD-App', 'Ops', '10.20.20.1/24', unicastRoute='no'),
                bd('BD-Backup', 'Ops', '10.20.30.1/24'),
                filt('http', {'name': 'http', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '8080', 'dToPort': '8080'}),
                contract('web-to-app', ['http', 'icmp'], rev='no'),
                mo('fvAp', {'name': 'Ops'},
                   epg('Web', 'BD-Web', OD, [(path(101, 'eth1/1'), 110)], cons=['web-to-app']),
                   epg('App', 'BD-App', OD, [(path(102, 'eth1/1'), 120)], prov=['web-to-app']),
                   epg('Clients', 'BD-Web', OD, [(path(101, 'eth1/2'), 150)]),
                   epg('Files', 'BD-Backup', OD, [(path(102, 'eth1/12'), 130)]),
                   epg('Backup', 'BD-Bakup', OD, [(path(101, 'eth1/3'), 140)])))
lab(id='07-troubleshooting', title='07 Troubleshooting: sechs Tickets', topic='Troubleshooting', level='Fortgeschritten',
    duration='45 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Labs 02 bis 04'],
    tools=['Tab Faults der EPGs', 'Traffic Inspector (Anfrage und Antwort getrennt)', 'EP Tracker',
           'CLI: show endpoint, show vlan extended, show zoning-rule, show ip route vrf <Tenant:VRF>, moquery'],
    goals=['Faults gezielt lesen (F0467, unaufgelöste Relationen)', 'Mit Traffic-Test, CLI und EP Tracker eingrenzen',
           'Mehrere unabhängige Fehler schrittweise beheben, ohne neue Lücken zu öffnen'],
    intro='Im Tenant **Ops** laufen sechs Tickets auf. Die Hosts sind richtig konfiguriert – der Fehler liegt immer in der ACI.\n\n'
          '- web1: leaf101 eth1/1, VLAN 110, 10.20.10.11\n- app1: leaf102 eth1/1, VLAN 120, 10.20.20.11\n'
          '- pc1: leaf101 eth1/2, VLAN 150, 10.20.10.50\n- files1: leaf102 eth1/12, VLAN 130, 10.20.30.20\n'
          '- backup1: leaf101 eth1/3, VLAN 140, 10.20.30.11',
    requirements=['Ticket 1: „Mein PC (pc1) bekommt keine Verbindung.“',
                  'Ticket 2: „Der Fileserver files1 an leaf102 Port 12 ist nicht erreichbar.“',
                  'Ticket 3: „web1 erreicht app1 nicht auf TCP 80.“ (Die Anwendung läuft auf Port 80.)',
                  'Ticket 4: „app1 kann nicht einmal sein Gateway 10.20.20.1 pingen.“',
                  'Ticket 5: „backup1 wird in der Fabric nicht gelernt.“',
                  'Ticket 6: „Seit dem Fix für Ticket 3 kommt die Anfrage an, aber keine Antwort zurück.“',
                  'Nebenbedingung: Die Freigabe Web → App bleibt auf TCP 80 und Ping beschränkt.'],
    limits=['Faults erscheinen sofort (kein Soaking), sie verschwinden sofort nach der Behebung.'],
    hints=['**Konzept:** Arbeite Schicht für Schicht: Wird der Endpoint gelernt (Access, Encap, BD)? Gibt es Gateway und Route? '
           'Erlaubt die Policy Anfrage *und* Antwort? Der Traffic Inspector zeigt die erste Stelle, an der es scheitert.',
           '**Wo suchen:** Tickets 1, 2, 5 → Fault an der EPG (F0467 bzw. unaufgelöste Relation) und `show endpoint`. '
           'Ticket 4 → Bridge Domain und `show ip route vrf Ops:Ops`. Tickets 3 und 6 → Traffic Inspector web1 → app1 TCP 80, '
           'Abschnitt *Angewandte Policy*.',
           '**Prüfschritte:** Ticket 1: Welches VLAN nennt der F0467, welche VLANs enthält der Pool? Ticket 2: Deckt der Port '
           'Selector Port 12 ab? Ticket 3: Welchen Ziel-Port hat der Filter? Ticket 4: Ist Routing in BD-App eingeschaltet? '
           'Ticket 5: Auf welche BD zeigt die EPG Backup – gibt es die? Ticket 6: Passt die Antwort (Quell-Port 80) auf eine Regel?',
           '**Lösung:** 1. Encap Block im VLAN-Pool-Ops bis vlan-199 erweitern. 2. Port Block 12 im Selector Ops-Ports ergänzen. '
           '3. Filter http auf Ziel-Port 80. 4. Unicast Routing in BD-App einschalten. 5. EPG Backup auf BD-Backup zeigen lassen '
           '(Tippfehler BD-Bakup). 6. Reverse Filter Ports am Subject einschalten.'],
    cause='Sechs unabhängige Fehler: VLAN außerhalb des Pools, fehlender Port im Selector, falscher Filter-Port, Unicast Routing aus, '
          'EPG zeigt auf nicht vorhandene BD, Subject ohne Reverse Filter Ports.',
    config=[ops_access, ops_tenant],
    hosts=[host('web1', '00:50:56:20:10:11', '10.20.10.11/24', '10.20.10.1', 110, [[L101, 'eth1/1']]),
           host('app1', '00:50:56:20:20:11', '10.20.20.11/24', '10.20.20.1', 120, [[L102, 'eth1/1']]),
           host('pc1', '00:50:56:20:10:50', '10.20.10.50/24', '10.20.10.1', 150, [[L101, 'eth1/2']]),
           host('files1', '00:50:56:20:30:20', '10.20.30.20/24', '10.20.30.1', 130, [[L102, 'eth1/12']]),
           host('backup1', '00:50:56:20:30:11', '10.20.30.11/24', '10.20.30.1', 140, [[L101, 'eth1/3']])],
    tasks=[],
    checks=[check('Ticket 1: pc1 gelernt', 'endpoint', host='pc1', epg='uni/tn-Ops/ap-Ops/epg-Clients'),
            check('Ticket 2: files1 gelernt', 'endpoint', host='files1', epg='uni/tn-Ops/ap-Ops/epg-Files'),
            check('Ticket 4: app1 pingt sein Gateway', 'traffic', src='app1', dst='10.20.20.1', expect=True),
            check('Ticket 5: backup1 gelernt', 'endpoint', host='backup1', epg='uni/tn-Ops/ap-Ops/epg-Backup'),
            check('Ticket 3+6: web1 → app1 TCP 80', 'traffic', src='web1', dst='app1', proto='tcp', port=80, expect=True),
            check('Keine F0467-Faults mehr im Tenant Ops', 'nofaults', under='uni/tn-Ops', code='F0467'),
            check('Least Privilege Web → App: nur TCP 80 und Ping', 'exposure', src='web1', dst='app1', allow=['tcp/80', 'icmp'], category='security'),
            check('app1 baut keine Verbindung zu web1 auf TCP 80 auf', 'traffic', src='app1', dst='web1', proto='tcp', port=80,
                  expect=False, reason='POLICY_', category='security')],
    questions=[{'id': 'q1', 'q': 'Ticket 6: Warum kam die Anfrage an, die Antwort aber nicht?',
                'options': ['app1 war nicht gelernt', 'Ohne Reverse Filter Ports passt die Antwort mit Quell-Port 80 auf keine Regel',
                            'Die Route zurück fehlte', 'Der Filter erlaubte nur UDP'],
                'answer': 1, 'explain': 'Contracts sind zustandslos. Die Gegenrichtung braucht die vertauschten Ports.'},
               {'id': 'q2', 'q': 'Woran erkennst du im Traffic Inspector, dass Ticket 4 kein Policy-Problem ist?',
                'options': ['Der Test endet beim Gateway-Schritt, bevor eine Policy geprüft wird', 'Am Verdict ALLOW',
                            'Am Fault F0467', 'Gar nicht'],
                'answer': 0, 'explain': 'Die Reihenfolge zeigt die erste fehlerhafte Ebene: GATEWAY_INVALID, die Policy-Tabelle bleibt leer.'}],
    solution='1. VLAN Pool VLAN-Pool-Ops reicht nur bis 149, pc1 nutzt 150 → Encap Block erweitern (z. B. bis 199).\n'
             '2. Interface Selector Ops-Ports deckt nur 1/1-10 ab → Port 12 ergänzen (Port Block 12-12).\n'
             '3. Filter http hat Destination Port 8080 → auf 80 (http) ändern.\n'
             '4. BD-App hat Unicast Routing aus → einschalten.\n'
             '5. EPG Backup zeigt auf BD **BD-Bakup** (Tippfehler) → BD-Backup wählen.\n'
             '6. Subject im Contract web-to-app hat Reverse Filter Ports aus → einschalten, sonst passt die Antwort '
             '(Quellport 80) nicht auf den Filter.')

# ----------------------------------------------------------------------------
# Lab 08 - Automation
# ----------------------------------------------------------------------------
lab(id='08-rest-api', title='08 Automatisierung über die REST-API', topic='Automation', level='Mittel',
    duration='30 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 03'], tools=['REST-API (curl, Python, Ansible, Terraform)', 'API Inspector', 'beispiele/'],
   
    goals=['Mit aaaLogin ein Token holen', 'Objekte per POST anlegen und per GET mit Filtern abfragen',
           'Ansible (cisco.aci), Python oder Terraform gegen den Simulator laufen lassen'],
    intro='Der Simulator spricht die APIC-REST-API. Beispiele liegen im Ordner `beispiele/` (curl, Python, Ansible, '
          'Terraform). Schalte vorher den **API Inspector** (oben rechts) ein: Jede Aktion in der GUI zeigt dort den '
          'REST-Aufruf, den du nachbauen kannst.',
    requirements=['Baue im Dialogdurchlauf den Tenant mit den Assistenten auf und beobachte die Aufrufe im API Inspector. Im Automatisierungsdurchlauf erstellst du denselben Zustand mit einem REST-Client. Ziel ist der Tenant **Automation** mit VRF **v1**, BD **bd1** (192.168.1.1/24, in v1), AP **app** und EPG **epg1** (BD bd1).', 'Die Automatisierung bekommt einen eigenen lokalen Benutzer **ansible** (Passwort Ansible#2026), der den Tenant Automation ändern darf – und sonst nichts.'],
    limits=['Die REST-API ist ein Teilumfang der APIC-API (Klassen- und MO-Abfragen, Filter, rsp-subtree, POST mit children, Fehlercodes). WebSockets und Subscriptions fehlen.'],
    hints=['**Konzept:** Ein einziger POST kann einen ganzen Objektbaum anlegen (children). Für Skripte gilt Least Privilege wie für Menschen: ein eigener Benutzer, beschränkt auf den Tenant, den er pflegt.', '**Werkzeuge:** `aaaLogin` für das Token, `POST /api/mo/uni.json`, `GET /api/class/<Klasse>.json` mit `query-target-filter`, API Inspector als Vorlage. Für den Benutzer: Security Domain, Zuordnung zum Tenant, lokaler Benutzer mit Rolle.', '**Prüfschritte:** `GET /api/mo/uni/tn-Automation.json?rsp-subtree=full`. Als ansible anmelden und versuchen, etwas außerhalb zu ändern.', '**Lösung:** Ein POST mit fvTenant Automation und children (fvCtx, fvBD mit fvRsCtx und fvSubnet, fvAp mit fvAEPg und fvRsBd). Security Domain Auto-Dom, am Tenant aaaDomainRef, Benutzer ansible mit Domain Auto-Dom und Rolle tenant-admin (Write).'],
    cause='Es gibt den Tenant Automation und den Benutzer ansible noch nicht.',
    tasks=[],
    checks=[check('Tenant Automation mit VRF v1', 'exists', dn='uni/tn-Automation/ctx-v1'),
            check('BD bd1 mit 192.168.1.1/24', 'exists', dn='uni/tn-Automation/BD-bd1/subnet-[192.168.1.1/24]'),
            check('bd1 im VRF v1', 'exists', dn='uni/tn-Automation/BD-bd1/rsctx', attrs={'tnFvCtxName': 'v1'}),
            check('EPG epg1 mit BD bd1', 'exists', dn='uni/tn-Automation/ap-app/epg-epg1/rsbd', attrs={'tnFvBDName': 'bd1'}),
            check('ansible darf den Tenant Automation ändern', 'rbac', user='ansible', pwd='Ansible#2026', dn='uni/tn-Automation/BD-bd1'),
            check('ansible darf keine Access Policies ändern', 'rbac', user='ansible', pwd='Ansible#2026', dn='uni/infra/attentp-AAEP-Server', expect=False, category='security'),
            check('ansible darf andere Tenants nicht ändern', 'rbac', user='ansible', pwd='Ansible#2026', dn='uni/tn-common/BD-default', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Ein BD mit "arpFlood":"vielleicht" – welchen Fehlercode liefert die API?', 'options': ['801 (property failed validation)', '400 ohne Code', '122', '200'], 'answer': 0, 'explain': 'Die API prüft Enums; nichts vom POST wird übernommen (atomar).'}, {'id': 'q2', 'q': 'Warum nicht einfach mit admin automatisieren?', 'options': ['Ein gestohlenes oder fehlerhaftes Skript könnte dann die ganze Fabric ändern', 'admin darf keine REST-Aufrufe', 'Wegen der Lizenz', 'Das ist üblich und unbedenklich'], 'answer': 0, 'explain': 'Least Privilege: Das Skript darf nur, was es braucht.'}],
    solution='`' + json.dumps(mo('fvTenant', {'name': 'Automation'}, mo('fvCtx', {'name': 'v1'}),
                                 bd('bd1', 'v1', '192.168.1.1/24'), mo('fvAp', {'name': 'app'}, epg('epg1', 'bd1', dom=None)))) +
             '`\n\nDer Fehler bei arpFlood ist Code **801** (property failed validation).')

# ----------------------------------------------------------------------------
# Lab 09 - L3Out eBGP Sub-Interface
# ----------------------------------------------------------------------------
lab(id='09-l3out-bgp', title='09 L3Out mit eBGP über Sub-Interface', topic='External Routing', level='Fortgeschritten',
    duration='45 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 06'], tools=['Tenant > Networking > L3Outs', 'Simulation > Externe Router', 'Traffic Inspector',
                                    'CLI: show bgp ipv4 unicast summary vrf, show ip route vrf'],
    goals=['Einen eBGP-L3Out über ein 802.1Q-Sub-Interface bauen', 'Fabric-AS, Remote-AS und Peer-Adresse richtig zuordnen',
           'Nur das ankündigen und erlauben, was der Provider braucht'],
    intro='Der Provider-Router **isp1** hängt an **leaf104 eth1/47**. Er spricht **eBGP** über ein 802.1Q-Sub-Interface **VLAN 301**, '
          'Adresse 172.16.1.2/30, AS **65100**, und erwartet die ACI als AS **65001** mit der Adresse 172.16.1.1/30. Er kündigt eine '
          'Default Route an. isp1 gehört dem Provider und wird nicht verändert.\n\n'
          'Der Tenant Shop mit Web, App und web-to-app läuft. Für leaf104 gibt es noch keine Access Policies. web1 hängt an leaf101.',
    requirements=['Die BGP-Session zu isp1 ist aufgebaut.',
                  'web1 erreicht das Internet per Ping, sonst nichts.',
                  'Der Provider darf web1 zur Überwachung anpingen, sonst nichts.',
                  'app1 bleibt ohne Internet; das App-Netz 10.10.20.0/24 wird dem Provider nicht angekündigt.'],
    limits=['BGP ist vereinfacht: Session-Zustand, AS-Prüfung, Peer-Adresse, Timer und Passwort. Attribute wie Local Preference, '
            'MED und Communities werden nicht ausgewertet.',
            'Class-ID 1 für das L3Out-Interface-Subnetz ist nach dem Contract Guide modelliert, aber nur für die Adressen der '
            'simulierten Router und ohne Abhängigkeit von Endpoint-Lernzuständen.'],
    hints=['**Konzept:** Bei eBGP muss beides stimmen: die Layer-3-Verbindung (Sub-Interface mit VLAN, Adresse) und die BGP-Parameter '
           '(eigene AS, Peer-Adresse, Remote AS). Die eigene AS der ACI ist die Fabric-AS.',
           '**Objekte:** L3 Domain mit einem VLAN Pool, der VLAN 301 enthält; AAEP, Policy Group, Profile für leaf104 eth1/47. L3Out mit '
           'BGP, Node Profile, Interface Profile mit Routed Sub-Interface und BGP Peer. *System > System Settings > BGP Route Reflector* '
           'für die Fabric-AS.',
           '**Prüfschritte:** `show bgp ipv4 unicast summary vrf Shop:Prod` auf leaf104: Idle/Active statt Established? Remote AS, '
           'Peer-Adresse und VLAN vergleichen. Danach Traffic Inspector web1 → 1.1.1.1 und *Simulation > Externe Router*: Was kennt isp1?',
           '**Lösung:** Fabric-AS 65001 mit spine201/202 als Route Reflector. L3Dom-ISP mit VLAN-Pool 300–310, Access-Kette für 104/eth1/47. '
           'L3Out ISP (VRF Prod, BGP), Node 104 mit Router ID, Sub-Interface eth1/47 vlan-301 172.16.1.1/30, BGP Peer 172.16.1.2 Remote AS 65100. '
           'External EPG 0.0.0.0/0 **plus das Transfernetz 172.16.1.0/30** (sonst gilt die Interface-Adresse von isp1 als Class-ID 1 '
           'und darf ohne Contract zu web1), Contract nur icmp (Internet stellt bereit, Web konsumiert), BD-Web Advertised Externally '
           'und mit ISP verknüpft. BD-App bleibt privat.'],
    cause='Es gibt weder Fabric-AS noch Access Policies noch L3Out für leaf104.',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True)], hosts=[WEB1, APP1],
    routers=[router('isp1', L104, 'eth1/47', '172.16.1.2/30', 'bgp', vlan=301, rid='100.64.0.1')], tasks=[],
    checks=[check('BGP zu isp1 Established', 'router', name='isp1', adj='Established'),
            check('web1 → 1.1.1.1 Ping', 'traffic', src='web1', dst='1.1.1.1', proto='icmp', expect=True),
            check('isp1 → web1 Ping', 'traffic', src='isp1', dst='web1', proto='icmp', expect=True),
            check('Least Privilege Web → Internet: nur Ping', 'exposure', src='web1', dst='1.1.1.1', allow=['icmp'], category='security'),
            check('Least Privilege Provider → Web: nur Ping', 'exposure', src='isp1', dst='web1', allow=['icmp'], category='security'),
            check('app1 → 1.1.1.1 blockiert', 'traffic', src='app1', dst='1.1.1.1', expect=False, category='security'),
            check('10.10.20.0/24 wird nicht angekündigt', 'learned', router='isp1', prefix='10.10.20.0/24', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Die Session bleibt in „Active“. Der Router meldet „bad remote AS 65000“. Was ist falsch?',
                'options': ['Die Fabric-AS (eigene AS der ACI) passt nicht zu dem, was der Provider erwartet', 'Das VLAN', 'Der Contract',
                            'Die Router ID'],
                'answer': 0, 'explain': 'Der Provider prüft die AS, die die ACI im OPEN meldet – das ist die Fabric-AS.'},
               {'id': 'q2', 'q': 'Warum braucht das Sub-Interface ein VLAN aus dem Pool der L3 Domain?',
                'options': ['Das Encap des Sub-Interfaces wird wie jedes Encap gegen die Domain des L3Outs geprüft', 'Braucht es nicht',
                            'Weil BGP VLANs zählt', 'Wegen des Contracts'],
                'answer': 0, 'explain': 'Fehlt VLAN 301 im Pool, gibt es einen Fault am L3Out und das Interface kommt nicht hoch.'},
               {'id': 'q3', 'q': 'Das External EPG Internet hat das Subnetz 0.0.0.0/0. Welche Class-ID steht in show zoning-rule, '
                                 'wenn Web das Internet erreicht (Web -> Internet)?',
                'options': ['15 als Ziel; in der Gegenrichtung ist die Quelle die Class-ID des VRF', 'Der pcTag des External EPG in beide Richtungen',
                            '0 (vzAny)', '1 (Pervasive Route)'],
                'answer': 0, 'explain': 'Ein External EPG mit 0.0.0.0/0 nutzt Sonder-Class-IDs: als Ziel 15, als Quelle die VRF-Class-ID. '
                                        'Beide Regeln sind uni-dir.'}],
    solution='Interface: `l3extRsPathL3OutAtt tDn=topology/pod-1/paths-104/pathep-[eth1/47] ifInstT=sub-interface '
             'encap=vlan-301 addr=172.16.1.1/30`, darunter `bgpPeerP addr=172.16.1.2` mit `bgpAsP asn=65100`. Am L3Out '
             '`bgpExtP`. Ohne Fabric-AS (bgpAsP unter uni/fabric/bgpInstP-default) startet BGP nicht.')

# ----------------------------------------------------------------------------
# Lab 10 - OOB-Management und NTP
# ----------------------------------------------------------------------------
NODES_ALL = [(101, 'leaf101'), (102, 'leaf102'), (103, 'leaf103'), (104, 'leaf104'), (201, 'spine201'), (202, 'spine202')]
lab(id='10-mgmt-ntp', title='10 OOB-Management und NTP', topic='Fabric-Betrieb', level='Mittel', duration='30 min', fabric='discovered',
    kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 01'], tools=['Tenants > mgmt', 'Fabric > Fabric Policies', 'CLI: show ntp peer-status, show clock'],
    goals=['Static Node Management Addresses im Tenant mgmt vergeben', 'Verstehen, wie eine Fabric Policy über Policy Groups und '
           'Profile auf die Switches wirkt', 'Den Zustand per CLI prüfen'],
    intro='Die Fabric läuft, aber die Switches haben weder eine Management-Adresse noch eine synchrone Uhrzeit. Ohne NTP stimmen '
          'die Zeitstempel in Faults, Events und im Audit Log nicht – bei der Fehlersuche ein echtes Problem.\n\n'
          'Das OOB-Netz ist **192.168.10.0/24**, Gateway **192.168.10.1**. Der einzige freigegebene Zeitserver ist **192.168.10.250** '
          'im OOB-Netz.',
    requirements=['Jeder Switch (101–104, 201, 202) hat die OOB-Adresse 192.168.10.<Node-ID>/24 mit Gateway 192.168.10.1.',
                  'Alle Switches sind mit 192.168.10.250 synchron, erreicht über das OOB-Netz.',
                  'Es wird keine andere Zeitquelle eingetragen.'],
    limits=['NTP ist vereinfacht: synchron ja/nein mit Grund. Stratum, Authentifizierung und Drift werden nicht modelliert.'],
    hints=['**Konzept:** Fabric Policies wirken nicht von selbst. Eine Policy (z. B. für Datum und Uhrzeit) hängt an einer Policy Group, '
           'und die Policy Group muss über ein Profil den Switches zugeordnet sein.',
           '**Objekte:** *Tenants > mgmt > Node Management Addresses*. *Fabric > Fabric Policies > Policies > Pod > Date and Time*, '
           '*Pods > Policy Groups*, *Pods > Profiles*.',
           '**Prüfschritte:** `show ntp peer-status` auf einem Switch: Steht der Server mit `*` da? Wenn nicht, zeigt '
           '*Fabric > Inventory* bzw. die Bewertung den Grund (z. B. keine Pod Policy Group, keine Management-Adresse).',
           '**Lösung:** Sechs Static Node Management Addresses (OOB, default). In der Date and Time Policy default den Server 192.168.10.250 '
           'mit Management EPG OOB default. Pod Policy Group (z. B. PodPol) mit dieser Date Time Policy, im Pod Profile default dem Selector '
           'zuordnen.'],
    cause='Keine Management-Adressen, kein NTP-Server, und keine Pod Policy Group ist dem Pod zugeordnet.',
    tasks=[],
    checks=[check('Alle sechs Switches haben eine OOB-Adresse (zusätzlich zum APIC)', 'class', cls='mgmtRsOoBStNode',
                  under='uni/tn-mgmt/mgmtp-default/oob-default/', min=7),
            check('leaf101 hat 192.168.10.101/24', 'exists', dn='uni/tn-mgmt/mgmtp-default/oob-default/rsooBStNode-[topology/pod-1/node-101]',
                  attrs={'addr': '192.168.10.101/24', 'gw': '192.168.10.1'}),
            check('spine201 hat 192.168.10.201/24', 'exists', dn='uni/tn-mgmt/mgmtp-default/oob-default/rsooBStNode-[topology/pod-1/node-201]',
                  attrs={'addr': '192.168.10.201/24', 'gw': '192.168.10.1'}),
            check('Alle Switches NTP-synchron', 'ntp', min=6),
            check('Nur die freigegebene Zeitquelle ist eingetragen', 'class', cls='datetimeNtpProv', max=1, category='security'),
            check('Die freigegebene Zeitquelle wird genutzt', 'exists', dn='uni/fabric/time-default/ntpprov-192.168.10.250', category='security')],
    questions=[{'id': 'q1', 'q': 'Der NTP-Server ist in der Date and Time Policy eingetragen, trotzdem ist kein Switch synchron. Was fehlt am häufigsten?',
                'options': ['Die Zuordnung der Pod Policy Group im Pod Profile', 'Ein Contract', 'Ein zweiter NTP-Server', 'Ein Neustart'],
                'answer': 0, 'explain': 'Ohne Zuordnung wirkt die Policy auf keinen Switch.'},
               {'id': 'q2', 'q': 'Warum ist eine fremde Zeitquelle ein Sicherheitsthema?',
                'options': ['Falsche Zeit verfälscht Logs und Audit-Trails und kann Zertifikatsprüfungen stören', 'Ist sie nicht',
                            'Weil NTP verschlüsselt', 'Wegen der Lizenz'],
                'answer': 0, 'explain': 'Nachvollziehbarkeit hängt an einer vertrauenswürdigen Zeit.'}],
    solution='Adressen: `mgmtRsOoBStNode` unter `uni/tn-mgmt/mgmtp-default/oob-default` mit `tDn=topology/pod-1/node-101`, '
             '`addr=192.168.10.101/24`, `gw=192.168.10.1`. NTP: `datetimeNtpProv name=192.168.10.250` unter `uni/fabric/time-default` '
             'mit `datetimeRsNtpProvToEpg tDn=uni/tn-mgmt/mgmtp-default/oob-default`. Pod: `fabricPodPGrp PodPol` mit `fabricRsTimePol` '
             '(`tnDatetimePolName=default`) und `fabricRsPodPGrp tDn=uni/fabric/funcprof/podpgrp-PodPol` am Selector `pods-default-typ-ALL`.')

# ----------------------------------------------------------------------------
# Lab 11 - Static Leaf und Taboo
# ----------------------------------------------------------------------------
APP2 = host('app2', '00:50:56:10:20:12', '10.10.20.12/24', '10.10.20.1', 120, [[L102, 'eth1/3']], descr='zweiter App-Server')
lab(id='11-static-leaf-taboo', title='11 Static Leaf und Taboo Contracts', topic='Policy / Deployment', level='Mittel', duration='25 min',
    fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 03 und 32'], tools=['Tenant Shop > EPG App', 'Traffic Inspector', 'CLI: show vlan extended, show zoning-rule'],
    goals=['Eine EPG auf alle passenden Ports eines Leafs bringen und die Folgen kennen',
           'Verkehr unabhängig von den Contracts verbieten'],
    intro='Der Webshop läuft: web1 erreicht app1 auf TCP 8080 und per Ping (Contract web-to-app). Neu ist **app2** an **leaf102 '
          'eth1/3** (VLAN 120). Auf leaf102 hängen nur App-Server; das Team möchte dort nicht für jeden neuen Server eine eigene '
          'Port-Bindung pflegen.\n\nAußerdem verlangt die Security-Abteilung, dass die App-Server **nicht pingbar** sind – auch '
          'dann nicht, wenn später jemand einen Contract mit ICMP anlegt.',
    requirements=['app2 und jeder künftige App-Server an leaf102 (VLAN 120) landen automatisch in der EPG App.',
                  'Für app2 wird keine eigene Port-Bindung angelegt.',
                  'Ping zu den App-Servern ist verboten, unabhängig von den Contracts. Der Contract web-to-app bleibt unverändert.',
                  'TCP 8080 von Web zu App funktioniert weiter.'],
    limits=['Die Bindung pro Leaf deployt die EPG auf allen Ports des Leafs, deren Access Policy die Domain der EPG enthält – '
            'das ist hier gewollt, an Leafs mit gemischten Geräten wäre es ein Risiko (siehe Lab 44).'],
    hints=['**Konzept:** Eine EPG lässt sich statt pro Port auch pro Leaf binden. Für Verbote, die über allen Contracts stehen, '
           'gibt es eine eigene Contract-Art, die an der EPG als Schutz hängt.',
           '**Objekte:** An der EPG App: *Static Leafs* und *Contracts > Taboo Contract*. Im Tenant: *Contracts > Taboos* mit '
           'Subject und Filter (icmp aus common).',
           '**Prüfschritte:** Auf leaf102 `show vlan extended`: Auf welchen Ports liegt vlan-120? Traffic Inspector web1 → app1 ICMP: '
           'Der Reason Code zeigt, ob ein Taboo oder nur ein fehlender Contract verbietet.',
           '**Lösung:** An der EPG App Static Leaf Node 102, vlan-120. Taboo Contract no-ping (Subject mit Filter icmp) und an der '
           'EPG App als Taboo Contract eintragen. Den Contract web-to-app nicht anfassen.'],
    cause='app2 hat keine Bindung zur EPG App. Ping ist per Contract web-to-app erlaubt.',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True)], hosts=[WEB1, APP1, APP2], tasks=[],
    checks=[check('app2 gelernt in EPG App', 'endpoint', host='app2', epg='uni/tn-Shop/ap-Webshop/epg-App'),
            check('Keine eigene Port-Bindung für app2', 'class', cls='fvRsPathAtt', under='uni/tn-Shop/ap-Webshop/epg-App/',
                  attrs={'tDn': path(102, 'eth1/3')}, expect=False),
            check('web1 → app2 TCP 8080', 'traffic', src='web1', dst='app2', proto='tcp', port=8080, expect=True),
            check('web1 → app1 TCP 8080', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('Ping zu app1 verboten, unabhängig von Contracts', 'traffic', src='web1', dst='app1', proto='icmp', expect=False,
                  reason='POLICY_TABOO', category='security'),
            check('Ping zu app2 verboten, unabhängig von Contracts', 'traffic', src='web1', dst='app2', proto='icmp', expect=False,
                  reason='POLICY_TABOO', category='security'),
            check('Least Privilege Web → App: nur TCP 8080', 'exposure', src='web1', dst='app2', allow=['tcp/8080'], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum nicht einfach den Filter icmp aus dem Contract web-to-app entfernen?',
                'options': ['Dann ist Ping nur bis zum nächsten Contract mit ICMP verboten – der Taboo gilt über allen Contracts',
                            'Das geht technisch nicht', 'Weil dann auch TCP 8080 blockiert ist', 'Kein Unterschied'],
                'answer': 0, 'explain': 'Die Anforderung „unabhängig von den Contracts“ erfüllt nur eine Regel mit höherer Priorität.'},
               {'id': 'q2', 'q': 'Ein Notebook wird an leaf102 eth1/9 gesteckt und sendet VLAN 120. Was passiert?',
                'options': ['Es landet in der EPG App, weil die Bindung für den ganzen Leaf gilt',
                            'Nichts, es braucht eine eigene Bindung', 'Der Port wird deaktiviert', 'Es landet in der EPG Web'],
                'answer': 0, 'explain': 'Der Komfort hat einen Preis: Jeder passende Port des Leafs gehört zur EPG.'}],
    solution='Static Leaf: `fvRsNodeAtt tDn=topology/pod-1/node-102 encap=vlan-120` an der EPG App. Taboo: `vzTaboo no-ping` mit '
             '`vzTSubj` und `vzRsDenyRule tnVzFilterName=icmp`, an der EPG `fvRsProtBy tnVzTabooName=no-ping`.')

# ----------------------------------------------------------------------------
# Lab 12 - VMM-Integration mit vCenter
# ----------------------------------------------------------------------------
ESXI_ACCESS = mo('polUni', {}, mo('infraInfra', {},
    mo('infraAttEntityP', {'name': 'AAEP-ESXi'}),
    mo('infraFuncP', {}, mo('infraAccPortGrp', {'name': 'IPG-ESXi'}, mo('infraRsAttEntP', {'tDn': 'uni/infra/attentp-AAEP-ESXi'}))),
    mo('infraAccPortP', {'name': 'IntProf-Leaf101-102'},
       mo('infraHPortS', {'name': 'ESXi-Ports', 'type': 'range'},
          mo('infraPortBlk', {'name': 'block2', 'fromPort': '11', 'toPort': '11'}),
          mo('infraRsAccBaseGrp', {'tDn': 'uni/infra/funcprof/accportgrp-IPG-ESXi'})))))
VC12 = {'name': 'vcsa01', 'ip': '192.168.10.50', 'datacenter': 'DC-Frankfurt', 'user': 'administrator@vsphere.local', 'pwd': 'Lab12!vc',
        'hosts': [{'name': 'esx01', 'links': [[L101, 'eth1/11']], 'dvs': ['VDS-Prod'],
                   'vms': [{'name': 'web-vm1', 'mac': '00:50:56:12:10:21', 'ip': '10.10.10.21/24', 'gw': '10.10.10.1', 'network': 'Shop|Webshop|Web', 'silent': False}]},
                  {'name': 'esx02', 'links': [[L102, 'eth1/11']], 'dvs': ['VDS-Prod'],
                   'vms': [{'name': 'app-vm1', 'mac': '00:50:56:12:20:21', 'ip': '10.10.20.21/24', 'gw': '10.10.20.1', 'network': 'Shop|Webshop|App', 'silent': False}]}]}
VMM12 = mo('polUni', {},
    mo('infraInfra', {}, mo('fvnsVlanInstP', {'name': 'VLAN-Pool-VMM', 'allocMode': 'dynamic'}, mo('fvnsEncapBlk', {'from': 'vlan-1000', 'to': 'vlan-1099'})),
       mo('infraAttEntityP', {'name': 'AAEP-ESXi'}, mo('infraRsDomP', {'tDn': 'uni/vmmp-VMware/dom-VDS-Prod'}))),
    mo('vmmProvP', {'vendor': 'VMware'}, mo('vmmDomP', {'name': 'VDS-Prod'},
       mo('infraRsVlanNs', {'tDn': 'uni/infra/vlanns-[VLAN-Pool-VMM]-dynamic'}),
       mo('vmmUsrAccP', {'name': 'vc-admin', 'usr': 'administrator@vsphere.local', 'pwd': 'Lab12!vc'}),
       mo('vmmCtrlrP', {'name': 'vcsa01', 'hostOrIp': '192.168.10.50', 'rootContName': 'DC-Frankfurt'},
          mo('vmmRsAcc', {'tDn': 'uni/vmmp-VMware/dom-VDS-Prod/usracc-vc-admin'})))))
lab(id='12-vmm-vcenter', title='12 VMM-Integration mit VMware vCenter', topic='Virtual Networking', level='Fortgeschritten',
    duration='40 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 02 und 03'], tools=['Virtual Networking > VMM Domains', 'Simulation > vCenter', 'Traffic Inspector',
                                            'CLI: show vlan extended, show endpoint'],
    goals=['Eine vCenter VMM Domain anlegen und mit den EPGs verbinden', 'Verstehen, wer bei VMM die VLANs vergibt',
           'Port Groups Tenant|AP|EPG vom APIC erzeugen lassen'],
    intro='Im Webshop kommen virtuelle Server dazu. Im vCenter **vcsa01** (192.168.10.50, Datacenter **DC-Frankfurt**, Benutzer '
          '**administrator@vsphere.local**, Passwort **Lab12!vc**, nur Labor) gibt es den Distributed Switch **VDS-Prod** mit den Hosts '
          '**esx01** (leaf101 eth1/11) und **esx02** (leaf102 eth1/11). Die VMs **web-vm1** und **app-vm1** sind schon auf die Port Groups '
          '`Shop|Webshop|Web` und `Shop|Webshop|App` eingestellt – nur gibt es diese Port Groups noch nicht.\n\n'
          'Policy Group **IPG-ESXi** und Selector für Port 1/11 sind vorhanden, das AAEP **AAEP-ESXi** ist aber noch leer. '
          'Den Zustand im vCenter siehst du unter **Simulation > vCenter**. Die VLANs 1000–1099 sind für die Virtualisierung reserviert.',
    requirements=['Der APIC ist mit vcsa01 verbunden und verwaltet VDS-Prod (VMM Domain **VDS-Prod**).',
                  'web-vm1 landet in der EPG Web, app-vm1 in der EPG App – ohne dass jemand im vCenter Port Groups anlegt.',
                  'web-vm1 erreicht app-vm1 und app-vm1 ist auch vom Bare-Metal-Server web1 erreichbar (Contract web-to-app).',
                  'Für VMs gelten dieselben Regeln wie für Bare Metal: zwischen Web und App nur, was web-to-app erlaubt.'],
    limits=['vCenter wird simuliert: Verbindung, Port Groups, VLAN-Vergabe, VM-Zuordnung und LLDP-Sicht der ESXi-Hosts. '
            'vMotion und Host-Profile fehlen.'],
    hints=['**Konzept:** Bei VMM vergibt der APIC die VLANs selbst und legt die Port Groups im vCenter an. Dafür braucht er eine VMM '
           'Domain mit Zugangsdaten und einen VLAN-Bereich, aus dem er frei wählen darf.',
           '**Objekte:** VLAN Pool (Allocation Mode!), VMM Domain mit Credential und Controller, AAEP der ESXi-Ports mit dieser Domain, '
           'an den EPGs die VMM-Domain-Zuordnung.',
           '**Prüfschritte:** *Simulation > vCenter*: Gibt es die Port Groups, welche VLANs? Unter *Operational* der VMM Domain: verbunden? '
           '(Fault S0606, wenn nicht). Auf leaf101 `show endpoint`: Learning Source *learned,vmm*.',
           '**Lösung:** VLAN Pool VLAN-Pool-VMM mit *Dynamic Allocation* (vlan-1000 bis vlan-1099). VMM Domain VDS-Prod mit Credential '
           'und Controller vcsa01 (Datacenter DC-Frankfurt). AAEP-ESXi mit der VMM Domain. An Web und App *Add VMM Domain Association* '
           'mit Resolution Immediacy Immediate.'],
    cause='Es gibt keine VMM Domain; der APIC kennt das vCenter nicht und legt keine Port Groups an.',
    config=[SERVER_ACCESS, ESXI_ACCESS, shop_tenant(with_contracts=True)], hosts=[WEB1, APP1], vcenters=[VC12], tasks=[],
    checks=[check('VMM Domain VDS-Prod mit vCenter verbunden', 'vmm', dn='uni/vmmp-VMware/dom-VDS-Prod'),
            check('web-vm1 in EPG Web gelernt', 'endpoint', host='web-vm1', epg='uni/tn-Shop/ap-Webshop/epg-Web'),
            check('app-vm1 in EPG App gelernt', 'endpoint', host='app-vm1', epg='uni/tn-Shop/ap-Webshop/epg-App'),
            check('web-vm1 → app-vm1 TCP 8080', 'traffic', src='web-vm1', dst='app-vm1', proto='tcp', port=8080, expect=True),
            check('web1 (Bare Metal) → app-vm1 Ping', 'traffic', src='web1', dst='app-vm1', proto='icmp', expect=True),
            check('web-vm1 → app-vm1 SSH blockiert', 'traffic', src='web-vm1', dst='app-vm1', proto='tcp', port=22, expect=False,
                  reason='POLICY_', category='security'),
            check('Least Privilege VM Web → VM App: nur TCP 8080 und Ping', 'exposure', src='web-vm1', dst='app-vm1',
                  allow=['tcp/8080', 'icmp'], category='security'),
            check('app-vm1 baut außer Ping keine Verbindungen zu web-vm1 auf', 'exposure', src='app-vm1', dst='web-vm1', allow=['icmp'],
                  category='security')],
    questions=[{'id': 'q1', 'q': 'Warum braucht die VMM Domain einen VLAN Pool mit Dynamic Allocation?',
                'options': ['Der APIC wählt die VLANs für die Port Groups selbst aus dem Bereich', 'Weil vCenter keine statischen VLANs kennt',
                            'Weil sonst LLDP nicht geht', 'Braucht sie nicht'],
                'answer': 0, 'explain': 'Bei Static Allocation müsste jemand das VLAN pro EPG festlegen – das ist nicht der VMM-Weg.'},
               {'id': 'q2', 'q': 'Resolution Immediacy „On Demand“: Wann kommt das VLAN auf leaf102?',
                'options': ['Erst wenn eine VM der EPG auf einem Host an leaf102 läuft', 'Sofort beim Speichern', 'Nie', 'Nach einem Neustart'],
                'answer': 0, 'explain': 'On Demand spart Ressourcen auf den Leafs, macht die Fehlersuche aber weniger offensichtlich.'}],
    solution='Domain: `' + json.dumps(VMM12) + '`\n\nAn der EPG: `fvRsDomAtt tDn=uni/vmmp-VMware/dom-VDS-Prod resImedcy=immediate`. '
             'Die Port Group heißt `Tenant|Application Profile|EPG`.')

# ----------------------------------------------------------------------------
# Lab 13 - Shared Services zwischen Tenants
# ----------------------------------------------------------------------------
DNS1 = host('dns1', '00:50:56:13:99:53', '10.99.0.53/24', '10.99.0.1', 199, [[L102, 'eth1/4']], descr='zentraler DNS-Server')
SHARED13 = mo('fvTenant', {'name': 'Shared'}, mo('fvCtx', {'name': 'Services'}), bd('BD-DNS', 'Services', '10.99.0.1/24'),
              mo('fvAp', {'name': 'Infra'}, epg('DNS', 'BD-DNS', ports=[(path(102, 'eth1/4'), 199)])))
lab(id='13-shared-services', title='13 Shared Services: Route Leaking zwischen Tenants', topic='Policy / Inter-VRF', level='Fortgeschritten',
    duration='35 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 32 und 45'], tools=['Tenant Shared und Tenant Shop', 'Traffic Inspector', 'CLI: show ip route vrf, show zoning-rule'],
    goals=['Einen Dienst aus einem anderen Tenant und einer anderen VRF bereitstellen',
           'Verstehen, warum Route Leaking in der ACI an den Contract gekoppelt ist', 'Nur das freigeben, was gebraucht wird'],
    intro='Der zentrale DNS-Server **dns1** (10.99.0.53/24) steht im Tenant **Shared**, VRF **Services**, EPG **DNS**. Der Tenant '
          'Shared gehört dem Infrastruktur-Team; der Tenant **Shop** (VRF Prod) dem Webshop-Team.\n\n'
          '- web1: 10.10.10.11, EPG Web (Shop)\n- app1: 10.10.20.11, EPG App (Shop)\n- dns1: 10.99.0.53, EPG DNS (Shared)',
    requirements=['Die Webserver erreichen dns1 per DNS über UDP 53 – sonst nichts.',
                  'Die App-Server erreichen dns1 nicht.',
                  'dns1 baut keine Verbindungen in den Tenant Shop auf.',
                  'Der Dienst wird im Tenant Shared definiert; Shop nutzt ihn nur. Die VRFs bleiben getrennt (kein Zusammenlegen).'],
    limits=['Inter-VRF-Verkehr wird in der Simulation am Consumer-Leaf entschieden; Details wie die pcTag-Vergabe aus dem globalen '
            'Bereich werden nicht gezeigt.'],
    hints=['**Konzept:** Zwischen zwei VRFs gibt es in der ACI keine Routen „einfach so“. Erst ein Contract zwischen den EPGs löst '
           'das Route Leaking aus – und die beteiligten Subnetze müssen dafür freigegeben sein.',
           '**Objekte:** Contract-Scope (VRF, Tenant, Global), *Export Contract* in den anderen Tenant (Contract Interface), am '
           'Provider das Subnetz an der EPG, am Consumer das BD-Subnetz – jeweils *Shared between VRFs*.',
           '**Prüfschritte:** Traffic Inspector web1 → dns1 UDP 53: Steht dort INTERVRF_LEAK_MISSING, fehlt Scope oder Subnetz. '
           'Auf leaf101 `show ip route vrf Shop:Prod`: Ist 10.99.0.0/24 da?',
           '**Lösung:** Im Tenant Shared Filter udp/53 und Contract dns mit Scope Global, EPG DNS stellt bereit, an der EPG DNS das '
           'Subnetz 10.99.0.1/24 *Shared between VRFs*. Contract nach Shop exportieren, an der EPG Web als Consumed Contract Interface. '
           'BD-Web-Subnetz zusätzlich *Shared between VRFs*. BD-App bleibt unverändert.'],
    cause='Es gibt keinen Contract zwischen Web und DNS; ohne ihn und ohne Shared-Subnetze leakt die ACI keine Routen.',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True), SHARED13], hosts=[WEB1, APP1, DNS1], tasks=[],
    checks=[check('web1 → dns1 UDP 53', 'traffic', src='web1', dst='dns1', proto='udp', port=53, expect=True),
            check('Der Dienst ist im Tenant Shared definiert', 'class', cls='vzBrCP', under='uni/tn-Shared/'),
            check('Least Privilege Web → DNS: nur UDP 53', 'exposure', src='web1', dst='dns1', allow=['udp/53'], category='security'),
            check('app1 → dns1 blockiert', 'traffic', src='app1', dst='dns1', proto='udp', port=53, expect=False, category='security'),
            check('dns1 baut keine Verbindungen zu Web auf', 'exposure', src='dns1', dst='web1', allow=[], category='security'),
            check('dns1 erreicht app1 nicht', 'traffic', src='dns1', dst='app1', proto='icmp', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Warum reicht ein Contract mit Scope VRF (context) hier nicht?',
                'options': ['Er gilt nur innerhalb einer VRF – Shop und Shared haben verschiedene VRFs und Tenants',
                            'Er reicht', 'Weil UDP nicht erlaubt ist', 'Weil der Contract im falschen AP liegt'],
                'answer': 0, 'explain': 'Über Tenant- und VRF-Grenzen hinweg braucht es Scope Global (bzw. Tenant innerhalb eines Tenants).'},
               {'id': 'q2', 'q': 'Wo steht beim Provider das Subnetz für das Route Leaking?',
                'options': ['An der EPG des Providers, mit Shared between VRFs', 'Nur am BD', 'Am L3Out', 'Nirgends'],
                'answer': 0, 'explain': 'So leakt nur das Netz des Dienstes, nicht automatisch alles im BD.'},
               {'id': 'q3', 'q': 'In welcher VRF stehen nach der Lösung die Zoning Rules des Contracts dns (show zoning-rule)?',
                'options': ['In der VRF des Consumers (Shop:Prod); in der Provider-VRF steht nur DNS -> 14 permit_override',
                            'In der VRF des Providers (Shared:Services)', 'In beiden VRFs gleich', 'In keiner, Shared Services brauchen keine Regeln'],
                'answer': 0, 'explain': 'Bei Inter-VRF-Contracts setzt die Consumer-VRF die Policy durch. Dort steht zusätzlich '
                                        'DNS -> 0 shsrc_any_any_deny(12), damit der Provider nur über den Contract hinein darf.'}],
    solution='Tenant Shared: `vzBrCP dns scope=global` mit Filter udp/53, an der EPG DNS `fvRsProv` und `fvSubnet ip=10.99.0.1/24 '
             'scope=private,shared`. Export: `vzCPIf name=dns` im Tenant Shop mit `vzRsIf tDn=uni/tn-Shared/brc-dns`. Consumer: '
             '`fvRsConsIf tnVzCPIfName=dns` an der EPG Web und `fvSubnet 10.10.10.1/24 scope=private,shared` am BD-Web.')

# ----------------------------------------------------------------------------
# Lab 14 - L2Out und Migration vom Legacy-Netz
# ----------------------------------------------------------------------------
WEB2 = host('web2', '00:50:56:14:50:11', '10.10.50.11/24', '10.10.50.1', 150, [[L101, 'eth1/6']], descr='neuer Server in der ACI')
OLD14 = dict(host('old-srv', '00:50:56:14:50:20', '10.10.50.20/24', '10.10.50.1', 300, [[L103, 'eth1/20']],
                  descr='Altsystem hinter dem Legacy-Switch, sendet nie von selbst'), silent=True)
MIG14 = mo('fvTenant', {'name': 'Shop'},
           bd('BD-Migration', 'Prod', unicastRoute='no', arpFlood='no', unkMacUcastAct='flood'),
           mo('fvAp', {'name': 'Migration'}, epg('Neu', 'BD-Migration', ports=[(path(101, 'eth1/6'), 150)])))
L2ACC14 = mo('polUni', {},
             mo('infraInfra', {},
                mo('fvnsVlanInstP', {'name': 'VLAN-Pool-Legacy', 'allocMode': 'static'}, mo('fvnsEncapBlk', {'from': 'vlan-300', 'to': 'vlan-300'})),
                mo('infraAttEntityP', {'name': 'AAEP-Legacy'}, mo('infraRsDomP', {'tDn': 'uni/l2dom-L2Dom-Legacy'})),
                mo('infraFuncP', {}, mo('infraAccPortGrp', {'name': 'IPG-Legacy'}, mo('infraRsAttEntP', {'tDn': 'uni/infra/attentp-AAEP-Legacy'}))),
                mo('infraAccPortP', {'name': 'IntProf-Leaf103'}, mo('infraHPortS', {'name': 'legacy', 'type': 'range'},
                   mo('infraPortBlk', {'name': 'block2', 'fromPort': '20', 'toPort': '20'}),
                   mo('infraRsAccBaseGrp', {'tDn': 'uni/infra/funcprof/accportgrp-IPG-Legacy'}))),
                mo('infraNodeP', {'name': 'SwProf-Leaf103'}, mo('infraLeafS', {'name': '103', 'type': 'range'},
                   mo('infraNodeBlk', {'name': 'blk', 'from_': '103', 'to_': '103'})),
                   mo('infraRsAccPortP', {'tDn': 'uni/infra/accportprof-IntProf-Leaf103'}))),
             mo('l2extDomP', {'name': 'L2Dom-Legacy'}, mo('infraRsVlanNs', {'tDn': 'uni/infra/vlanns-[VLAN-Pool-Legacy]-static'})))
L2OUT14 = mo('fvTenant', {'name': 'Shop'},
             mo('vzBrCP', {'name': 'migration', 'scope': 'context'}, mo('vzSubj', {'name': 'any', 'revFltPorts': 'yes'}, mo('vzRsSubjFiltAtt', {'tnVzFilterName': 'default'}))),
             mo('fvAp', {'name': 'Migration'}, mo('fvAEPg', {'name': 'Neu'}, mo('fvRsCons', {'tnVzBrCPName': 'migration'}))),
             mo('l2extOut', {'name': 'Legacy'}, mo('l2extRsEBd', {'tnFvBDName': 'BD-Migration', 'encap': 'vlan-300'}),
                mo('l2extRsL2DomAtt', {'tDn': 'uni/l2dom-L2Dom-Legacy'}),
                mo('l2extLNodeP', {'name': 'default'}, mo('l2extLIfP', {'name': 'default'}, mo('l2extRsPathL2OutAtt', {'tDn': path(103, 'eth1/20')}))),
                mo('l2extInstP', {'name': 'LegacyNet'}, mo('fvRsProv', {'tnVzBrCPName': 'migration'}))))
lab(id='14-l2out-migration', title='14 L2Out und Migration: stille Hosts und ARP Flooding', topic='Netzwerk-Migration', level='Fortgeschritten',
    duration='40 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 02 und 34'], tools=['Tenant > Networking > L2Outs', 'Traffic Inspector', 'Tenant > Networking > Bridge Domains',
                                            'CLI: show endpoint, show mac address-table'],
    goals=['Ein altes Netz per L2Out an eine Bridge Domain anbinden',
           'Verstehen, warum stille Hosts in einer reinen Layer-2-BD unerreichbar bleiben', 'BD-Einstellungen für eine Migrationsphase wählen'],
    intro='Das Subnetz **10.10.50.0/24** zieht vom alten Netz in die ACI. Das Gateway **10.10.50.1** bleibt während der Migration noch '
          'auf dem Legacy-Router – die **BD-Migration** ist deshalb reines Layer 2 (Unicast Routing aus, kein Subnetz). Der neue Server '
          '**web2** (EPG **Neu**) ist schon in der ACI.\n\nDer Legacy-Switch hängt an **leaf103 eth1/20** und spricht **VLAN 300**. Dahinter '
          'steht **old-srv** (10.10.50.20) – ein Altsystem, das nie von selbst sendet. Unter *Simulation > Topologie & Hosts* siehst du old-srv am Übergabeport zum Altnetz. Der Legacy-Switch ist in diesem Lab kein eigenes bedienbares Gerät.\n\nFür die Migrationsphase ist zwischen dem alten '
          'Netz und der EPG Neu freier Verkehr abgenommen (Filter *default* aus common).',
    requirements=['Das alte Netz ist als L2Out **Legacy** an BD-Migration angebunden, über leaf103 eth1/20 mit VLAN 300.',
                  'web2 erreicht old-srv, obwohl old-srv nie von selbst sendet.',
                  'Das Gateway bleibt auf dem Legacy-Router: keine Gateway-Adresse für 10.10.50.0/24 in der ACI.',
                  'Das alte Netz wird nur an diesem einen Port angebunden.'],
    limits=['Der Legacy-Switch wird als Host-Gruppe hinter einem Port simuliert; Spanning Tree des Altnetzes ist nicht modelliert '
            '(siehe Lab 28 für MCP).'],
    hints=['**Konzept:** Eine BD ohne Unicast Routing kann unbekannte Ziele nicht selbst per ARP suchen. Wer nie sendet, wird nie '
           'gelernt – dann muss die Fabric die Anfrage an alle Ports der BD verteilen.',
           '**Objekte:** External Bridged Domain mit VLAN Pool, AAEP, Policy Group und Profile für leaf103 eth1/20. Im Tenant ein L2Out '
           'mit BD, Encap, Pfad und External EPG; ein Contract zur EPG Neu. In der BD die ARP-Einstellungen.',
           '**Prüfschritte:** Traffic Inspector web2 → old-srv: Der Schritt „ARP“ sagt, warum es scheitert. EP Tracker old-srv: gelernt?',
           '**Lösung:** VLAN Pool vlan-300, L2Dom-Legacy, AAEP, IPG und Profile für 103/eth1/20. L2Out Legacy (BD-Migration, vlan-300, '
           'Pfad eth1/20, External EPG LegacyNet). Contract migration (Filter default): LegacyNet stellt bereit, Neu konsumiert. '
           'Am BD-Migration **ARP Flooding** an; Unicast Routing bleibt aus, kein Subnetz.'],
    cause='Es gibt keine Anbindung des alten Netzes. Ohne ARP Flooding erreicht die ARP-Anfrage den stillen Host nicht.',
    config=[SERVER_ACCESS, shop_tenant(), MIG14], hosts=[WEB2, OLD14], tasks=[],
    checks=[check('Keine Konfigurationsfehler (F0467) im Tenant Shop', 'nofaults', under='uni/tn-Shop', code='F0467'),
            check('L2Out Legacy an leaf103 eth1/20', 'class', cls='l2extRsPathL2OutAtt', under='uni/tn-Shop/l2out-Legacy/',
                  attrs={'tDn': path(103, 'eth1/20')}),
            check('web2 → old-srv Ping', 'traffic', src='web2', dst='old-srv', proto='icmp', expect=True),
            check('Kein Gateway für 10.10.50.0/24 in der ACI', 'class', cls='fvSubnet', under='uni/tn-Shop/BD-BD-Migration/', expect=False),
            check('Unicast Routing im BD-Migration bleibt aus', 'exists', dn='uni/tn-Shop/BD-BD-Migration', attrs={'unicastRoute': 'no'}),
            check('Das alte Netz hängt nur an einem Port', 'class', cls='l2extRsPathL2OutAtt', under='uni/tn-Shop/', max=1, category='security')],
    questions=[{'id': 'q1', 'q': 'Warum scheitert der Ping, obwohl das L2Out steht?',
                'options': ['old-srv ist still und ohne Unicast Routing gibt es kein ARP Glean – ohne ARP Flooding erreicht ihn die Anfrage nicht',
                            'Weil der Contract fehlt', 'Weil das VLAN falsch ist', 'Weil L2Outs kein ICMP können'],
                'answer': 0, 'explain': 'Mit Unicast Routing und BD-Subnetz könnte die ACI per Glean suchen; in der Migrationsphase gibt es beides nicht.'},
               {'id': 'q2', 'q': 'Warum braucht es einen Contract, obwohl alles in derselben BD liegt?',
                'options': ['Das External EPG des L2Outs ist eine eigene Sicherheitszone mit eigenem pcTag', 'Braucht es nicht',
                            'Wegen des VLANs', 'Weil L2Outs immer geroutet werden'],
                'answer': 0, 'explain': 'Wie bei zwei EPGs im selben BD (Lab 34): Bridging ist nicht Policy.'}],
    solution='Access: `' + json.dumps(L2ACC14) + '`\n\nTenant: `' + json.dumps(L2OUT14) + '`\n\nUnd am BD: `arpFlood=yes`. '
             'In der Migrationsphase typisch: L2 Unknown Unicast *Flood*, ARP Flooding *an*, Unicast Routing *aus*.')

# ----------------------------------------------------------------------------
# Lab 15 - Transit Routing und Route Control
# ----------------------------------------------------------------------------
WAN15 = router('wan1', L103, 'eth1/48', '172.16.0.2/30', 'ospf', networks=('8.8.8.0/24', '1.1.1.0/24'),
               advertise=('8.8.8.0/24', '1.1.1.0/24'))
PARTNER15 = router('partner1', L104, 'eth1/47', '172.16.1.2/30', 'bgp', vlan=301, rid='100.64.0.1',
                   networks=('192.168.50.0/24', '10.66.0.0/16'), advertise=('192.168.50.0/24', '10.66.0.0/16'))
ACC15 = [access('VLAN-Pool-WAN', 300, 399, 'L3Dom-WAN', 'AAEP-WAN', 'IPG-WAN', 'IntProf-Leaf103', 'wan', 48, 48,
                'SwProf-Leaf103', 103, 103, l3=True),
         access('VLAN-Pool-ISP', 300, 310, 'L3Dom-ISP', 'AAEP-ISP', 'IPG-ISP', 'IntProf-Leaf104', 'isp', 47, 47,
                'SwProf-Leaf104', 104, 104, l3=True),
         mo('polUni', {}, mo('fabricInst', {}, mo('bgpInstPol', {'name': 'default'}, mo('bgpAsP', {'asn': '65001'}),
                                                    mo('bgpRRP', {}, mo('bgpRRNodePEp', {'id': '201'}), mo('bgpRRNodePEp', {'id': '202'})))))]
TEN15 = mo('fvTenant', {'name': 'Shop'},
           filt('https', {'name': 'https', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': 'https', 'dToPort': 'https'}),
           contract('web-to-internet', ['icmp', 'https']),
           bd('BD-Web', 'Prod', '10.10.10.1/24', 'public', 'WAN'),
           mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-internet'}))),
           mo('l3extOut', {'name': 'WAN'}, mo('l3extRsEctx', {'tnFvCtxName': 'Prod'}),
              mo('l3extRsL3DomAtt', {'tDn': 'uni/l3dom-L3Dom-WAN'}), mo('ospfExtP', {'areaId': '0.0.0.1'}),
              mo('l3extLNodeP', {'name': 'border'}, mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-103', 'rtrId': '1.1.1.103'}),
                 mo('l3extLIfP', {'name': 'eth48'}, mo('ospfIfP', {}),
                    mo('l3extRsPathL3OutAtt', {'tDn': path(103, 'eth1/48'), 'ifInstT': 'l3-port', 'addr': '172.16.0.1/30', 'mtu': '1500'}))),
              mo('l3extInstP', {'name': 'Internet'}, mo('l3extSubnet', {'ip': '0.0.0.0/0'}), mo('fvRsProv', {'tnVzBrCPName': 'web-to-internet'}))),
           mo('l3extOut', {'name': 'Partner'}, mo('l3extRsEctx', {'tnFvCtxName': 'Prod'}),
              mo('l3extRsL3DomAtt', {'tDn': 'uni/l3dom-L3Dom-ISP'}), mo('bgpExtP', {}),
              mo('l3extLNodeP', {'name': 'border'}, mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-104', 'rtrId': '1.1.1.104'}),
                 mo('l3extLIfP', {'name': 'eth47'},
                    mo('l3extRsPathL3OutAtt', {'tDn': path(104, 'eth1/47'), 'ifInstT': 'sub-interface', 'encap': 'vlan-301', 'addr': '172.16.1.1/30'},
                       mo('bgpPeerP', {'addr': '172.16.1.2'}, mo('bgpAsP', {'asn': '65100'}))))),
              mo('l3extInstP', {'name': 'PartnerNet'}, mo('l3extSubnet', {'ip': '192.168.50.0/24'}))))
SOL15 = mo('fvTenant', {'name': 'Shop'},
           contract('transit', ['default']),
           mo('l3extOut', {'name': 'WAN'}, mo('l3extInstP', {'name': 'Internet'},
              mo('l3extSubnet', {'ip': '192.168.50.0/24', 'scope': 'export-rtctrl'}), mo('fvRsProv', {'tnVzBrCPName': 'transit'}))),
           mo('l3extOut', {'name': 'Partner', 'enforceRtctrl': 'export,import'}, mo('l3extInstP', {'name': 'PartnerNet'},
              mo('l3extSubnet', {'ip': '192.168.50.0/24', 'scope': 'import-security,import-rtctrl'}),
              mo('l3extSubnet', {'ip': '8.8.8.0/24', 'scope': 'export-rtctrl'}), mo('fvRsCons', {'tnVzBrCPName': 'transit'}))))
lab(id='15-transit-route-control', title='15 Transit Routing und Route Control', topic='L3Out / Routing', level='Fortgeschritten',
    duration='40 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 06 und 09'], tools=['Tenant > Networking > L3Outs', 'Simulation > Externe Router', 'Traffic Inspector',
                                            'CLI: show ip route vrf, show bgp ipv4 unicast vrf'],
    goals=['Routen von einem L3Out zum anderen weitergeben (Transit Routing)', 'Steuern, welche Routen die ACI annimmt und weitergibt',
           'Den Unterschied zwischen exaktem Match und Aggregate verstehen'],
    intro='Der Webshop hat zwei L3Outs im VRF Prod: **WAN** (OSPF zu **wan1** auf leaf103, Netze 8.8.8.0/24 und 1.1.1.0/24) '
          'und **Partner** (eBGP zu **partner1** auf leaf104, Netze 192.168.50.0/24 und 10.66.0.0/16). Beide Nachbarschaften laufen, '
          'web1 erreicht das Internet über WAN.',
    requirements=['Das Partnernetz 192.168.50.0/24 erreicht über die ACI das Netz 8.8.8.0/24.',
                  'Der Partner sieht 1.1.1.0/24 nicht und erreicht es nicht.',
                  'Das interne Partnernetz 10.66.0.0/16 gelangt nicht in die ACI.',
                  'Der Partner erreicht die Server des Webshops nicht.',
                  'web1 erreicht das Internet weiterhin.'],
    limits=['Route Control wird über Subnetze am External EPG modelliert (exakter Match, Aggregate). Route Maps mit Match/Set-Regeln fehlen.'],
    hints=['**Konzept:** Die ACI gibt Routen, die sie über ein L3Out lernt, nicht automatisch an ein anderes L3Out weiter. Was ein L3Out '
           'nach außen ankündigt und was es von außen annimmt, steuern Subnetze am External EPG mit eigenen Scopes – getrennt von der '
           'Klassifizierung für die Policy.',
           '**Objekte:** External EPGs Internet (WAN) und PartnerNet (Partner), dort Subnetze mit *Export Route Control*, *Import Route '
           'Control* und *External Subnets for the External EPG*; am L3Out *Route Control Enforcement*. Ein Contract zwischen den External EPGs.',
           '**Prüfschritte:** leaf104 `show ip route vrf Shop:Prod`: Ist 10.66.0.0/16 da? *Simulation > Externe Router*: Was lernen wan1 und '
           'partner1? Traffic Inspector 192.168.50.10 → 8.8.8.8: Routing oder Policy?',
           '**Lösung:** Internet: 192.168.50.0/24 nur mit Export Route Control. PartnerNet: 8.8.8.0/24 mit Export Route Control (exakter '
           'Match, kein 0.0.0.0/0 Aggregate), 192.168.50.0/24 mit Import Route Control und External Subnets. L3Out Partner: Enforcement '
           'Import und Export. Contract (z. B. transit): Internet stellt bereit, PartnerNet konsumiert.'],
    cause='Es gibt keine Route Control zwischen den L3Outs, keinen Contract zwischen den External EPGs, und die ACI übernimmt alle Partner-Routen.',
    config=[SERVER_ACCESS] + ACC15 + [shop_tenant(), TEN15], hosts=[WEB1], routers=[WAN15, PARTNER15], tasks=[],
    checks=[check('Transit: 192.168.50.10 → 8.8.8.8', 'traffic', src='192.168.50.10', dst='8.8.8.8', proto='icmp', expect=True),
            check('wan1 lernt 192.168.50.0/24', 'learned', router='wan1', prefix='192.168.50.0/24'),
            check('partner1 lernt 8.8.8.0/24', 'learned', router='partner1', prefix='8.8.8.0/24'),
            check('web1 → 8.8.8.8 funktioniert weiter', 'traffic', src='web1', dst='8.8.8.8', proto='icmp', expect=True),
            check('partner1 lernt 1.1.1.0/24 nicht', 'learned', router='partner1', prefix='1.1.1.0/24', expect=False, category='security'),
            check('192.168.50.10 → 1.1.1.1 blockiert', 'traffic', src='192.168.50.10', dst='1.1.1.1', proto='icmp', expect=False, category='security'),
            check('10.66.0.0/16 nicht in der ACI (leaf104)', 'route', node=104, vrf='Shop:Prod', prefix='10.66.0.0/16', expect=False,
                  category='security'),
            check('192.168.50.10 → web1 blockiert', 'traffic', src='192.168.50.10', dst='web1', proto='icmp', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Warum reicht am External EPG PartnerNet nicht einfach 0.0.0.0/0 mit Aggregate Export?',
                'options': ['Dann bekommt der Partner alle Routen, auch 1.1.1.0/24', 'Weil Aggregate in BGP nicht geht', 'Das reicht',
                            'Weil dann 10.66.0.0/16 importiert wird'],
                'answer': 0, 'explain': 'Aggregate Export gibt alles weiter, was im Präfix liegt. Exakter Match gibt nur das eine Präfix weiter.'},
               {'id': 'q2', 'q': 'Was ist der Unterschied zwischen „External Subnets for the External EPG“ und „Export Route Control Subnet“?',
                'options': ['Das eine klassifiziert Quell-/Zieladressen für die Policy, das andere steuert Routen-Ankündigungen',
                            'Kein Unterschied', 'Beides steuert nur Routing', 'Beides steuert nur die Policy'],
                'answer': 0, 'explain': 'Routing und Policy sind getrennt: Eine Route kann exportiert werden, ohne dass dort klassifiziert wird.'}],
    solution='`' + json.dumps(SOL15) + '`\\n\\nExport Route Control Subnets steuern, welche Routen ein L3Out an seinen Nachbarn '
             'gibt; Import Route Control Subnets (nur mit Enforcement *Import*) steuern, was die ACI übernimmt. '
             'Klassifiziert wird weiterhin nur über *External Subnets for the External EPG*.')

# ----------------------------------------------------------------------------
# Lab 16 - Service Graph mit Policy-Based Redirect (Firewall)
# ----------------------------------------------------------------------------
FW16 = {'name': 'fw1', 'links': [[L102, 'eth1/20']], 'allow': ['tcp/8080'],
        'ifs': [{'name': 'outside', 'vlan': 401, 'ip': '192.168.100.10/24', 'mac': '00:50:56:FA:01:01'},
                {'name': 'inside', 'vlan': 402, 'ip': '192.168.101.10/24', 'mac': '00:50:56:FA:01:02'}]}
FWPORT16 = mo('polUni', {}, mo('infraInfra', {}, mo('infraAccPortP', {'name': 'IntProf-Leaf101-102'},
    mo('infraHPortS', {'name': 'FW-Ports', 'type': 'range'}, mo('infraPortBlk', {'name': 'block2', 'fromPort': '20', 'toPort': '20'}),
       mo('infraRsAccBaseGrp', {'tDn': 'uni/infra/funcprof/accportgrp-IPG-Server-Access'})))))
LDEV16 = 'uni/tn-Shop/lDevVip-FW1'
SOL16 = [
    ['uni/infra/vlanns-[VLAN-Pool-Server]-static', mo('fvnsVlanInstP', {}, mo('fvnsEncapBlk', {'from': 'vlan-400', 'to': 'vlan-410'}))],
    ['uni', mo('fvTenant', {'name': 'Shop'},
               bd('BD-FW-Ext', 'Prod', '192.168.100.1/24', epMoveDetectMode='garp'),
               bd('BD-FW-Int', 'Prod', '192.168.101.1/24', epMoveDetectMode='garp'),
               mo('vnsLDevVip', {'name': 'FW1', 'svcType': 'FW', 'devtype': 'PHYSICAL', 'funcType': 'GoTo'},
                  mo('vnsRsALDevToPhysDomP', {'tDn': 'uni/phys-PhysDom-Server'}),
                  mo('vnsCDev', {'name': 'fw1'},
                     mo('vnsCIf', {'name': 'outside'}, mo('vnsRsCIfPathAtt', {'tDn': path(102, 'eth1/20')})),
                     mo('vnsCIf', {'name': 'inside'}, mo('vnsRsCIfPathAtt', {'tDn': path(102, 'eth1/20')}))),
                  mo('vnsLIf', {'name': 'consumer', 'encap': 'vlan-401'}, mo('vnsRsCIfAttN', {'tDn': LDEV16 + '/cDev-fw1/cIf-[outside]'})),
                  mo('vnsLIf', {'name': 'provider', 'encap': 'vlan-402'}, mo('vnsRsCIfAttN', {'tDn': LDEV16 + '/cDev-fw1/cIf-[inside]'}))),
               mo('vnsSvcCont', {},
                  mo('vnsSvcRedirectPol', {'name': 'PBR-Ext'}, mo('vnsRedirectDest', {'ip': '192.168.100.10', 'mac': '00:50:56:FA:01:01'})),
                  mo('vnsSvcRedirectPol', {'name': 'PBR-Int'}, mo('vnsRedirectDest', {'ip': '192.168.101.10', 'mac': '00:50:56:FA:01:02'}))),
               mo('vnsAbsGraph', {'name': 'FW-Graph'}, mo('vnsAbsNode', {'name': 'N1', 'funcType': 'GoTo', 'routingMode': 'Redirect'},
                                                           mo('vnsRsNodeToLDev', {'tDn': LDEV16}))),
               mo('vnsLDevCtx', {'ctrctNameOrLbl': 'web-to-app', 'graphNameOrLbl': 'FW-Graph', 'nodeNameOrLbl': 'N1'},
                  mo('vnsRsLDevCtxToLDev', {'tDn': LDEV16}),
                  mo('vnsLIfCtx', {'connNameOrLbl': 'consumer'}, mo('vnsRsLIfCtxToBD', {'tDn': 'uni/tn-Shop/BD-BD-FW-Ext'}),
                     mo('vnsRsLIfCtxToLIf', {'tDn': LDEV16 + '/lIf-consumer'}),
                     mo('vnsRsLIfCtxToSvcRedirectPol', {'tDn': 'uni/tn-Shop/svcCont/svcRedirectPol-PBR-Ext'})),
                  mo('vnsLIfCtx', {'connNameOrLbl': 'provider'}, mo('vnsRsLIfCtxToBD', {'tDn': 'uni/tn-Shop/BD-BD-FW-Int'}),
                     mo('vnsRsLIfCtxToLIf', {'tDn': LDEV16 + '/lIf-provider'}),
                     mo('vnsRsLIfCtxToSvcRedirectPol', {'tDn': 'uni/tn-Shop/svcCont/svcRedirectPol-PBR-Int'}))),
               mo('vzBrCP', {'name': 'web-to-app'}, mo('vzSubj', {'name': 'subj'}, mo('vzRsSubjGraphAtt', {'tnVnsAbsGraphName': 'FW-Graph'}))))]]
lab(id='16-service-graph-pbr', title='16 Service Graph mit Policy-Based Redirect', topic='L4-L7 Services', level='Fortgeschritten',
    duration='45 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 32 und 35'], tools=['Tenants > Shop > Services > L4-L7', 'Simulation > L4-L7 Geräte', 'Traffic Inspector',
                                            'CLI: show zoning-rule, show service redir info'],
    goals=['Eine Firewall per Service Graph in einen bestehenden Contract einhängen', 'Verkehr umleiten, ohne die Server umzukonfigurieren',
           'Shadow-EPGs, Redirect-Regeln und Faults verstehen'],
    intro='Der Verkehr von **Web** zu **App** (Contract **web-to-app**: tcp/8080 und ICMP) soll künftig durch die Firewall **fw1** – ohne '
          'dass die Server ihr Gateway ändern.\n\n'
          'fw1 hängt an **leaf102 eth1/20** (Port-Policy vorhanden) mit zwei 802.1Q-Interfaces:\n'
          '- **outside** vlan-401, 192.168.100.10/24, MAC 00:50:56:FA:01:01\n- **inside** vlan-402, 192.168.101.10/24, MAC 00:50:56:FA:01:02\n\n'
          'Das Regelwerk der Firewall gehört dem Security-Team und wird nicht geändert (siehe *Simulation > L4-L7 Geräte*).',
    requirements=['Jeder Verkehr von Web zu App, den der Contract web-to-app erlaubt, läuft durch fw1.',
                  'web1 erreicht app1 auf TCP 8080.',
                  'Die Server behalten Adresse und Gateway; die Firewall bekommt eigene Transfernetze 192.168.100.0/24 und 192.168.101.0/24.',
                  'Was die Firewall verbietet, kommt nicht durch – auch nicht, wenn der Contract es erlaubt.'],
    limits=['Die Firewall wird als Regelwerk (erlaubte Dienste) simuliert. Unmanaged Mode, Go-To, ein Node, PBR mit statischen Zielen; '
            'Health Groups, Tracking und Managed Mode fehlen.'],
    hints=['**Konzept:** Policy-Based Redirect leitet Verkehr, den ein Contract erlaubt, an ein L4-L7-Gerät um. Dafür braucht es drei '
           'Bausteine: das Gerät (wo es hängt, welche VLANs), die Vorlage (welcher Graph) und die Zuordnung zum Contract (welche BDs, '
           'welche Redirect-Ziele).',
           '**Objekte:** Encap-Block für die Firewall-VLANs im VLAN Pool, zwei Service-BDs, L4-L7 Device (Concrete Device, Cluster Interfaces), '
           'zwei PBR Policies mit IP und MAC der Firewall, Service Graph Template mit Redirect, Device Selection Policy, am Subject der Graph.',
           '**Prüfschritte:** *Deployed Graph Instances*: applied oder Fault? Traffic Inspector web1 → app1 TCP 8080: Steht fw1 im Pfad? '
           'Warum scheitert Ping danach? Auf leaf101 `show zoning-rule` (Action redir) und `show service redir info`.',
           '**Lösung:** vlan-400 bis 410 im VLAN-Pool-Server. BD-FW-Ext 192.168.100.1/24 und BD-FW-Int 192.168.101.1/24 (IP Routing an, '
           'Subnetz als Gateway der Firewall, GARP-based EP Move Detection an – so empfiehlt es Cisco für Service-BDs mit PBR). Device FW1 '
           '(Firewall, physisch, GoTo) mit Cluster Interfaces consumer (vlan-401, outside) und provider (vlan-402, inside). PBR-Ext/PBR-Int '
           'mit IP und MAC der Firewall-Interfaces. Graph FW-Graph mit Redirect, auf web-to-app anwenden.'],
    cause='Es gibt kein L4-L7 Device, keinen Service Graph und keine PBR Policy; die Firewall-VLANs fehlen im Pool.',
    config=[SERVER_ACCESS, FWPORT16, shop_tenant(with_contracts=True)], hosts=[WEB1, APP1], devices=[FW16], tasks=[],
    checks=[check('Graph-Instanz applied', 'graph', contract='uni/tn-Shop/brc-web-to-app'),
            check('fw1 outside im Service-BD gelernt', 'endpoint', host='fw1:outside'),
            check('web1 → app1 TCP 8080 über die Firewall', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True, via='fw1'),
            check('Ping wird von der Firewall verworfen', 'traffic', src='web1', dst='app1', proto='icmp', expect=False, reason='FIREWALL_',
                  category='security'),
            check('web1 → app1 SSH bleibt blockiert', 'traffic', src='web1', dst='app1', proto='tcp', port=22, expect=False, category='security'),
            check('App baut keine Verbindung zu Web auf (TCP 8080)', 'traffic', src='app1', dst='web1', proto='tcp', port=8080, expect=False,
                  category='security')],
    questions=[{'id': 'q1', 'q': 'Warum ist Ping nach dem Service Graph blockiert, obwohl der Contract ICMP erlaubt?',
                'options': ['Der Contract leitet ICMP an die Firewall um, und deren Regelwerk erlaubt nur TCP 8080',
                            'Weil PBR kein ICMP kann', 'Weil der Contract geändert wurde', 'Weil die Shadow-EPG ICMP blockt'],
                'answer': 0, 'explain': 'Der Contract entscheidet, was umgeleitet wird; die Firewall entscheidet, was durchkommt.'},
               {'id': 'q2', 'q': 'Die PBR Policy hat die falsche MAC der Firewall. Was passiert?',
                'options': ['Die Leafs schicken den Verkehr an eine MAC, die niemand hat – er geht verloren', 'Nichts, die IP reicht',
                            'Die ACI lernt die MAC selbst', 'Die Firewall antwortet trotzdem'],
                'answer': 0, 'explain': 'Bei PBR schreibt der Leaf die Ziel-MAC um; deshalb muss sie stimmen (oder per IP SLA/Location ermittelt werden).'}],
    solution='Wichtig sind die drei Teile: **L4-L7 Device** (Concrete Device mit Paths, Cluster Interfaces mit Encap), **Service Graph '
             'Template** (Node N1, Redirect) und die **Device Selection Policy** (Contract/Graph/Node, je Connector BD, Cluster Interface '
             'und PBR Policy). Am Subject des Contracts hängt `vzRsSubjGraphAtt tnVnsAbsGraphName=FW-Graph`. Die PBR-Ziele brauchen die '
             'richtige MAC der Firewall-Interfaces.')

# ----------------------------------------------------------------------------
# Lab 17 - SVI auf vPC mit Secondary IP und BFD
# ----------------------------------------------------------------------------
VPC34 = mo('polUni', {}, mo('fabricInst', {}, mo('fabricProtPol', {}, mo('fabricExplicitGEp', {'name': 'vpc-103-104', 'id': '34'},
           mo('fabricNodePEp', {'id': '103'}), mo('fabricNodePEp', {'id': '104'})))))
ACC17 = access('VLAN-Pool-Core', 350, 359, 'L3Dom-Core', 'AAEP-Core', 'IPG-vPC-core', 'IntProf-Leaf103-104', 'core', 30, 30,
               'SwProf-Leaf103-104', 103, 104, l3=True, pg_cls='infraAccBndlGrp',
               pg_extra=[mo('infraRsLacpPol', {'tnLacpLagPolName': 'LACP-Active'})],
               extra_infra=[mo('lacpLagPol', {'name': 'LACP-Active', 'mode': 'active'})])
CORE17 = dict(router('core1', L103, 'eth1/30', '172.16.50.6/29', 'ospf', vlan=350, rid='10.200.255.1',
                     networks=('10.200.0.0/16',), advertise=('10.200.0.0/16',)),
              links=[[L103, 'eth1/30'], [L104, 'eth1/30']], bond='lacp-active', bfd=True)
VPCPATH = 'topology/pod-1/protpaths-103-104/pathep-[IPG-vPC-core]'
SOL17 = mo('fvTenant', {'name': 'Shop'},
           mo('ospfIfPol', {'name': 'OSPF-BFD', 'nwT': 'bcast', 'ctrl': 'bfd'}),
           contract('web-to-campus', ['icmp']),
           bd('BD-Web', 'Prod', '10.10.10.1/24', 'public', 'Core'),
           mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-campus'}))),
           mo('l3extOut', {'name': 'Core'}, mo('l3extRsEctx', {'tnFvCtxName': 'Prod'}), mo('l3extRsL3DomAtt', {'tDn': 'uni/l3dom-L3Dom-Core'}),
              mo('ospfExtP', {'areaId': '0.0.0.1'}),
              mo('l3extLNodeP', {'name': 'border'},
                 mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-103', 'rtrId': '1.1.1.103'}),
                 mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-104', 'rtrId': '1.1.1.104'}),
                 mo('l3extLIfP', {'name': 'vpc-svi'}, mo('ospfIfP', {}, mo('ospfRsIfPol', {'tnOspfIfPolName': 'OSPF-BFD'})), mo('bfdIfP', {}),
                    mo('l3extRsPathL3OutAtt', {'tDn': VPCPATH, 'ifInstT': 'ext-svi', 'encap': 'vlan-350', 'mtu': '1500'},
                       mo('l3extMember', {'side': 'A', 'addr': '172.16.50.1/29'}, mo('l3extIp', {'addr': '172.16.50.3/29'})),
                       mo('l3extMember', {'side': 'B', 'addr': '172.16.50.2/29'}, mo('l3extIp', {'addr': '172.16.50.3/29'}))))),
              mo('l3extInstP', {'name': 'Campus'}, mo('l3extSubnet', {'ip': '10.200.0.0/16'}), mo('fvRsProv', {'tnVzBrCPName': 'web-to-campus'}))))
lab(id='17-l3out-vpc-svi-bfd', title='17 L3Out: SVI auf vPC mit Secondary IP und BFD', topic='L3Out / Routing', level='Fortgeschritten',
    duration='40 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 05 und 06'], tools=['Tenant > Networking > L3Outs', 'Simulation > Externe Router', 'Traffic Inspector',
                                            'CLI: show ip ospf neighbors vrf, show bfd neighbors vrf, show ip interface brief vrf'],
    goals=['Ein L3Out auf einem vPC zu einem Router mit Port-Channel bauen', 'OSPF zu beiden Border Leafs aufbauen',
           'BFD für schnelle Ausfallerkennung aktivieren und verifizieren'],
    intro='Der Campus-Core **core1** hängt mit einem **LACP-Port-Channel** an **leaf103 eth1/30** und **leaf104 eth1/30** '
          '(vPC-Domäne 34, Policy Group **IPG-vPC-core** und L3 Domain **L3Dom-Core** mit vlan-350 bis 359 sind schon da). '
          'core1 spricht **OSPF Area 0.0.0.1** mit **BFD** in **vlan-350**, hat die Adresse **172.16.50.6/29** und MTU 1500. '
          'Hinter ihm liegt das Campusnetz **10.200.0.0/16**.\n\n'
          'Adressplan: leaf103 **172.16.50.1**, leaf104 **172.16.50.2**, gemeinsame Adresse beider Leafs **172.16.50.3** '
          '(Next Hop für die Static Routes des Cores).',
    requirements=['Ein L3Out **Core** verbindet core1 mit leaf103 und leaf104; OSPF ist zu beiden Leafs FULL.',
                  'BFD überwacht beide Nachbarschaften.',
                  'Beide Leafs tragen zusätzlich die gemeinsame Adresse 172.16.50.3.',
                  'web1 erreicht das Campusnetz per Ping, sonst nichts; der Campus sieht nur das Web-Netz, nicht das App-Netz.'],
    limits=['BFD wird als Zustand (Up/Down) simuliert, ohne Timer. OSPF vereinfacht wie in Lab 06.'],
    hints=['**Konzept:** Hängt ein Router per Port-Channel an zwei Leafs, ist das L3Out-Interface ein SVI auf dem vPC-Pfad. Jeder Leaf hat '
           'eine eigene Adresse (Side A/B); eine gemeinsame Secondary IP dient als Next Hop. BFD muss im Routing-Protokoll eingeschaltet sein.',
           '**Objekte:** OSPF Interface Policy (Interface Control BFD), L3Out mit zwei Nodes, Logical Interface Profile mit OSPF- und '
           'BFD-Interface-Profil, Pfad *Virtual Port Channel* mit Side A/B und Secondary IP, External EPG, Contract, BD-Web-Einstellungen.',
           '**Prüfschritte:** `show ip ospf neighbors vrf Shop:Prod` auf beiden Leafs: EXSTART? Dann MTU vergleichen. `show bfd neighbors vrf '
           'Shop:Prod`: leer? Dann BFD in der OSPF Interface Policy prüfen. `show ip interface brief vrf Shop:Prod`: Primary und Secondary.',
           '**Lösung:** OSPF Interface Policy OSPF-BFD (Broadcast, BFD). L3Out Core (Prod, L3Dom-Core, Area 0.0.0.1), Nodes 103/104 mit '
           'Router IDs. SVI auf protpaths-103-104/IPG-vPC-core, vlan-350, MTU 1500, Side A .1, Side B .2, Secondary .3 (jeweils /29). '
           'External EPG Campus 10.200.0.0/16, Contract nur icmp, BD-Web Advertised Externally und mit Core verknüpft.'],
    cause='Es gibt kein L3Out zum Core.',
    config=[SERVER_ACCESS, VPC34, ACC17, BGP_TREE, shop_tenant(with_contracts=True)], hosts=[WEB1, APP1], routers=[CORE17], tasks=[],
    checks=[check('OSPF FULL auf leaf103 und leaf104', 'router', name='core1', adj='FULL', nodes=[103, 104]),
            check('BFD Up zu beiden Border Leafs', 'bfd', router='core1', nodes=[103, 104]),
            check('Gemeinsame Adresse 172.16.50.3 auf beiden Seiten', 'class', cls='l3extIp', under='uni/tn-Shop/out-Core/',
                  attrs={'addr': '172.16.50.3/29'}, min=2),
            check('core1 lernt 10.10.10.0/24', 'learned', router='core1', prefix='10.10.10.0/24'),
            check('web1 → 10.200.1.10 Ping', 'traffic', src='web1', dst='10.200.1.10', proto='icmp', expect=True),
            check('Least Privilege Web → Campus: nur Ping', 'exposure', src='web1', dst='10.200.1.10', allow=['icmp'], category='security'),
            check('core1 lernt 10.10.20.0/24 nicht', 'learned', router='core1', prefix='10.10.20.0/24', expect=False, category='security'),
            check('app1 → 10.200.1.10 blockiert', 'traffic', src='app1', dst='10.200.1.10', proto='icmp', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Warum braucht man die Secondary IP 172.16.50.3?',
                'options': ['Als Next Hop, der erreichbar bleibt, wenn einer der beiden Leafs ausfällt', 'Für BFD', 'Für OSPF', 'Für LACP'],
                'answer': 0, 'explain': 'Static Routes des Cores zeigen auf .3; beide Leafs antworten darauf.'},
               {'id': 'q2', 'q': 'OSPF ist FULL, aber `show bfd neighbors` ist leer. Was fehlt?',
                'options': ['BFD ist in der OSPF Interface Policy (Interface Control) nicht aktiviert', 'Die Secondary IP', 'Der Contract',
                            'Das MTU'],
                'answer': 0, 'explain': 'BFD läuft nur, wenn ein Protokoll es anfordert – hier OSPF über die Interface Policy.'}],
    solution='`' + json.dumps(SOL17) + '`\\n\\nBei einem SVI auf einem vPC bekommt jeder Leaf seine Primary IP (Side A/B), die Secondary IP '
             'ist auf beiden aktiv. BFD läuft nur, wenn es im Protokoll (OSPF Interface Policy *BFD*) und auf dem Router aktiviert ist.')

# ----------------------------------------------------------------------------
# Lab 18 - eBGP ueber Loopbacks: Multihop, MD5, Timer und Summarization
# ----------------------------------------------------------------------------
ACC18 = access('VLAN-Pool-ISP', 300, 310, 'L3Dom-ISP', 'AAEP-ISP', 'IPG-ISP', 'IntProf-Leaf104', 'isp', 47, 47,
               'SwProf-Leaf104', 104, 104, l3=True)
PARTNER18 = dict(router('partner1', L104, 'eth1/47', '172.16.1.2/30', 'bgp', vlan=301, rid='192.168.255.1',
                        networks=('192.168.50.0/24',), advertise=('192.168.50.0/24',), static_back=('1.1.1.104/32',)))
PARTNER18['bgp'] = {'asn': '65100', 'peerAs': '65001', 'password': 'Partner#2026', 'hold': 30, 'keepalive': 10,
                    'updateSource': '192.168.255.1', 'peerAddr': '1.1.1.104'}
TEN18 = mo('fvTenant', {'name': 'Shop'},
           contract('partner-to-shop', ['icmp']),
           bd('BD-Web', 'Prod', '10.10.10.1/24', 'public', 'Partner'), bd('BD-App', 'Prod', '10.10.20.1/24', 'public', 'Partner'),
           mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'}, mo('fvRsProv', {'tnVzBrCPName': 'partner-to-shop'})),
              mo('fvAEPg', {'name': 'App'}, mo('fvRsProv', {'tnVzBrCPName': 'partner-to-shop'}))),
           mo('l3extOut', {'name': 'Partner'}, mo('l3extRsEctx', {'tnFvCtxName': 'Prod'}), mo('l3extRsL3DomAtt', {'tDn': 'uni/l3dom-L3Dom-ISP'}),
              mo('bgpExtP', {}),
              mo('l3extLNodeP', {'name': 'border'}, mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-104', 'rtrId': '1.1.1.104'}),
                 mo('l3extLIfP', {'name': 'eth47'}, mo('l3extRsPathL3OutAtt', {'tDn': path(104, 'eth1/47'), 'ifInstT': 'sub-interface',
                                                                              'encap': 'vlan-301', 'addr': '172.16.1.1/30'}))),
              mo('l3extInstP', {'name': 'PartnerNet'}, mo('l3extSubnet', {'ip': '192.168.50.0/24'}), mo('fvRsCons', {'tnVzBrCPName': 'partner-to-shop'}))))
SOL18 = mo('fvTenant', {'name': 'Shop'},
           mo('bgpCtxPol', {'name': 'Partner-Timers', 'kaIntvl': '10', 'holdIntvl': '30'}),
           mo('fvCtx', {'name': 'Prod'}, mo('fvRsBgpCtxPol', {'tnBgpCtxPolName': 'Partner-Timers'})),
           mo('bgpRtSummPol', {'name': 'Summary-Only', 'ctrl': 'summary-only'}),
           mo('l3extOut', {'name': 'Partner'},
              mo('l3extLNodeP', {'name': 'border'},
                 mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-104', 'rtrId': '1.1.1.104'},
                    mo('ipRouteP', {'ip': '192.168.255.1/32'}, mo('ipNexthopP', {'nhAddr': '172.16.1.2'}))),
                 mo('bgpPeerP', {'addr': '192.168.255.1', 'ttl': '2', 'password': 'Partner#2026'}, mo('bgpAsP', {'asn': '65100'}))),
              mo('l3extInstP', {'name': 'PartnerNet'},
                 mo('l3extSubnet', {'ip': '10.10.0.0/16', 'scope': 'export-rtctrl'},
                    mo('l3extRsSubnetToRtSumm', {'tDn': 'uni/tn-Shop/bgprtsum-Summary-Only'})))))
lab(id='18-ebgp-loopback-md5-summary', title='18 eBGP über Loopbacks: Multihop, MD5, Timer und Summarization', topic='L3Out / BGP',
    level='Fortgeschritten', duration='40 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 09'], tools=['Tenant > Networking > L3Outs', 'Simulation > Externe Router',
                                    'CLI: show bgp ipv4 unicast neighbors vrf, show bgp ipv4 unicast summary vrf'],
    goals=['eBGP zwischen Loopbacks aufbauen', 'Eine BGP-Session mit Passwort und eigenen Timern absichern',
           'Mehrere BD-Subnetze als eine Summary ankündigen'],
    intro='Der Partner-Router **partner1** (AS 65100) hängt an **leaf104 eth1/47** (Sub-Interface vlan-301, 172.16.1.1/30 ↔ 172.16.1.2/30). '
          'Laut Partner-Vertrag läuft BGP **zwischen den Loopbacks**: partner1 nutzt **192.168.255.1** und spricht die ACI an '
          '**1.1.1.104** (Router ID von leaf104) an. Weitere Vorgaben: MD5-Passwort **Partner#2026**, Keepalive **10 s**, Hold **30 s**.\n\n'
          'L3Out **Partner**, External EPG und Contract (Partner ↔ Web/App, nur Ping) sind vorbereitet. partner1 wird nicht verändert.',
    requirements=['Die BGP-Session zu partner1 ist aufgebaut, zwischen den Loopbacks und mit dem vereinbarten Passwort.',
                  'Auf der Fabric-Seite im Routingkontext Prod sind Keepalive 10 s und Hold 30 s vorgegeben. Prüfe die lokal wirksamen Werte und die ausgehandelte Hold Time der Session.',
                  'Der Partner sieht für den Webshop genau eine Route 10.10.0.0/16, keine einzelnen BD-Subnetze.',
                  'Das Partnernetz 192.168.50.0/24 erreicht web1 per Ping, sonst nichts.'],
    limits=['BGP vereinfacht wie in Lab 09; Passwort, TTL/Multihop, Update Source und Timer werden geprüft.'],
    hints=['**Konzept:** Läuft eBGP zwischen Loopbacks, muss jede Seite die Loopback der anderen erreichen (Route), die Session muss mehr als '
           'einen Hop erlauben (Multihop/TTL), und die ACI muss ihre Loopback als Quelle nutzen. Timer und Summary sind eigene Policies.',
           '**Objekte:** Static Route im Node Profile, BGP Peer Connectivity Profile am Node Profile (nicht am Interface) mit Remote AS, '
           'TTL und Passwort, BGP Timers Policy am VRF, BGP Route Summarization Policy an einem Export-Subnetz des External EPG.',
           '**Prüfschritte:** `show bgp ipv4 unicast neighbors vrf Shop:Prod` auf leaf104: Idle (TTL), Active (Route oder Passwort)? '
           'Hold Time ausgehandelt? *Simulation > Externe Router*: Welche Präfixe lernt partner1?',
           '**Lösung:** Static Route 192.168.255.1/32 über 172.16.1.2 am Node 104. BGP Peer 192.168.255.1 am Node Profile, Remote AS 65100, '
           'TTL 2, Passwort. BGP Timers Policy (10/30) am VRF Prod. Summarization Policy *Do not advertise more specifics* an '
           '10.10.0.0/16 (Export Route Control) am External EPG PartnerNet.'],
    cause='Die Session ist auf der ACI-Seite nicht konfiguriert, die Loopback des Partners ist nicht erreichbar, es gibt keine Timer- und keine Summary-Policy.',
    config=[SERVER_ACCESS, ACC18, BGP_TREE, shop_tenant(), TEN18], hosts=[WEB1, APP1], routers=[PARTNER18], tasks=[],
    checks=[check('BGP partner1 Established', 'router', name='partner1', adj='Established'),
            check('Lokale Timer 10/30 s und ausgehandelte Hold Time 30 s', 'bgptimer', router='partner1', hold=30, aciKa=10, aciHold=30),
            check('partner1 lernt die Summary 10.10.0.0/16', 'learned', router='partner1', prefix='10.10.0.0/16'),
            check('192.168.50.10 → web1 Ping', 'traffic', src='192.168.50.10', dst='web1', proto='icmp', expect=True),
            check('partner1 lernt 10.10.10.0/24 nicht einzeln', 'learned', router='partner1', prefix='10.10.10.0/24', expect=False,
                  category='security'),
            check('partner1 lernt 10.10.20.0/24 nicht einzeln', 'learned', router='partner1', prefix='10.10.20.0/24', expect=False,
                  category='security'),
            check('Least Privilege Partner → Web: nur Ping', 'exposure', src='192.168.50.10', dst='web1', allow=['icmp'], category='security')],
    questions=[{'id': 'q1', 'q': 'Die Session bleibt in Idle, obwohl Peer-Adresse und AS stimmen. Was ist die wahrscheinlichste Ursache?',
                'options': ['TTL 1: Die Loopback ist zwei Hops entfernt (Multihop fehlt)', 'Falsches Passwort', 'Falsche Timer', 'Fehlende Summary'],
                'answer': 0, 'explain': 'Ein falsches Passwort oder eine fehlende Route zeigt sich eher als Active (TCP kommt nicht zustande).'},
               {'id': 'q2', 'q': 'Warum gehört der BGP Peer hier ans Node Profile und nicht ans Interface?',
                'options': ['Am Node Profile nutzt die ACI die Loopback (Router ID) als Quelle, am Interface die Interface-Adresse',
                            'Am Interface geht kein MD5', 'Kein Unterschied', 'Wegen der Summary'],
                'answer': 0, 'explain': 'Der Partner erwartet 1.1.1.104 als Quelle der Session.'}],
    solution='`' + json.dumps(SOL18) + '`\\n\\nTypische Fehler: TTL 1 (Session bleibt Idle), fehlende Static Route zur Partner-Loopback '
             '(Active), falsches Passwort (Active, TCP-MD5 schlägt fehl).')

# ----------------------------------------------------------------------------
# Lab 19 - EIGRP und Static Route mit IP SLA Track
# ----------------------------------------------------------------------------
ACC19 = [access('VLAN-Pool-WAN', 300, 399, 'L3Dom-WAN', 'AAEP-WAN', 'IPG-WAN', 'IntProf-Leaf103', 'wan', 48, 48,
                'SwProf-Leaf103', 103, 103, l3=True),
         access('VLAN-Pool-ISP', 300, 310, 'L3Dom-ISP', 'AAEP-ISP', 'IPG-ISP', 'IntProf-Leaf104', 'isp', 47, 47,
                'SwProf-Leaf104', 104, 104, l3=True)]
BRANCH19 = dict(router('branch1', L103, 'eth1/48', '172.16.0.2/30', 'eigrp', rid='10.50.255.1',
                       networks=('10.50.0.0/16',), advertise=('10.50.0.0/16',)), eigrp={'asn': '100', 'hello': 5, 'hold': 15})
INET19 = router('inet1', L104, 'eth1/47', '172.16.1.2/30', 'static', networks=('8.8.8.0/24', '1.1.1.0/24'), advertise=(),
                static_back=('10.10.0.0/16',))
TEN19 = mo('fvTenant', {'name': 'Shop'},
           contract('web-to-internet', ['icmp']), contract('web-to-branch', ['icmp']),
           bd('BD-Web', 'Prod', '10.10.10.1/24', 'public', 'Branch'),
           mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-internet'}),
                                               mo('fvRsCons', {'tnVzBrCPName': 'web-to-branch'}))),
           mo('l3extOut', {'name': 'Internet'}, mo('l3extRsEctx', {'tnFvCtxName': 'Prod'}), mo('l3extRsL3DomAtt', {'tDn': 'uni/l3dom-L3Dom-ISP'}),
              mo('l3extLNodeP', {'name': 'border'},
                 mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-104', 'rtrId': '1.1.1.104'},
                    mo('ipRouteP', {'ip': '0.0.0.0/0'}, mo('ipNexthopP', {'nhAddr': '172.16.1.2'}))),
                 mo('l3extLIfP', {'name': 'eth47'}, mo('l3extRsPathL3OutAtt', {'tDn': path(104, 'eth1/47'), 'ifInstT': 'l3-port', 'addr': '172.16.1.1/30'}))),
              mo('l3extInstP', {'name': 'Internet'}, mo('l3extSubnet', {'ip': '0.0.0.0/0'}), mo('fvRsProv', {'tnVzBrCPName': 'web-to-internet'}))))
SOL19 = mo('fvTenant', {'name': 'Shop'},
           mo('eigrpIfPol', {'name': 'EIGRP-Branch', 'helloIntvl': '5', 'holdIntvl': '15'}),
           mo('l3extOut', {'name': 'Branch'}, mo('l3extRsEctx', {'tnFvCtxName': 'Prod'}), mo('l3extRsL3DomAtt', {'tDn': 'uni/l3dom-L3Dom-WAN'}),
              mo('eigrpExtP', {'asn': '100'}),
              mo('l3extLNodeP', {'name': 'border'}, mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-103', 'rtrId': '1.1.1.103'}),
                 mo('l3extLIfP', {'name': 'eth48'}, mo('eigrpIfP', {}, mo('eigrpRsIfPol', {'tnEigrpIfPolName': 'EIGRP-Branch'})),
                    mo('l3extRsPathL3OutAtt', {'tDn': path(103, 'eth1/48'), 'ifInstT': 'l3-port', 'addr': '172.16.0.1/30', 'mtu': '1500'}))),
              mo('l3extInstP', {'name': 'BranchNet'}, mo('l3extSubnet', {'ip': '10.50.0.0/16'}), mo('fvRsProv', {'tnVzBrCPName': 'web-to-branch'}))),
           mo('fvIPSLAMonitoringPol', {'name': 'icmp-5s', 'slaType': 'icmp', 'slaFrequency': '5'}),
           mo('fvTrackMember', {'name': 'inet1-gw', 'dstIpAddr': '172.16.1.2', 'scopeDn': 'uni/tn-Shop/out-Internet'},
              mo('fvRsIpslaMonPol', {'tDn': 'uni/tn-Shop/ipslaMonitoringPol-icmp-5s'})),
           mo('fvTrackList', {'name': 'inet-track', 'percentageUp': '1'}, mo('fvRsOtmListMember', {'tDn': 'uni/tn-Shop/trackmember-inet1-gw'})),
           mo('l3extOut', {'name': 'Internet'}, mo('l3extLNodeP', {'name': 'border'},
              mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-104', 'rtrId': '1.1.1.104'},
                 mo('ipRouteP', {'ip': '0.0.0.0/0'}, mo('ipRsRouteTrack', {'tDn': 'uni/tn-Shop/tracklist-inet-track'}))))))
RT19 = 'uni/tn-Shop/out-Internet/lnodep-border/rsnodeL3OutAtt-[topology/pod-1/node-104]/rt-[0.0.0.0/0]'
lab(id='19-eigrp-static-track', title='19 EIGRP und Static Route mit IP SLA Track', topic='L3Out / Routing', level='Fortgeschritten',
    duration='40 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 06'], tools=['Tenant > Networking > L3Outs', 'Tenant > Policies > Protocol > IP SLA', 'Simulation > Externe Router',
                                    'CLI: show ip eigrp neighbors vrf, show track, show ip route vrf'],
    goals=['Ein L3Out mit EIGRP aufbauen', 'Eine Static Route an die Erreichbarkeit ihres Next Hops koppeln',
           'Mit show track und show ip route verifizieren'],
    intro='Zwei externe Anbindungen im VRF Prod:\n- Die Filiale **branch1** spricht **EIGRP AS 100** (Hello 5 s, Hold 15 s) über '
          '**leaf103 eth1/48** (Routed, 172.16.0.1/30 ↔ 172.16.0.2/30, MTU 1500) und hat das Netz **10.50.0.0/16**.\n'
          '- Der Internet-Router **inet1** an **leaf104 eth1/47** ist per **Static Route** angebunden (L3Out **Internet**, Default Route '
          'über 172.16.1.2 ist schon konfiguriert).\n\nAccess Policies und die Contracts web-to-branch und web-to-internet (jeweils Ping) '
          'sind vorbereitet; BD-Web ist schon mit dem L3Out Branch verknüpft.',
    requirements=['Ein L3Out **Branch** bringt EIGRP zu branch1 hoch; web1 erreicht die Filiale per Ping, sonst nichts.',
                  'Fällt inet1 aus, verschwindet die Default Route, damit die Fabric nicht in ein schwarzes Loch routet. Läuft inet1, ist sie da.',
                  'web1 erreicht das Internet weiterhin per Ping.',
                  'Die Filiale sieht das App-Netz nicht, und app1 erreicht die Filiale nicht.'],
    limits=['EIGRP vereinfacht: AS, Hello/Hold, MTU; keine Metrik-Berechnung. IP SLA: ICMP-Probe als erreichbar/nicht erreichbar.'],
    hints=['**Konzept:** Eine Static Route weiß nicht, ob ihr Next Hop lebt. Mit IP SLA prüft der Leaf das Ziel regelmäßig; eine Track List '
           'fasst Prüfungen zusammen; hängt sie an der Route, verschwindet die Route, wenn das Ziel nicht antwortet.',
           '**Objekte:** EIGRP Interface Policy (Timer), L3Out mit EIGRP-AS, Node, Routed Interface, External EPG mit Contract. '
           'IP SLA Monitoring Policy, Track Member (Ziel, Scope), Track List und an der Static Route die Track Policy.',
           '**Prüfschritte:** leaf103 `show ip eigrp neighbors vrf Shop:Prod`: keine Nachbarschaft? AS, Timer und MTU vergleichen. '
           'leaf104 `show track`, `show ip route vrf Shop:Prod`. Unter *Simulation > Externe Router* bei inet1 die IP-SLA-Antwort aussetzen, bei aktivem Link erneut prüfen und die Antwort wieder einschalten.',
           '**Lösung:** EIGRP Interface Policy (Hello 5, Hold 15). L3Out Branch (Prod, L3Dom-WAN, EIGRP AS 100), Node 103, eth1/48 '
           '172.16.0.1/30 MTU 1500, External EPG 10.50.0.0/16 mit web-to-branch (bereitstellen). IP SLA icmp alle 5 s, Track Member auf '
           '172.16.1.2 (Scope L3Out Internet), Track List, an der Route 0.0.0.0/0 die Track Policy.'],
    cause='Es gibt kein L3Out zur Filiale; die Default Route bleibt auch bei einem Ausfall von inet1 stehen.',
    config=[SERVER_ACCESS] + ACC19 + [BGP_TREE, shop_tenant(), TEN19], hosts=[WEB1, APP1], routers=[BRANCH19, INET19], tasks=[],
    checks=[check('EIGRP-Nachbarschaft zu branch1', 'router', name='branch1', adj='UP'),
            check('web1 → 10.50.1.10 Ping', 'traffic', src='web1', dst='10.50.1.10', proto='icmp', expect=True),
            check('Default Route bei ausbleibender Antwort von inet1', 'slaWithdrawal', node=104, vrf='Shop:Prod', prefix='0.0.0.0/0', router='inet1'),
            check('Default Route auf leaf104 aktiv', 'route', node=104, vrf='Shop:Prod', prefix='0.0.0.0/0', proto='static'),
            check('web1 → 8.8.8.8 Ping', 'traffic', src='web1', dst='8.8.8.8', proto='icmp', expect=True),
            check('Least Privilege Web → Filiale: nur Ping', 'exposure', src='web1', dst='10.50.1.10', allow=['icmp'], category='security'),
            check('branch1 lernt 10.10.20.0/24 nicht', 'learned', router='branch1', prefix='10.10.20.0/24', expect=False, category='security'),
            check('app1 → 10.50.1.10 blockiert', 'traffic', src='app1', dst='10.50.1.10', proto='icmp', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Was passiert ohne Track, wenn inet1 ausfällt, der Link zum Leaf aber oben bleibt?',
                'options': ['Die Default Route bleibt, der Verkehr läuft ins Leere (Blackhole)', 'Die Route verschwindet automatisch',
                            'Die ACI nimmt den Weg über die Filiale', 'Nichts, Static Routes prüfen den Next Hop selbst'],
                'answer': 0, 'explain': 'Eine Static Route ist aktiv, solange das Interface oben ist – genau das behebt IP SLA Tracking.'},
               {'id': 'q2', 'q': 'Die EIGRP-Nachbarschaft kommt nicht hoch, die AS stimmt. Was prüfst du als Nächstes?',
                'options': ['Hello/Hold-Timer und MTU', 'Den Contract', 'Die Track List', 'Die Router ID'],
                'answer': 0, 'explain': 'Abweichende Timer oder MTU verhindern die Nachbarschaft; der Contract betrifft nur den Datenverkehr.'}],
    solution='`' + json.dumps(SOL19) + '`\\n\\nIP SLA (fvIPSLAMonitoringPol) → Track Member (Ziel-IP, Scope) → Track List (Schwellwert) → '
             '`ipRsRouteTrack` an der Static Route. Ohne Antwort vom Ziel nimmt die ACI die Route aus der Routing-Tabelle.')

# ----------------------------------------------------------------------------
# Lab 20 - Floating SVI fuer einen virtuellen Router
# ----------------------------------------------------------------------------
VR20 = router('vrtr1', L101, 'eth1/9', '172.16.10.30/24', 'ospf', vlan=150, area='0.0.0.2', rid='10.77.255.1',
              networks=('10.77.0.0/16',), advertise=('10.77.0.0/16',))
TEN20 = mo('fvTenant', {'name': 'Shop'},
           contract('web-to-vnf', ['icmp']),
           bd('BD-Web', 'Prod', '10.10.10.1/24', 'public', 'VNF'),
           mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-vnf'}))))
SOL20 = mo('fvTenant', {'name': 'Shop'},
           mo('l3extOut', {'name': 'VNF'}, mo('l3extRsEctx', {'tnFvCtxName': 'Prod'}), mo('l3extRsL3DomAtt', {'tDn': 'uni/l3dom-L3Dom-WAN'}),
              mo('ospfExtP', {'areaId': '0.0.0.2'}),
              mo('l3extLNodeP', {'name': 'anchor'}, mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-103', 'rtrId': '1.1.1.103'}),
                 mo('l3extLIfP', {'name': 'floating'}, mo('ospfIfP', {}),
                    mo('l3extVirtualLIfP', {'nodeDn': 'topology/pod-1/node-103', 'encap': 'vlan-150', 'addr': '172.16.10.11/24', 'mtu': '1500'},
                       mo('l3extRsDynPathAtt', {'tDn': 'uni/phys-PhysDom-Server', 'floatingAddr': '172.16.10.100/24'})))),
              mo('l3extInstP', {'name': 'VNF-Net'}, mo('l3extSubnet', {'ip': '10.77.0.0/16'}), mo('fvRsProv', {'tnVzBrCPName': 'web-to-vnf'}))))
lab(id='20-floating-svi', title='20 Floating SVI für einen virtuellen Router', topic='L3Out / Routing', level='Fortgeschritten',
    duration='30 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 17'], tools=['Tenant > Networking > L3Outs', 'Simulation > Externe Router', 'CLI: show ip ospf neighbors vrf'],
    goals=['Verstehen, wofür Floating SVI gedacht ist (virtuelle Router/Firewalls, die zwischen Leafs wandern)',
           'Anchor Node, Primary IP und Floating IP richtig vergeben'],
    intro='Der virtuelle Router **vrtr1** (eine VM) läuft gerade auf einem Host an **leaf101 eth1/9** und kann jederzeit auf einen anderen '
          'Server wandern. Er spricht **OSPF Area 0.0.0.2** in **vlan-150** (172.16.10.30/24, MTU 1500) und hat das Netz **10.77.0.0/16**.\n\n'
          'Adressplan: leaf103 ist der Leaf, auf dem das Routing läuft (172.16.10.11/24). Auf jedem anderen Leaf mit der Domain '
          '**PhysDom-Server** soll die ACI unter **172.16.10.100/24** erreichbar sein. Der Contract web-to-vnf (Ping) ist vorbereitet.',
    requirements=['Ein L3Out **VNF** baut OSPF zu vrtr1 auf, gleich an welchem Leaf mit PhysDom-Server die VM gerade läuft.',
                  'Es wird nicht auf jedem Leaf ein eigenes Interface gebaut.',
                  'web1 erreicht 10.77.0.0/16 per Ping, sonst nichts.',
                  'vrtr1 lernt nur das Web-Netz, nicht das App-Netz.'],
    limits=['Die Wanderung der VM wird über den Anschluss des simulierten Routers abgebildet; vMotion selbst wird nicht simuliert.'],
    hints=['**Konzept:** Für Router, die wandern, gibt es ein Interface, das an einem Leaf verankert ist und auf den anderen Leafs '
           'automatisch mit einer gemeinsamen Adresse auftaucht – sobald dort ein Port der passenden Domain das VLAN braucht.',
           '**Objekte:** L3Out mit OSPF-Area, Node Profile mit dem Anker-Leaf, Logical Interface Profile mit OSPF Interface Profile, '
           'darin das Floating-Interface mit Anchor, Encap, Adresse und einem Path Attribute (Domain, zweite Adresse). External EPG mit Contract.',
           '**Prüfschritte:** leaf103 `show ip ospf neighbors vrf Shop:Prod`. Hängt vrtr1 an leaf101, braucht leaf101 eine Adresse im '
           'Transfernetz – woher kommt sie? *Simulation > Externe Router*: Was lernt vrtr1?',
           '**Lösung:** L3Out VNF (Prod, L3Dom-WAN, OSPF Area 0.0.0.2), Node 103 (Router ID), Floating SVI: Anchor 103, vlan-150, '
           '172.16.10.11/24, MTU 1500, Path Attribute PhysDom-Server mit Floating IP 172.16.10.100/24. External EPG 10.77.0.0/16 mit '
           'web-to-vnf (bereitstellen). BD-Web ist schon public und mit VNF verknüpft.'],
    cause='Es gibt kein L3Out zum virtuellen Router.',
    config=[SERVER_ACCESS, ACC19[0], BGP_TREE, shop_tenant(), TEN20], hosts=[WEB1, APP1], routers=[VR20], tasks=[],
    checks=[check('OSPF FULL zwischen vrtr1 und leaf103', 'router', name='vrtr1', adj='FULL', nodes=[103]),
            check('Andere Leafs antworten unter 172.16.10.100/24', 'class', cls='l3extRsDynPathAtt', under='uni/tn-Shop/out-VNF/',
                  attrs={'floatingAddr': '172.16.10.100/24'}),
            check('vrtr1 lernt 10.10.10.0/24', 'learned', router='vrtr1', prefix='10.10.10.0/24'),
            check('web1 → 10.77.1.1 Ping', 'traffic', src='web1', dst='10.77.1.1', proto='icmp', expect=True),
            check('Least Privilege Web → VNF-Netz: nur Ping', 'exposure', src='web1', dst='10.77.1.1', allow=['icmp'], category='security'),
            check('vrtr1 lernt 10.10.20.0/24 nicht', 'learned', router='vrtr1', prefix='10.10.20.0/24', expect=False, category='security'),
            check('app1 → 10.77.1.1 blockiert', 'traffic', src='app1', dst='10.77.1.1', proto='icmp', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Warum braucht man neben der Anchor-Adresse eine Floating IP?',
                'options': ['Damit der Router an einem Nicht-Anchor-Leaf eine Adresse der ACI im Transfernetz erreicht',
                            'Für BFD', 'Als Router ID', 'Für den Contract'],
                'answer': 0, 'explain': 'Die Floating IP wird nur auf den Leafs aktiv, an denen der Router gerade hängt.'},
               {'id': 'q2', 'q': 'Wo läuft bei Floating SVI das Routing-Protokoll?',
                'options': ['Auf dem Anchor Node', 'Auf jedem Leaf mit der Domain', 'Auf den Spines', 'Auf dem APIC'],
                'answer': 0, 'explain': 'Die anderen Leafs leiten nur weiter; die Nachbarschaft hat der Router zum Anchor.'}],
    solution='`' + json.dumps(SOL20) + '`')

# ----------------------------------------------------------------------------
# Lab 21 - AAA mit TACACS+, Login-Domain und RBAC
# ----------------------------------------------------------------------------
ISE21 = {'name': 'ise1', 'ip': '192.168.10.40', 'type': 'tacacs', 'key': 'Tac#Key2026', 'down': False,
         'users': [{'name': 'netadmin', 'pwd': 'Net#2026', 'avpair': 'shell:domains=all/admin/'},
                   {'name': 'shopops', 'pwd': 'Shop#2026', 'avpair': 'shell:domains=Shop-Dom/tenant-admin/'},
                   {'name': 'guest', 'pwd': 'Guest#2026', 'avpair': ''}]}
SOL21 = [['uni/userext', mo('aaaUserEp', {},
            mo('aaaTacacsPlusEp', {}, mo('aaaTacacsPlusProvider', {'name': '192.168.10.40', 'key': 'Tac#Key2026'},
                                         mo('aaaRsSecProvToEpg', {'tDn': 'uni/tn-mgmt/mgmtp-default/oob-default'})),
                 mo('aaaTacacsPlusProviderGroup', {'name': 'ISE-TACACS'}, mo('aaaProviderRef', {'name': '192.168.10.40', 'order': '1'}))),
            mo('aaaLoginDomain', {'name': 'ISE'}, mo('aaaDomainAuth', {'realm': 'tacacs', 'providerGroup': 'ISE-TACACS'})),
            mo('aaaDomain', {'name': 'Shop-Dom'}),
            mo('aaaUser', {'name': 'shopro', 'pwd': 'Read#2026'}, mo('aaaUserDomain', {'name': 'Shop-Dom'}, mo('aaaUserRole', {'name': 'tenant-admin', 'privType': 'readPriv'}))))],
         ['uni/tn-Shop', mo('fvTenant', {}, mo('aaaDomainRef', {'name': 'Shop-Dom'}))]]
lab(id='21-aaa-tacacs-rbac', title='21 AAA: TACACS+, Login-Domain und RBAC', topic='Security', level='Fortgeschritten', duration='35 min',
    fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 10'], tools=['Admin > AAA', 'Simulation > AAA-Server', 'Login-Protokoll', 'REST: POST /api/aaaLogin.json'],
    goals=['Externe Anmeldung über TACACS+ einrichten', 'Rechte über das Cisco AV-Pair und Security Domains vergeben',
           'Rechte so knapp wie möglich halten (Least Privilege)'],
    intro='Die Admins melden sich künftig über **ISE** (TACACS+) an: Server **192.168.10.40**, Shared Key **Tac#Key2026**, erreichbar über '
          'das Out-of-Band-Netz. Auf dem ISE sind die Benutzer schon angelegt:\n'
          '- **netadmin** / Net#2026 – AV-Pair `shell:domains=all/admin/`\n'
          '- **shopops** / Shop#2026 – AV-Pair `shell:domains=Shop-Dom/tenant-admin/`\n'
          '- **guest** / Guest#2026 – ohne AV-Pair\n\n'
          'Die Anmeldung über ISE läuft über die Anmelde-Domain **ISE** (auf der Login-Seite wählbar, per REST `apic#ISE\\\\<Benutzer>`). '
          'Die lokale Anmeldung (admin) bleibt Standard.',
    requirements=['netadmin meldet sich über ISE an und hat volle Admin-Rechte.',
                  'shopops darf den Tenant Shop ändern – und sonst nichts: keine Access Policies, keine anderen Tenants.',
                  'Ein Benutzer ohne AV-Pair kommt nicht hinein.',
                  'Zusätzlich gibt es einen lokalen Benutzer **shopro** (Passwort Read#2026), der den Tenant Shop nur lesen darf.'],
    limits=['TACACS+ wird simuliert: Erreichbarkeit, Shared Key, Benutzer und AV-Pair. Accounting und Command Authorization fehlen.',
            'Die Rechteprüfung kennt Rollen (admin, tenant-admin …) mit Lese-/Schreibrecht und Security Domains; feinere RBAC-Regeln fehlen.'],
    hints=['**Konzept:** Externe Anmeldung braucht drei Teile: den Server (Provider), eine Gruppe, die ihn nutzt, und eine Anmelde-Domain, '
           'die auf diese Gruppe zeigt. Welche Rechte jemand bekommt, sagt das AV-Pair: Security Domain / Rolle.',
           '**Objekte:** *Admin > AAA*: TACACS+ Provider (mit Management EPG Out-of-Band), Provider Group, Login Domain. '
           '*Security*: Security Domains und deren Zuordnung zum Tenant. *Local Users* mit Domain und Rolle.',
           '**Prüfschritte:** Als netadmin, shopops und guest anmelden und das *Login-Protokoll* lesen: Lag es an Server, Key, Benutzer oder AV-Pair? '
           'Darf shopops nichts im Tenant Shop, fehlt die Verbindung zwischen der Security Domain aus dem AV-Pair und dem Tenant.',
           '**Lösung:** Provider 192.168.10.40 mit Key und OOB, Provider Group (z. B. ISE-TACACS), Login Domain ISE mit Realm TACACS+. '
           'Security Domain Shop-Dom anlegen und dem Tenant Shop zuordnen. Lokaler Benutzer shopro mit Domain Shop-Dom, Rolle tenant-admin, '
           'nur **Read**.'],
    cause='Es gibt weder TACACS+-Provider noch Login-Domain noch Security Domain; shopro existiert nicht.',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True)], hosts=[WEB1, APP1], aaa=[ISE21], tasks=[],
    checks=[check('netadmin meldet sich über ISE als admin an', 'login', user='apic#ISE\\netadmin', pwd='Net#2026', role='admin'),
            check('shopops darf den Tenant Shop ändern', 'rbac', user='apic#ISE\\shopops', pwd='Shop#2026', dn='uni/tn-Shop/BD-BD-Web'),
            check('shopro kann sich anmelden', 'login', user='shopro', pwd='Read#2026'),
            check('guest ohne AV-Pair wird abgewiesen', 'login', user='apic#ISE\\guest', pwd='Guest#2026', expect=False, category='security'),
            check('shopops darf keine Access Policies ändern', 'rbac', user='apic#ISE\\shopops', pwd='Shop#2026',
                  dn='uni/infra/attentp-AAEP-Server', expect=False, category='security'),
            check('shopops darf den Tenant common nicht ändern', 'rbac', user='apic#ISE\\shopops', pwd='Shop#2026',
                  dn='uni/tn-common/BD-default', expect=False, category='security'),
            check('shopro darf Shop nur lesen', 'rbac', user='shopro', pwd='Read#2026', dn='uni/tn-Shop/BD-BD-Web', expect=False, category='security'),
            check('shopro darf außerhalb von Shop nichts ändern', 'rbac', user='shopro', pwd='Read#2026', dn='uni/infra/attentp-AAEP-Server',
                  expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'shopops meldet sich an, sieht aber im Tenant Shop nichts. Was fehlt am wahrscheinlichsten?',
                'options': ['Die Security Domain Shop-Dom ist dem Tenant Shop nicht zugeordnet', 'Der Shared Key', 'Die Login Domain',
                            'Ein Contract'],
                'answer': 0, 'explain': 'Anmeldung klappt, also stimmen Server und Key. Die Rechte gelten nur für Objekte in derselben Security Domain.'},
               {'id': 'q2', 'q': 'Warum bekommt guest ohne AV-Pair keinen Zugang statt Leserechten?',
                'options': ['Ohne AV-Pair gibt es keine Rolle; der APIC weist die Anmeldung ab (es sei denn, man erlaubt Fallback-Rechte)',
                            'Weil guest ein reservierter Name ist', 'Weil der Key falsch ist', 'Er bekommt Leserechte'],
                'answer': 0, 'explain': 'Least Privilege: Wer keine Rolle zugewiesen bekommt, kommt nicht hinein.'},
               {'id': 'q3', 'q': 'ISE ist nicht erreichbar. Wie meldet sich der Admin noch an?',
                'options': ['Lokal (Default-Domain bleibt lokal) bzw. über die Fallback-Domain', 'Gar nicht', 'Mit dem Shared Key',
                            'Über SNMP'],
                'answer': 0, 'explain': 'Deshalb bleibt die lokale Anmeldung Standard – sonst sperrt man sich bei einem AAA-Ausfall aus.'}],
    solution='Provider `aaaTacacsPlusProvider name=192.168.10.40` mit `key` und `aaaRsSecProvToEpg` auf oob-default, Provider Group '
             '`aaaTacacsPlusProviderGroup ISE-TACACS` mit `aaaProviderRef`, Login Domain `aaaLoginDomain ISE` mit `aaaDomainAuth realm=tacacs '
             'providerGroup=ISE-TACACS`. Security Domain `aaaDomain Shop-Dom`, am Tenant `aaaDomainRef name=Shop-Dom`. Lokaler Benutzer mit '
             '`aaaUserDomain Shop-Dom` und `aaaUserRole tenant-admin privType=readPriv`.')

# ----------------------------------------------------------------------------
# Lab 22 - In-Band-Management
# ----------------------------------------------------------------------------
INBACC22 = mo('polUni', {},
              mo('infraInfra', {},
                 mo('fvnsVlanInstP', {'name': 'VLAN-Pool-INB', 'allocMode': 'static'}, mo('fvnsEncapBlk', {'from': 'vlan-90', 'to': 'vlan-90'})),
                 mo('infraAttEntityP', {'name': 'AAEP-APIC'}, mo('infraRsDomP', {'tDn': 'uni/phys-PhysDom-INB'})),
                 mo('infraFuncP', {}, mo('infraAccPortGrp', {'name': 'IPG-APIC'}, mo('infraRsAttEntP', {'tDn': 'uni/infra/attentp-AAEP-APIC'}))),
                 mo('infraAccPortP', {'name': 'IntProf-Leaf101-102'}, mo('infraHPortS', {'name': 'APIC-Ports', 'type': 'range'},
                    mo('infraPortBlk', {'name': 'block2', 'fromPort': '48', 'toPort': '48'}),
                    mo('infraRsAccBaseGrp', {'tDn': 'uni/infra/funcprof/accportgrp-IPG-APIC'})))),
              mo('physDomP', {'name': 'PhysDom-INB'}, mo('infraRsVlanNs', {'tDn': 'uni/infra/vlanns-[VLAN-Pool-INB]-static'})))
INB22 = mo('fvTenant', {'name': 'mgmt'},
           mo('fvBD', {'name': 'inb'}, mo('fvSubnet', {'ip': '10.90.0.1/24'})),
           mo('mgmtMgmtP', {'name': 'default'}, mo('mgmtInB', {'name': 'default', 'encap': 'vlan-90'}, mo('mgmtRsMgmtBD', {'tnFvBDName': 'inb'}),
              *[mo('mgmtRsInBStNode', {'tDn': 'topology/pod-1/node-%d' % n, 'addr': '10.90.0.%d/24' % (10 if n == 1 else n), 'gw': '10.90.0.1'})
                for n in (1, 101, 102)])))
lab(id='22-inband-management', title='22 In-Band-Management', topic='Fabric-Betrieb', level='Fortgeschritten', duration='35 min',
    fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 10 und 21'], tools=['Tenants > mgmt', 'Fabric > Access Policies', 'Admin > AAA', 'CLI: show controller, show vlan extended'],
    goals=['In-Band-Management mit eigenem VLAN, BD und In-Band EPG einrichten', 'Verstehen, warum die APIC-Ports eine Access Policy brauchen',
           'Einen AAA-Server über In-Band ansprechen'],
    intro='Das Management soll zusätzlich **In-Band** über die Fabric laufen: Netz **10.90.0.0/24**, Gateway **10.90.0.1** (BD **inb** im '
          'Tenant mgmt), **vlan-90**. Adressen: apic1 **10.90.0.10**, leaf101 **10.90.0.101**, leaf102 **10.90.0.102**. Der APIC hängt an '
          '**leaf101 eth1/48** und **leaf102 eth1/48**.\n\n'
          'Anschließend soll der RADIUS-Server **192.168.20.41** (Key **Rad#2026**) über das In-Band-Netz erreicht werden, Anmelde-Domain '
          '**RAD**. Benutzer dort: **opsuser** / Ops#2026 mit AV-Pair `shell:domains=all/read-all/`.',
    requirements=['apic1, leaf101 und leaf102 sind In-Band mit den Adressen aus dem Plan erreichbar; es gibt keine Konfigurationsfehler im Tenant mgmt.',
                  'vlan-90 darf nur auf die Ports zum APIC (eth1/48), nicht auf die Server-Ports.',
                  'opsuser meldet sich über RADIUS an, erreicht über In-Band, und darf nur lesen.'],
    limits=['In-Band wird über die Zuordnung von Knoten, Adressen, VLAN und APIC-Ports simuliert; In-Band-Contracts und -Routing nach außen fehlen.'],
    hints=['**Konzept:** Das In-Band-VLAN läuft über die Fabric bis zu den APIC-Ports. Diese Ports brauchen deshalb – wie Server-Ports – eine '
           'Access-Kette mit Domain und VLAN Pool. Der In-Band EPG verbindet VLAN, BD und Knotenadressen.',
           '**Objekte:** VLAN Pool, Physical Domain, AAEP, Policy Group und ein eigener Port-Selector für eth1/48. Im Tenant mgmt: Subnetz am BD '
           'inb, In-Band Management EPG mit Adressen. RADIUS Provider mit Management EPG In-Band, Provider Group, Login Domain.',
           '**Prüfschritte:** Operational-Tab des In-Band EPG und Faults im Tenant mgmt (S0211). `show controller`, auf leaf101 '
           '`show vlan extended`: Auf welchen Ports liegt vlan-90? Login-Protokoll für opsuser.',
           '**Lösung:** VLAN-Pool-INB (vlan-90), PhysDom-INB, AAEP-APIC, IPG-APIC und Selector APIC-Ports nur für 1/48. BD inb 10.90.0.1/24, '
           'In-Band EPG default (vlan-90, BD inb, Adressen für Node 1, 101, 102). RADIUS Provider 192.168.20.41 mit Key und In-Band (default), '
           'Provider Group RAD, Login Domain RAD.'],
    cause='Es gibt keine In-Band-Konfiguration; die APIC-Ports haben keine Access Policy für vlan-90.',
    config=[SERVER_ACCESS], hosts=[WEB1],
    aaa=[{'name': 'radius1', 'ip': '192.168.20.41', 'type': 'radius', 'key': 'Rad#2026', 'down': False,
          'users': [{'name': 'opsuser', 'pwd': 'Ops#2026', 'avpair': 'shell:domains=all/read-all/'}]}], tasks=[],
    checks=[check('In-Band aktiv auf apic1, leaf101 und leaf102', 'inb', nodes=[1, 101, 102],
                  addresses={'1': '10.90.0.10/24', '101': '10.90.0.101/24', '102': '10.90.0.102/24'}),
            check('Keine In-Band-Faults im Tenant mgmt', 'nofaults', under='uni/tn-mgmt', code='S0211'),
            check('opsuser meldet sich über RADIUS an', 'login', user='apic#RAD\\opsuser', pwd='Ops#2026', role='read-all'),
            check('RADIUS wird über In-Band erreicht', 'radiusInband', ip='192.168.20.41'),
            check('opsuser darf nichts ändern', 'rbac', user='apic#RAD\\opsuser', pwd='Ops#2026', dn='uni/tn-common/BD-default', expect=False,
                  category='security'),
            check('vlan-90 kommt nicht auf die Server-Ports', 'blockedAccessVlan', vlan=90, nodes=[101, 102],
                  ports=['eth1/%d' % i for i in range(1, 11)], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum braucht der Port zum APIC eine Access Policy, obwohl der APIC kein Server ist?',
                'options': ['Das In-Band-VLAN wird wie jedes andere VLAN auf einem Access-Port gegen Domain und Pool geprüft',
                            'Braucht er nicht', 'Wegen LLDP', 'Wegen der Discovery'],
                'answer': 0, 'explain': 'Ohne die Kette darf vlan-90 nicht auf eth1/48 – Fault S0211 am In-Band EPG.'},
               {'id': 'q2', 'q': 'Was ist der Vorteil von In-Band gegenüber OOB, was der Nachteil?',
                'options': ['In-Band braucht kein eigenes Management-Netz, hängt aber an der Fabric – fällt sie aus, ist auch das Management weg',
                            'In-Band ist immer sicherer', 'OOB geht nur mit RADIUS', 'Kein Unterschied'],
                'answer': 0, 'explain': 'Deshalb betreiben viele beides: OOB als Rückfallweg.'}],
    solution='Access: `' + json.dumps(INBACC22) + '`\\n\\nIn-Band: `' + json.dumps(INB22) + '`\\n\\nRADIUS-Provider mit `aaaRsSecProvToEpg '
             'tDn=uni/tn-mgmt/mgmtp-default/inb-default`.')

# ----------------------------------------------------------------------------
# Lab 23 - Endpoint Security Groups und uSeg EPGs
# ----------------------------------------------------------------------------
INF23 = host('web-inf', '00:50:56:10:10:66', '10.10.10.66/24', '10.10.10.1', 110, [[L101, 'eth1/3']], descr='kompromittierter Webserver')
SOL23 = mo('fvTenant', {'name': 'Shop'},
           filt('tcp-8080', {'name': 'tcp-8080', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '8080', 'dToPort': '8080'}),
           contract('frontend-to-backend', ['tcp-8080']),
           mo('fvAp', {'name': 'Webshop'},
              mo('fvAEPg', {'name': 'Web'}, mo('fvRsPathAtt', {'tDn': path(101, 'eth1/3'), 'encap': 'vlan-110'})),
              mo('fvAEPg', {'name': 'Quarantine', 'isAttrBasedEPg': 'yes'}, mo('fvRsBd', {'tnFvBDName': 'BD-Web'}),
                 mo('fvRsDomAtt', {'tDn': 'uni/phys-PhysDom-Server'}), mo('fvCrtrn', {}, mo('fvIpAttr', {'name': 'infected', 'ip': '10.10.10.66'}))),
              mo('fvESg', {'name': 'Frontend'}, mo('fvRsScope', {'tnFvCtxName': 'Prod'}),
                 mo('fvEPgSelector', {'matchEpgDn': 'uni/tn-Shop/ap-Webshop/epg-Web'}), mo('fvRsCons', {'tnVzBrCPName': 'frontend-to-backend'})),
              mo('fvESg', {'name': 'Backend'}, mo('fvRsScope', {'tnFvCtxName': 'Prod'}),
                 mo('fvEPgSelector', {'matchEpgDn': 'uni/tn-Shop/ap-Webshop/epg-App'}), mo('fvRsProv', {'tnVzBrCPName': 'frontend-to-backend'}))))
lab(id='23-esg-useg', title='23 Endpoint Security Groups und uSeg EPGs', topic='Policy / Segmentierung', level='Fortgeschritten',
    duration='35 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 32 und 38'], tools=['Tenant Shop > Application Profiles', 'Traffic Inspector', 'Operations > Policy-Matrix',
                                            'CLI: show zoning-rule, show endpoint'],
    goals=['Policy mit Endpoint Security Groups statt EPG-Contracts aufbauen', 'Einen einzelnen Host isolieren, ohne ihn umzukonfigurieren',
           'Verstehen, welche Contracts nach der ESG-Zuordnung noch gelten'],
    intro='Das Security-Team stellt auf **Endpoint Security Groups** um: Die Policy zwischen Web und App soll nicht mehr an den EPGs hängen, '
          'sondern an ESGs im VRF Prod.\n\nGleichzeitig ist der Webserver **web-inf** (10.10.10.66, leaf101 eth1/3, VLAN 110) kompromittiert. '
          'Er soll für die Forensik am Netz bleiben, aber sofort isoliert werden – ohne ihn oder seine Verkabelung zu ändern. web-inf ist '
          'noch nicht an die ACI angebunden.\n\nZwischen Web und App gibt es noch keinen Contract.',
    requirements=['web1 erreicht app1 auf TCP 8080 – über ESGs, nicht über EPG-Contracts.',
                  'Von Web zu App ist sonst nichts erlaubt, App baut keine Verbindungen zu Web auf.',
                  'web-inf ist in der ACI gelernt, und zwar in einer eigenen uSeg EPG **Quarantine**.',
                  'web-inf erreicht weder App noch die anderen Webserver.'],
    limits=['uSeg-Attribute: IP und MAC. VM-Attribute (Name, Tag) gibt es nur mit VMM, hier nicht.',
            'ESG-Selektoren: EPG Selector und IP Subnet Selector; Tag Selector fehlt.'],
    hints=['**Konzept:** Eine ESG gruppiert Endpoints quer über EPGs; die Policy hängt dann an der ESG. Ein einzelner Host lässt sich mit einer '
           'uSeg EPG anhand seiner IP oder MAC aus seiner EPG herausnehmen, ohne Port oder VLAN zu ändern.',
           '**Objekte:** Static Port für web-inf an der EPG Web, uSeg EPG im selben BD mit Attribut, Filter und Contract, zwei ESGs im VRF Prod '
           'mit Selektoren. Contracts zwischen ESG und EPG gibt es nicht.',
           '**Prüfschritte:** Traffic Inspector web1 → app1: Der Schritt *Klassifizierung* zeigt EPG → ESG. web-inf → web1: In welcher EPG '
           'steht web-inf? Policy-Matrix für VRF Prod: Welche Paare dürfen was?',
           '**Lösung:** Static Port leaf101 eth1/3 vlan-110 an Web. uSeg EPG Quarantine (BD-Web, PhysDom-Server, IP-Attribut 10.10.10.66). '
           'Filter tcp/8080, Contract (z. B. frontend-to-backend): ESG Frontend (EPG Selector Web) konsumiert, ESG Backend (EPG Selector App) '
           'stellt bereit. Quarantine bekommt keinen Contract.'],
    cause='Es gibt keine ESGs und keinen Contract; web-inf ist an keine EPG gebunden.',
    config=[SERVER_ACCESS, shop_tenant()], hosts=[WEB1, APP1, INF23], tasks=[],
    checks=[check('web1 → app1 TCP 8080 über ESGs', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True, via='ESG'),
            check('web-inf ist in der uSeg EPG Quarantine gelernt', 'endpoint', host='web-inf', epg='uni/tn-Shop/ap-Webshop/epg-Quarantine'),
            check('Least Privilege Web → App: nur TCP 8080', 'exposure', src='web1', dst='app1', allow=['tcp/8080'], category='security'),
            check('App baut keine Verbindungen zu Web auf', 'exposure', src='app1', dst='web1', allow=[], category='security'),
            check('web-inf erreicht app1 nicht', 'traffic', src='web-inf', dst='app1', proto='tcp', port=8080, expect=False,
                  reason='POLICY_', category='security'),
            check('web-inf erreicht web1 nicht', 'traffic', src='web-inf', dst='web1', proto='icmp', expect=False,
                  reason='POLICY_', category='security'),
            check('web-inf hat keinen offenen Dienst zu app1', 'exposure', src='web-inf', dst='app1', allow=[], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum reicht es nicht, den Port von web-inf einfach abzuschalten?',
                'options': ['Dann ist der Host für die Forensik weg; die uSeg EPG isoliert ihn, ohne ihn vom Netz zu nehmen',
                            'Abschalten geht in der ACI nicht', 'Weil dann auch web1 ausfällt', 'Das reicht'],
                'answer': 0, 'explain': 'Die Anforderung verlangt, dass web-inf gelernt bleibt – also isolieren statt trennen.'},
               {'id': 'q2', 'q': 'Ein Contract zwischen der EPG Web und der ESG Backend – geht das?',
                'options': ['Nein, Contracts gibt es nur zwischen ESGs oder nur zwischen EPGs', 'Ja, wenn der Scope global ist',
                            'Ja, immer', 'Nur mit vzAny'],
                'answer': 0, 'explain': 'Der Traffic Inspector meldet dann POLICY_ESG_EPG_MIX.'}],
    solution='`' + json.dumps(SOL23) + '`')

# ----------------------------------------------------------------------------
# Lab 24 - Firmware-Upgrade mit Upgrade Groups
# ----------------------------------------------------------------------------
VPC24 = mo('fabricProtPol', {'pairT': 'explicit'}, mo('fabricExplicitGEp', {'name': 'vpc-101-102', 'id': '12'},
                                                      mo('fabricNodePEp', {'id': '101'}), mo('fabricNodePEp', {'id': '102'})),
           mo('fabricExplicitGEp', {'name': 'vpc-103-104', 'id': '34'}, mo('fabricNodePEp', {'id': '103'}), mo('fabricNodePEp', {'id': '104'})))
FW24_DL = mo('firmwareRepoP', {}, mo('firmwareOSource', {'name': 'apic-6.0.6c', 'proto': 'scp', 'url': '192.168.10.50:/images/aci-apic-dk9.6.0.6c.iso',
                                                          'user': 'backup', 'password': 'Backup123!'}),
              mo('firmwareOSource', {'name': 'n9000-16.0.6c', 'proto': 'http', 'url': 'http://192.168.10.50/images/aci-n9000-dk9.16.0.6c.bin'}))


def upg_group(name, nodes, now):
    return mo('fabricInst', {}, mo('maintMaintP', {'name': name, 'version': 'n9000-16.0(6c)', 'adminSt': 'triggered' if now else 'untriggered'}),
              mo('maintMaintGrp', {'name': name}, mo('maintRsMgrpp', {'tnMaintMaintPName': name}),
                 *[mo('fabricNodeBlk', {'name': 'blk%d' % n, 'from_': str(n), 'to_': str(n)}) for n in nodes]))


lab(id='24-firmware-upgrade', title='24 Firmware-Upgrade mit Upgrade Groups', topic='Fabric-Betrieb', level='Fortgeschritten', duration='35 min',
    fabric='discovered', settings={'upgradeSeconds': 30}, kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 05'], tools=['Admin > Firmware', 'Simulation > Fileserver', 'CLI: show firmware upgrade status, show version'],
   
    goals=['Firmware-Images ins Repository des APIC laden', 'Das Upgrade in der richtigen Reihenfolge fahren: erst der APIC, dann die Switches',
           'Upgrade Groups so bilden, dass nie beide vPC-Peers oder beide Spines gleichzeitig neu laden'],
    intro='Die Fabric läuft mit **6.0(5h)** (APIC) bzw. **16.0(5h)** (Switches). Ziel ist **6.0(6c) / 16.0(6c)**. Die Images liegen auf dem '
          'Fileserver **192.168.10.50** (SCP, Benutzer backup / Backup123!, oder HTTP) unter `/images`.\n\n'
          'leaf101/102 und leaf103/104 sind **vPC-Paare**. Ein Reload dauert im Simulator 30 Sekunden '
          '(einstellbar unter Simulation > Einstellungen).',
    config=[SERVER_ACCESS, mo('polUni', {}, mo('fabricInst', {}, VPC24)), shop_tenant(with_contracts=True)], hosts=[WEB1, APP1],
    requirements=['APIC auf 6.0(6c), alle Switches auf 16.0(6c).', 'Der Webshop bleibt während des Upgrades erreichbar: Nie laden beide Switches eines vPC-Paares oder alle Spines gleichzeitig neu.', 'Jeder Switch ist genau einmal eingeplant.'],
    limits=['Download, Installation und Reload werden mit der eingestellten Dauer simuliert; Kompatibilitätsprüfungen und Pre-Upgrade-Validierungen fehlen.'],
    hints=['**Konzept:** Erst der Controller, dann die Switches. Switches werden in Gruppen aktualisiert; eine Gruppe lädt gleichzeitig neu. Redundante Partner gehören deshalb in verschiedene Gruppen.', '**Objekte:** *Admin > Firmware*: Images (Download Tasks) ins Repository, Controller-Upgrade, Switch-Upgrade-Gruppen mit Zielversion und Knoten.', '**Prüfschritte:** `show firmware repository`, `show firmware upgrade status`. Die Bewertung meldet Gruppen mit beiden vPC-Peers oder allen Spines.', '**Lösung:** Beide Images vom Fileserver laden. APIC auf 6.0(6c). Gruppe Odd (101, 103, 201) und Gruppe Even (102, 104, 202) mit 16.0(6c), nacheinander auslösen.'],
    cause='Die Fabric läuft auf der alten Version; es gibt keine Images im Repository und keine Upgrade Groups.',
    tasks=[],
    checks=[check('APIC auf 6.0(6c), alle Switches auf 16.0(6c)', 'firmware', apic='6.0(6c)', switch='16.0(6c)'),
            check('Ausfallsicherheit: jeder Switch einmal eingeplant, nie beide vPC-Peers oder alle Spines zusammen', 'fwgroups', min=2, category='security'),
            check('web1 → app1 tcp/8080 funktioniert', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True)],
    questions=[{'id': 'q1', 'q': 'Warum gehören leaf101 und leaf102 in verschiedene Upgrade Groups?', 'options': ['Sie sind ein vPC-Paar – laden beide gleichzeitig neu, verlieren dual angebundene Server die Verbindung', 'Wegen der Lizenz', 'Weil sie verschiedene Images brauchen', 'Das ist egal'], 'answer': 0, 'explain': 'Dasselbe gilt für die Spines: Mindestens einer muss immer laufen.'}, {'id': 'q2', 'q': 'Warum zuerst der APIC?', 'options': ['Der Controller muss die neue Switch-Version kennen und verwalten können', 'Weil er am schnellsten ist', 'Das ist Konvention ohne Grund', 'Weil Switches den APIC aktualisieren'], 'answer': 0, 'explain': 'Ein älterer APIC kann neuere Switch-Software nicht sauber verwalten.'}],
    solution='1. Download Tasks: `' + json.dumps(FW24_DL) + '`\n2. `uni/controller/ctrlrfwpol` version=apic-6.0(6c), dann '
             '`uni/controller/ctrlrmaintpol` adminSt=triggered\n3. Upgrade Groups: `' + json.dumps(upg_group('Odd', [101, 103, 201], True)) +
             '` und danach die Gruppe Even mit 102, 104, 202.')

# ----------------------------------------------------------------------------
# Lab 25 - Config Export und Import
# ----------------------------------------------------------------------------
def _backup25():
    import sys
    sys.path.insert(0, os.path.dirname(OUT))
    from dcprep.model import Store, post as mpost
    from dcprep.topology import base_config
    st = Store()
    base_config(st, 'admin')
    mpost(st, 'uni', shop_tenant(with_contracts=True))
    rows = [r for r in st.dump_config() if r[0] == 'uni/tn-Shop' or r[0].startswith('uni/tn-Shop/')]
    for r in rows:  # fester Zeitstempel, damit der Generator deterministisch bleibt
        for x in r[1:]:
            if isinstance(x, dict) and 'modTs' in x:
                x['modTs'] = '2026-10-26T22:59:58.000+00:00'
    return {'size': '18 KB', 'export': {'kind': 'aci-config-export', 'created': '2026-10-26T23:00:04.000+00:00', 'target': 'uni/tn-Shop',
                                        'secure': False, 'key': '', 'policy': 'Shop-Nightly', 'rows': rows, 'version': '6.0(5h)',
                                        'counters': dict(st.counters)}}


RL25 = mo('fileRemotePath', {'name': 'SCP-Backup', 'host': '192.168.10.50', 'protocol': 'scp', 'remotePath': '/backup', 'remotePort': '22',
                             'userName': 'backup', 'userPasswd': 'Backup123!'},
          mo('fileRsARemoteHostToEpg', {'tDn': 'uni/tn-mgmt/mgmtp-default/oob-default'}))
IMP25 = mo('configImportP', {'name': 'Restore-Shop', 'fileName': 'ce2_Shop-Nightly-2026-10-26T23-00-00.tar.gz', 'importType': 'merge',
                             'importMode': 'atomic', 'adminSt': 'triggered'}, mo('configRsRemotePath', {'tnFileRemotePathName': 'SCP-Backup'}))
EXP25 = mo('configExportP', {'name': 'Fabric-Nightly', 'adminSt': 'triggered', 'includeSecureFields': 'yes'},
           mo('configRsRemotePath', {'tnFileRemotePathName': 'SCP-Backup'}))
lab(id='25-config-export-import', title='25 Config Export und Import', topic='Fabric-Betrieb', level='Fortgeschritten', duration='30 min',
    fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 10'], tools=['Admin > Import/Export', 'Simulation > Fileserver', 'Traffic Inspector'],
   
    goals=['Eine Remote Location für SCP anlegen', 'Einen gelöschten Tenant per Import (Merge) aus dem Backup wiederherstellen',
           'Exporte mit AES-Verschlüsselung erstellen, damit Passwörter und Keys enthalten sind'],
    intro='Gestern Abend hat ein Kollege versehentlich den Tenant **Shop** gelöscht. Auf dem SCP-Server **192.168.10.50** (backup / Backup123!) '
          'liegt das nächtliche Backup **ce2_Shop-Nightly-2026-10-26T23-00-00.tar.gz** in `/backup`. Die Server web1 und app1 sind seitdem offline.\n\n'
          'Erstelle nach der Wiederherstellung einen **Export der ganzen Fabric** mit verschlüsselten Passwörtern und Keys. Prüfe das Ergebnis des Exportjobs.',
    config=[SERVER_ACCESS], hosts=[WEB1, APP1],
    fileserver={'files': {'/backup/ce2_Shop-Nightly-2026-10-26T23-00-00.tar.gz': _backup25()}},
    requirements=['Der Tenant Shop ist aus dem Backup wiederhergestellt, web1 erreicht app1 wieder.', 'Die übrige Konfiguration (z. B. die Access Policies) bleibt beim Wiederherstellen unverändert.', 'Ein vollständiger Fabric-Export wurde erfolgreich auf dem SCP-Server abgelegt und enthält die verschlüsselten Zugangsdaten.'],
    limits=['Export und Import arbeiten mit dem simulierten Fileserver; Dateiformat und Inhalt sind vereinfacht (JSON statt tar.gz mit XML).'],
    hints=['**Konzept:** Import und Export laufen über eine Remote Location. Ein Import kann zusammenführen (Merge) oder ersetzen (Replace). Passwörter und Keys landen nur in einem Export, wenn sie verschlüsselt werden.', '**Objekte:** *Admin > Import/Export*: Remote Location (SCP, OOB), Import Policy (Merge/Replace, Atomic/Best Effort), Export Policy, *System > Global AES Passphrase Encryption Settings*.', '**Prüfschritte:** Job-Status unter Import/Export: Fehlermeldung lesen. Danach Traffic Inspector web1 → app1. Steht im Export-Job „ohne Secure Properties“?', '**Lösung:** Remote Location SCP-Backup (192.168.10.50, /backup, backup/Backup123!, OOB). Import Restore-Shop mit der Backup-Datei, Merge, Atomic. AES-Verschlüsselung mit Passphrase (mind. 16 Zeichen) aktivieren, dann Export der Fabric mit Secure Fields.'],
    cause='Der Tenant Shop ist gelöscht; es gibt weder Remote Location noch Import- oder Export-Policy.',
    tasks=[],
    checks=[check('Import erfolgreich', 'job', kind='import'),
            check('Tenant Shop mit EPG Web ist zurück', 'exists', dn='uni/tn-Shop/ap-Webshop/epg-Web'),
            check('web1 → app1 tcp/8080', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('Passwörter und Keys werden im Export verschlüsselt', 'exists', dn='uni/exportcryptkey', attrs={'strongEncryptionEnabled': 'yes'}, category='security'),
            check('Fabric-Export mit Passwörtern und Keys erfolgreich', 'job', kind='export', secure=True, category='security'),
            check('Access Policies bleiben erhalten', 'exists', dn='uni/infra/attentp-AAEP-Server')],
    questions=[{'id': 'q1', 'q': 'Warum Merge und nicht Replace beim Wiederherstellen eines einzelnen Tenants?', 'options': ['Replace ersetzt die Konfiguration im Geltungsbereich und kann Änderungen seit dem Backup löschen; Merge ergänzt nur', 'Replace geht nur für die ganze Fabric', 'Kein Unterschied', 'Merge ist schneller'], 'answer': 0, 'explain': 'Für das Zurückholen gelöschter Objekte ist Merge der schonende Weg.'}, {'id': 'q2', 'q': 'Was passiert mit Passwörtern in einem Export ohne AES-Verschlüsselung?', 'options': ['Sie fehlen im Export – nach einem Restore müssen sie neu gesetzt werden', 'Sie stehen im Klartext drin', 'Der Export schlägt fehl', 'Sie werden mit einem Standard-Key verschlüsselt'], 'answer': 0, 'explain': 'Deshalb vor dem Fabric-Export die Global AES Encryption aktivieren.'}],
    solution='`' + json.dumps(RL25) + '` unter uni/fabric, dann `' + json.dumps(IMP25) + '`; danach `uni/exportcryptkey` mit '
             'strongEncryptionEnabled=yes und Passphrase, zuletzt `' + json.dumps(EXP25) + '`.')

# ----------------------------------------------------------------------------
# Lab 26 - Monitoring: SNMP, Syslog, Callhome
# ----------------------------------------------------------------------------
OOB26 = mo('mgmtOoB', {'name': 'default'}, *[mo('mgmtRsOoBStNode', {'tDn': 'topology/pod-1/node-%d' % i, 'addr': '192.168.10.%d/24' % i,
                                                                    'gw': '192.168.10.254'}) for i in (101, 102, 103, 104, 201, 202)])
SNMP26 = mo('fabricInst', {},
            mo('snmpPol', {'name': 'default', 'adminSt': 'enabled', 'contact': 'noc@firma.de', 'loc': 'RZ Frankfurt'},
               mo('snmpCommunityP', {'name': 'NMS-Read'}),
               mo('snmpClientGrpP', {'name': 'NMS'}, mo('snmpRsEpg', {'tDn': 'uni/tn-mgmt/mgmtp-default/oob-default'}),
                  mo('snmpClientP', {'addr': '192.168.10.61'}))),
            mo('fabricFuncP', {}, mo('fabricPodPGrp', {'name': 'PodPol'}, mo('fabricRsSnmpPol', {'tnSnmpPolName': 'default'}))),
            mo('snmpGroup', {'name': 'NMS-Traps'}, mo('snmpTrapDest', {'host': '192.168.10.61', 'port': '162', 'ver': 'v2c', 'secName': 'NMS-Read'},
                                                     mo('snmpRsARemoteHostToEpg', {'tDn': 'uni/tn-mgmt/mgmtp-default/oob-default'}))),
            mo('syslogGroup', {'name': 'Syslog'}, mo('syslogRemoteDest', {'host': '192.168.10.60', 'severity': 'information'},
                                                     mo('fileRsARemoteHostToEpg', {'tDn': 'uni/tn-mgmt/mgmtp-default/oob-default'}))),
            mo('callhomeGroup', {'name': 'NOC-Mail'}, mo('callhomeProf', {'from': 'apic1@firma.de', 'contact': 'NOC'},
                                                         mo('callhomeSmtpServer', {'host': '192.168.10.62'},
                                                            mo('fileRsARemoteHostToEpg', {'tDn': 'uni/tn-mgmt/mgmtp-default/oob-default'}))),
               mo('callhomeDest', {'name': 'noc', 'email': 'noc@firma.de'})),
            mo('monCommonPol', {}, mo('syslogSrc', {'name': 'all', 'minSev': 'warning', 'incl': 'faults,audit'},
                                      mo('syslogRsDestGroup', {'tDn': 'uni/fabric/slgroup-Syslog'})),
               mo('snmpSrc', {'name': 'traps', 'minSev': 'minor', 'incl': 'faults'}, mo('snmpRsDestGroup', {'tDn': 'uni/fabric/snmpgroup-NMS-Traps'})),
               mo('callhomeSrc', {'minSev': 'major', 'incl': 'faults'}, mo('callhomeRsDestGroup', {'tDn': 'uni/fabric/chgroup-NOC-Mail'}))))
def ops_monitors_26():
    """Standard-Ziele plus ein fremder Rechner im OOB-Netz, der SNMP probiert (fuer die Sicherheitspruefung)."""
    return [{'name': 'syslog-srv', 'type': 'syslog', 'ip': '192.168.10.60', 'port': 514},
            {'name': 'snmp-nms', 'type': 'snmp', 'ip': '192.168.10.61', 'port': 162, 'community': 'NMS-Read'},
            {'name': 'mail-srv', 'type': 'smtp', 'ip': '192.168.10.62', 'port': 25},
            {'name': 'scanner', 'type': 'snmp', 'ip': '192.168.10.99', 'port': 162, 'community': 'public'}]


lab(id='26-monitoring-snmp-syslog', title='26 Monitoring: SNMP, Syslog und Callhome', topic='Fabric-Betrieb', level='Fortgeschritten',
    duration='40 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 10'], tools=['Fabric > Fabric Policies', 'Admin > External Data Collectors', 'Simulation > Monitoring',
                                    'CLI: show snmp, show logging server'],
   
    goals=['SNMP-Polling mit Community und Client Group über die Pod Policy Group freigeben', 'Faults und Audit Logs per Syslog und SNMP-Trap senden',
           'Callhome-Mails für schwere Faults einrichten', 'Verstehen, warum Switches eine Management-Adresse brauchen'],
    intro='Das NOC will die Fabric überwachen. Im OOB-Netz 192.168.10.0/24 stehen: **Syslog** 192.168.10.60 (UDP 514), **SNMP-Manager** '
          '192.168.10.61 (Community **NMS-Read**, Traps auf 162) und der **Mailserver** 192.168.10.62. Die Switches haben noch keine '
          'Management-Adressen: leaf101 = 192.168.10.101 usw., Gateway 192.168.10.254.',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True)], hosts=[WEB1, APP1],
    requirements=['Der SNMP-Manager 192.168.10.61 fragt APIC und Switches mit der Community NMS-Read ab.', 'Faults und Audit Logs gehen per Syslog an 192.168.10.60 und als SNMP-Trap an 192.168.10.61; schwere Faults als Mail an noc@firma.de.', 'Nur der SNMP-Manager darf abfragen: kein anderer Rechner im OOB-Netz, keine Standard-Community.'],
    limits=['Monitoring-Ziele und Empfang werden simuliert; SNMPv3, MIB-Inhalte und Mail-Formate sind vereinfacht.'],
    hints=['**Konzept:** Abfragen (SNMP-Polling) und Senden (Syslog, Traps, Callhome) sind getrennte Wege. Polling wirkt erst, wenn die SNMP Policy über eine Pod Policy Group auf den Pod angewendet ist – und nur für Adressen, die in einer Client Group stehen.', '**Objekte:** Static Node Management Addresses, SNMP Policy (Community, Client Group mit OOB), Pod Policy Group und Pod Profile, Destination Groups (Syslog, SNMP, Callhome), Monitoring Sources in der Common Policy.', '**Prüfschritte:** *Simulation > Monitoring*: SNMP-Walk und empfangene Meldungen. Die Fehlermeldung des Walks nennt, was fehlt.', '**Lösung:** OOB-Adressen 192.168.10.<ID>, SNMP Policy default mit Community NMS-Read und Client Group NMS (nur 192.168.10.61, OOB), in die Pod Policy Group, im Pod Profile zuordnen. Syslog-, SNMP-Trap- und Callhome-Gruppen mit OOB und die Sources in der Common Policy.'],
    cause='Die Switches haben keine Management-Adressen, es gibt keine SNMP Policy und keine Monitoring-Ziele.',
    monitors=ops_monitors_26(), tasks=[],
    checks=[check('SNMP-Walk auf apic1 mit NMS-Read', 'snmp', manager='snmp-nms', node='apic1', community='NMS-Read'),
            check('SNMP-Walk auf leaf101', 'snmp', manager='snmp-nms', node='leaf101', community='NMS-Read'),
            check('Syslog-Ziel erreichbar', 'mon', kind='syslog'),
            check('SNMP-Trap-Ziel erreichbar', 'mon', kind='snmp'),
            check('Callhome-Ziel erreichbar', 'mon', kind='smtp'),
            check('Syslog-Server hat einen Fault empfangen', 'received', collector='syslog-srv', contains='][raised]['),
            check('NOC-Mail angekommen', 'received', collector='mail-srv', contains='Mail an noc@firma.de'),
            check('Ein fremder Rechner im OOB-Netz bekommt keine SNMP-Antwort', 'snmp', manager='scanner', node='leaf101', community='NMS-Read', expect=False, category='security'),
            check('Die Community public wird nicht beantwortet', 'snmp', manager='snmp-nms', node='leaf101', community='public', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Der SNMP-Walk auf leaf101 läuft in einen Timeout, auf dem APIC klappt er. Was fehlt?', 'options': ['Eine Management-Adresse für leaf101', 'Die Community', 'Ein Contract', 'Die Callhome-Gruppe'], 'answer': 0, 'explain': 'Ohne OOB-Adresse ist der Switch für den Manager nicht ansprechbar.'}, {'id': 'q2', 'q': 'Warum gehört nur die Adresse des Managers in die Client Group?', 'options': ['Jede eingetragene Adresse darf die Fabric abfragen – Least Privilege auch fürs Monitoring', 'Weil sonst Traps fehlen', 'Weil es nur eine Adresse geben darf', 'Das ist egal'], 'answer': 0, 'explain': 'SNMP-Antworten verraten Version, Interfaces und Konfiguration.'}],
    solution='Management-Adressen: `' + json.dumps(OOB26) + '`\n\nFabric (uni): `' + json.dumps(SNMP26) + '`\n\nPod Profile: '
             '`uni/fabric/podprof-default/pods-default-typ-ALL/rspodPGrp` tDn=uni/fabric/funcprof/podpgrp-PodPol. Danach Test-Fault auslösen.')

# ----------------------------------------------------------------------------
# Lab 27 - DHCP Relay
# ----------------------------------------------------------------------------
DHCP27_ACC = access('VLAN-Pool-Office', 150, 169, 'PhysDom-Office', 'AAEP-Office', 'IPG-Office', 'IntProf-Office', 'Office-Ports', 11, 20,
                    'SwProf-Office', 101, 102)
OFFICE27 = mo('fvTenant', {'name': 'Office'}, mo('fvCtx', {'name': 'Corp'}),
              bd('BD-Clients', 'Corp', '10.50.0.1/24'), bd('BD-Services', 'Corp', '10.60.0.1/24'),
              contract('clients-to-services', ['icmp', 'default']),
              mo('fvAp', {'name': 'Office'},
                 epg('Clients', 'BD-Clients', dom='uni/phys-PhysDom-Office', ports=[(path(101, 'eth1/11'), 150), (path(102, 'eth1/11'), 150)],
                     cons=['clients-to-services']),
                 epg('Services', 'BD-Services', dom='uni/phys-PhysDom-Office', ports=[(path(102, 'eth1/12'), 160)], prov=['clients-to-services'])))
DHCP1 = dict(host('dhcp1', '00:50:56:60:00:10', '10.60.0.10/24', '10.60.0.1', 160, [[L102, 'eth1/12']], descr='DHCP-Server (Windows)'),
             dhcpd=[{'net': '10.50.0.0/24', 'from': '10.50.0.100', 'to': '10.50.0.199', 'gw': '10.50.0.1'}])
PC1 = dict(host('pc1', '00:50:56:50:00:21', '0.0.0.0/32', '', 150, [[L101, 'eth1/11']], descr='Büro-PC (DHCP)'), dhcp=True)
PC2 = dict(host('pc2', '00:50:56:50:00:22', '0.0.0.0/32', '', 150, [[L102, 'eth1/11']], descr='Büro-PC (DHCP)'), dhcp=True)
RELAY27 = mo('fvTenant', {'name': 'Office'},
             mo('dhcpRelayP', {'name': 'DHCP-Corp', 'owner': 'tenant'}, mo('dhcpRsProv', {'tDn': 'uni/tn-Office/ap-Office/epg-Services', 'addr': '10.60.0.10'})),
             mo('fvBD', {'name': 'BD-Clients'}, mo('dhcpLbl', {'name': 'DHCP-Corp', 'owner': 'tenant'})))
lab(id='27-dhcp-relay', title='27 DHCP Relay', topic='Tenant / Services', level='Mittel', duration='25 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 03'], tools=['Tenant > Policies > Protocol > DHCP Relay', 'Traffic Inspector', 'CLI: show ip dhcp relay'],
   
    goals=['Eine DHCP Relay Policy mit Provider-EPG und Server-Adresse anlegen', 'Die Policy per DHCP Relay Label an die Client-BD hängen',
           'Mit show ip dhcp relay und dem Host-Status verifizieren'],
    intro='Im Tenant **Office** holen sich die Büro-PCs **pc1** und **pc2** (EPG Clients, BD-Clients 10.50.0.0/24) ihre Adresse per DHCP. '
          'Der DHCP-Server **dhcp1** (10.60.0.10) steht in der EPG **Services** (BD-Services) und hat einen Scope für 10.50.0.0/24. '
          'Noch bekommen die PCs keine Adresse – der DHCP Discover ist ein Broadcast und bleibt im BD.',
    config=[DHCP27_ACC, OFFICE27], hosts=[DHCP1, PC1, PC2],
    requirements=['pc1 und pc2 bekommen ihre Adresse von dhcp1.', 'Die Clients dürfen zu den Services nur Ping und DHCP. Heute erlaubt der Contract clients-to-services noch alles.'],
    limits=['DHCP wird als Lease-Vergabe simuliert (Discover bis Ack in einem Schritt); Optionen wie 82 fehlen.'],
    hints=['**Konzept:** Ein DHCP Discover ist ein Broadcast und bleibt im BD. Der Leaf kann ihn als Relay an einen Server in einem anderen BD weiterreichen – dafür braucht er eine Relay Policy und ein Label am BD der Clients.', '**Objekte:** DHCP Relay Policy (Provider-EPG und Server-Adresse), DHCP Relay Label am BD-Clients. Für Least Privilege: Filter und Subject des Contracts clients-to-services.', '**Prüfschritte:** Host-Status von pc1 (Lease?), `show ip dhcp relay` auf leaf101. Policy-Matrix VRF Corp: Was ist zwischen Clients und Services offen?', '**Lösung:** Relay Policy DHCP-Corp mit Provider EPG Services und 10.60.0.10, Label DHCP-Corp (Owner tenant) am BD-Clients. Im Contract den Filter default durch einen Filter für UDP 67/68 ersetzen (icmp bleibt).'],
    cause='Es gibt keine DHCP Relay Policy; der Contract erlaubt alles.',
    tasks=[],
    checks=[check('pc1 hat ein DHCP-Lease', 'dhcp', host='pc1'), check('pc2 hat ein DHCP-Lease', 'dhcp', host='pc2'),
            check('pc1 erreicht dhcp1', 'traffic', src='pc1', dst='dhcp1', expect=True),
            check('Least Privilege Clients → Services: nur Ping (und DHCP)', 'exposure', src='pc1', dst='dhcp1', allow=['icmp'], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum bekommt pc1 ohne Relay keine Adresse, obwohl ein Contract alles erlaubt?', 'options': ['Der Discover ist ein Broadcast im BD-Clients; der Server steht in einem anderen BD', 'Weil UDP fehlt', 'Weil der Server aus ist', 'Weil der Contract falsch herum ist'], 'answer': 0, 'explain': 'Contracts regeln Unicast zwischen EPGs; den Broadcast bringt erst der Relay zum Server.'}],
    solution='`' + json.dumps(RELAY27) + '`')

# ----------------------------------------------------------------------------
# Lab 28 - Loop Protection mit MCP und QoS
# ----------------------------------------------------------------------------
SHOP28 = shop_tenant(with_contracts=True)
SHOP28['fvTenant']['children'][-3]['fvAp']['children'][0]['fvAEPg']['children'] += [
    mo('fvRsPathAtt', {'tDn': path(101, 'eth1/9'), 'encap': 'vlan-110'}), mo('fvRsPathAtt', {'tDn': path(102, 'eth1/9'), 'encap': 'vlan-110'})]
CAT28 = {'name': 'cat-lager', 'links': [[L101, 'eth1/9'], [L102, 'eth1/9']], 'bond': 'none', 'vlans': '', 'descr': 'alter Catalyst im Lager'}
MCP28 = mo('mcpInstPol', {'adminSt': 'enabled', 'key': 'Mcp#Fabric2026', 'ctrl': 'pdu-per-vlan', 'loopProtectAct': 'port-disable'})
lab(id='28-mcp-loop-qos', title='28 Loop Protection mit MCP und QoS-Klassen', topic='Fabric-Betrieb', level='Fortgeschritten', duration='30 min',
    fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 02'], tools=['Fabric > Access Policies > Global Policies', 'EP Tracker', 'Traffic Inspector',
                                    'CLI: show mcp internal info interface all, show interface status err-disabled'],
   
    goals=['Eine Layer-2-Schleife über einen Legacy-Switch erkennen', 'MCP global mit Key und PDU per VLAN aktivieren', 'Springende Endpoints mit Rogue EP Control '
           'oder Endpoint Loop Protection erkennen', 'EPGs einer QoS-Klasse zuordnen'],
    intro='Die Lager-IT hat einen alten Catalyst **cat-lager** mit zwei Kabeln an **leaf101 eth1/9** und **leaf102 eth1/9** gesteckt – ohne '
          'Port-Channel. Beide Ports liegen in der EPG **Web** (vlan-110). Seitdem ist der Webshop gestört: Broadcast-Storm im BD-Web, '
          'die MACs springen zwischen den Ports.\n\nDanach soll die EPG **App** die QoS-Klasse **Level2** bekommen.',
    config=[SERVER_ACCESS, SHOP28], hosts=[WEB1, APP1], switches=[CAT28],
    requirements=['Die Schleife über cat-lager wird von der Fabric selbst erkannt und gebrochen; der Webshop läuft wieder.', 'Künftige Schleifen schaltet die Fabric automatisch ab, auch pro VLAN, abgesichert mit einem Schlüssel.', 'Springende Endpoints werden zusätzlich erkannt.', 'Die EPG App bekommt die QoS-Klasse Level2.'],
    limits=['Der Legacy-Switch wird als Brücke zwischen seinen Ports simuliert; Spanning Tree des Catalyst ist nicht modelliert.'],
    hints=['**Konzept:** Die ACI leitet keine STP-BPDUs aus, sie flutet sie nur. Gegen Schleifen über fremde Switches hilft MCP: Die Fabric schickt eigene Pakete und schaltet einen Port ab, über den sie sie zurückbekommt.', '**Objekte:** *Fabric > Access Policies > Policies > Global*: MCP Instance Policy (Admin State, Key, PDU per VLAN, Aktion). Für springende Endpoints: *System > System Settings > Endpoint Controls* – Rogue EP Control (laut Cisco ab APIC 3.2 empfohlen) oder Ep Loop Protection. An der EPG App die QoS Class.', '**Prüfschritte:** `show mcp internal info interface all` auf leaf101/102, `show interface status err-disabled`. EP Tracker web1: springt die MAC?', '**Lösung:** MCP Instance Policy default: enabled, Key gesetzt, PDU per VLAN, Port Disable. Endpoint Loop Protection enabled. EPG App QoS Level2.'],
    cause='MCP ist global aus; die Schleife über cat-lager flutet den BD-Web.',
    tasks=[],
    checks=[check('Schleife von der Fabric gebrochen', 'loop', switch='cat-lager', action='mcp'),
            check('Schleifenerkennung pro VLAN aktiv', 'exists', dn='uni/infra/mcpInstP-default', attrs={'adminSt': 'enabled', 'ctrl': 'pdu-per-vlan'}, category='security'),
            check('Springende Endpoints werden erkannt', 'exists', dn='uni/infra/epCtrlP-default', attrs={'adminSt': 'enabled'},
                  any=[{'dn': 'uni/infra/epCtrlP-default', 'attrs': {'adminSt': 'enabled'}},
                       {'dn': 'uni/infra/epLoopProtectP-default', 'attrs': {'adminSt': 'enabled'}}]),
            check('web1 → app1 tcp/8080 wieder erreichbar', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('EPG App in QoS-Klasse Level2', 'exists', dn='uni/tn-Shop/ap-Webshop/epg-App', attrs={'prio': 'level2'}),
            check('Schleifen-Ports werden abgeschaltet', 'class', cls='mcpInstPol', under='uni/infra/mcpInstP-default', attrs={'loopProtectAct': 'port-disable'}, category='security')],
    questions=[{'id': 'q1', 'q': 'Warum erkennt die ACI die Schleife nicht über Spanning Tree?', 'options': ['Die ACI nimmt nicht an STP teil, sie flutet BPDUs nur im EPG/VLAN', 'Weil der Catalyst kein STP kann', 'Weil MCP STP ersetzt', 'Sie erkennt sie über STP'], 'answer': 0, 'explain': 'Deshalb braucht es MCP (und ggf. die BPDUs des Fremdswitches, die über die Fabric laufen).'}],
    solution='`uni/infra/mcpInstP-default`: `' + json.dumps(MCP28) + '`, `uni/infra/epLoopProtectP-default` adminSt=enabled '
             '(gleichwertig und laut Cisco empfohlen: `uni/infra/epCtrlP-default` adminSt=enabled, Rogue EP Control), '
             'EPG App prio=level2.')


# ----------------------------------------------------------------------------
# Lab 29 - Multi-Pod
# ----------------------------------------------------------------------------
POD2_ACC = access('VLAN-Pool-Server', 100, 199, 'PhysDom-Server', 'AAEP-Server', 'IPG-Server-Access',
                  'IntProf-Leaf105-106', 'Server-Ports-Pod2', 1, 10, 'SwProf-Leaf105-106', 105, 106)
APP2 = host('app1', '00:50:56:10:20:11', '10.10.20.11/24', '10.10.20.1', 120, [['SAL1931LA05', 'eth1/2']], descr='Applikationsserver in Pod 2')
SHOP29 = shop_tenant(with_contracts=True)
SHOP29['fvTenant']['children'][-3]['fvAp']['children'][1]['fvAEPg']['children'][2] = mo('fvRsPathAtt', {'tDn': 'topology/pod-2/paths-105/pathep-[eth1/2]', 'encap': 'vlan-120'})


def ipn_router(name, pod, kind, ifs, mtu=9150, relay=(), pim=True):
    return {'name': name, 'pod': pod, 'kind': kind, 'mtu': mtu, 'area': '0.0.0.0', 'pim': pim, 'rp': '192.168.100.1' if pim else '', 'relay': list(relay),
            'down': False, 'ifs': [{'serial': s_, 'port': p_, 'vlan': 4, 'ip': ip} for s_, p_, ip in ifs]}


IPN_IFS1 = [('FDO2219SP01', 'eth1/32', '192.168.1.2/30'), ('FDO2219SP02', 'eth1/32', '192.168.1.6/30')]
IPN_IFS2 = [('FDO2219SP03', 'eth1/32', '192.168.2.2/30'), ('FDO2219SP04', 'eth1/32', '192.168.2.6/30')]
WAN_IFS = [('SAL1931RL01', 'eth1/54', '192.168.3.2/30')]


def mp_lif(nid, pod, port, ip):
    return mo('l3extLIfP', {'name': 'ipn-%d' % nid}, mo('ospfIfP', {}),
              mo('l3extRsPathL3OutAtt', {'tDn': 'topology/pod-%d/paths-%d/pathep-[%s]' % (pod, nid, port), 'ifInstT': 'sub-interface',
                                         'encap': 'vlan-4', 'addr': ip}))


def mp_l3out(spines):
    return mo('fvTenant', {'name': 'infra'}, mo('l3extOut', {'name': 'multipod'}, mo('l3extRsEctx', {'tnFvCtxName': 'overlay-1'}),
                                                mo('ospfExtP', {'areaId': '0.0.0.0'}), mo('bgpExtP', {}),
                                                mo('l3extLNodeP', {'name': 'spines'},
                                                   *[mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-%d/node-%d' % (pod, n), 'rtrId': '%d.%d.%d.%d' % (n, n, n, n)})
                                                     for n, pod, _ in spines],
                                                   *[mp_lif(n, pod, 'eth1/32', ip) for n, pod, ip in spines])))


EXT29 = mo('fvTenant', {'name': 'infra'}, mo('fabricExtConnP', {'id': '1', 'name': 'Multipod'}, mo('fabricPeeringP', {'type': 'automatic_with_full_mesh'}),
                                             mo('fabricPodConnP', {'id': '1'}, mo('fabricIp', {'addr': '172.16.1.1/32'})),
                                             mo('fabricPodConnP', {'id': '2'}, mo('fabricIp', {'addr': '172.16.2.1/32'}))))
SPINES29 = [(201, 1, '192.168.1.1/30'), (202, 1, '192.168.1.5/30'), (203, 2, '192.168.2.1/30'), (204, 2, '192.168.2.5/30')]
lab(id='29-multipod', title='29 Multi-Pod mit Inter-Pod Network', topic='Fabric-Architektur', level='Experte', duration='50 min',
    fabric='discovered', topology='multipod', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 01'], tools=['Fabric > Inventory > Quick Start', 'Fabric > Inventory > Pod Fabric Setup Policy', 'Tenant infra > L3Outs', 'Simulation > IPN & WAN',
                                    'CLI: show ip ospf neighbors vrf overlay-1, acidiag fnvread'],
   
    ipn={'routers': [ipn_router('ipn1', 1, 'ipn', IPN_IFS1), ipn_router('ipn2', 2, 'ipn', IPN_IFS2, mtu=1500),
                     ipn_router('wan-rl', 1, 'wan', WAN_IFS, pim=False)]},
    goals=['Einen zweiten Pod über ein IPN an die Fabric anbinden', 'Die Anforderungen an das IPN kennen: vlan-4, OSPF, MTU, PIM Bidir, DHCP Relay',
           'Infra-L3Out, Pod TEP Pool und Fabric External Connection Policy einrichten', 'Pod-2-Switches registrieren und Verkehr zwischen den Pods prüfen'],
    intro='Das zweite Rechenzentrum wird als **Pod 2** angebunden: spine203/204 und leaf105/106 hängen am IPN-Router **ipn2**, Pod 1 (spine201/202) an '
          '**ipn1**. Die Spines nutzen jeweils **eth1/32** zum IPN.\n\n**Design:** TEP Pool Pod 2 **10.1.0.0/16**, OSPF Area 0, Sub-Interfaces vlan-4: '
          'spine201 192.168.1.1/30, spine202 192.168.1.5/30, spine203 192.168.2.1/30, spine204 192.168.2.5/30 (die IPN-Seite hat jeweils .2/.6). '
          'Data Plane TEP Pod 1 **172.16.1.1/32**, Pod 2 **172.16.2.1/32**.\n\napp1 steht jetzt in Pod 2 an leaf105 eth1/2 (EPG App, vlan-120).',
    config=[SERVER_ACCESS, POD2_ACC, SHOP29], hosts=[WEB1, APP2],
    requirements=['Pod 2 ist über das IPN angebunden; spine203/204 und leaf105/106 sind registriert und aktiv (IDs wie die Namen).', 'Alle vier Spines haben eine OSPF-Nachbarschaft zum IPN.', 'web1 (Pod 1) erreicht app1 (Pod 2) auf TCP 8080 über das IPN.', 'Zwischen Web und App gilt weiter nur, was web-to-app erlaubt.'],
    limits=['Das IPN wird als Router mit Interfaces, OSPF, MTU, PIM und DHCP Relay simuliert; Multicast-Verteilung und BUM-Verkehr werden nicht im Detail gezeigt.'],
    hints=['**Konzept:** Pods sind über ein Layer-3-Netz (IPN) verbunden. Die Spines sprechen OSPF über Sub-Interfaces in vlan-4 mit dem IPN; neue Switches in Pod 2 finden den APIC per DHCP Relay im IPN. Das IPN braucht eine MTU, die VXLAN trägt.', '**Objekte:** *Fabric > Inventory > Pod Fabric Setup Policy* (TEP Pool Pod 2), Tenant infra: L3Out multipod mit Spines, Sub-Interfaces, OSPF Area 0; Fabric External Connection Policy (Data Plane TEPs). Danach Registrierung der Pod-2-Switches.', '**Prüfschritte:** *Simulation > IPN & WAN*: Nachbarschaften, MTU, PIM, Relay. `show ip ospf neighbors vrf overlay-1` auf den Spines. Traffic Inspector web1 → app1: Steht „Multi-Pod“ im Pfad?', '**Lösung:** TEP Pool 10.1.0.0/16 für Pod 2, Infra-L3Out mit den vier Spine-Sub-Interfaces (vlan-4), External Connection Policy mit Data Plane TEP 172.16.1.1 und 172.16.2.1. MTU von ipn2 auf mindestens 9150. Spines 203/204 und Leafs 105/106 registrieren.'],
    cause='Pod 2 ist nicht eingerichtet; ipn2 hat außerdem nur MTU 1500.',
    tasks=[],
    checks=[check('spine203 aktiv', 'node', serial='FDO2219SP03', id=203), check('spine204 aktiv', 'node', serial='FDO2219SP04', id=204),
            check('leaf105 aktiv', 'node', serial='SAL1931LA05', id=105), check('leaf106 aktiv', 'node', serial='SAL1931LA06', id=106),
            check('Alle Spines mit OSPF FULL zum IPN', 'ipnadj', serials=['FDO2219SP01', 'FDO2219SP02', 'FDO2219SP03', 'FDO2219SP04']),
            check('web1 → app1 tcp/8080 über das IPN', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True, via='Multi-Pod'),
            check('Least Privilege Web → App über Pods: nur TCP 8080 und Ping', 'exposure', src='web1', dst='app1', allow=['tcp/8080', 'icmp'], category='security'),
            check('web1 → app1 SSH blockiert', 'traffic', src='web1', dst='app1', proto='tcp', port=22, expect=False, reason='POLICY_', category='security')],
    questions=[{'id': 'q1', 'q': 'Die Spines in Pod 2 bleiben „discovering“, OSPF zum IPN läuft. Was fehlt am wahrscheinlichsten?', 'options': ['DHCP Relay im IPN zu den APICs', 'Ein Contract', 'Die Route Reflector Policy', 'vlan-4 im VLAN Pool'], 'answer': 0, 'explain': 'Neue Switches holen sich ihre TEP-Adresse per DHCP vom APIC – über Pod-Grenzen nur mit Relay.'}, {'id': 'q2', 'q': 'Warum braucht das IPN eine höhere MTU als 1500?', 'options': ['VXLAN fügt rund 50 Byte Header hinzu; Pakete mit voller MTU passen sonst nicht', 'Wegen OSPF', 'Wegen PIM', 'Braucht es nicht'], 'answer': 0, 'explain': 'Typisch 9150 im IPN, passend zur Fabric-MTU.'}],
    solution='Infra (uni): `' + json.dumps(mp_l3out(SPINES29)) + '` und `' + json.dumps(EXT29) + '`, `uni/controller/setuppol` mit '
             '`fabricSetupP podId=2 tepPool=10.1.0.0/16`. Im IPN: Relay 10.0.0.1 auf ipn1/ipn2, MTU von ipn2 auf 9150. Registrierung mit podId=2.')

# ----------------------------------------------------------------------------
# Lab 30 - Remote Leaf
# ----------------------------------------------------------------------------
RL_ACC = access('VLAN-Pool-Store', 110, 110, 'PhysDom-Store', 'AAEP-Store', 'IPG-Store', 'IntProf-Leaf301', 'Store-Ports', 1, 10,
                'SwProf-Leaf301', 301, 301)
STORE1 = host('store1', '00:50:56:30:01:11', '10.10.10.31/24', '10.10.10.1', 110, [['SAL1931RL01', 'eth1/1']], descr='Kassensystem in der Filiale')
SPINES30 = [(201, 1, '192.168.1.1/30'), (202, 1, '192.168.1.5/30')]
EXT30 = mo('fvTenant', {'name': 'infra'}, mo('fabricExtConnP', {'id': '1', 'name': 'Multipod'},
                                             mo('fabricPodConnP', {'id': '1'}, mo('fabricIp', {'addr': '172.16.1.1/32'}))))
RLSOL30 = [['uni/controller/setuppol/setupp-1', mo('fabricSetupP', {}, mo('fabricExtSetupP', {'remoteId': '11', 'tepPool': '10.11.0.0/20'}))],
           ['uni/tn-infra/fabricExtConnP-1/podConnP-1', mo('fabricPodConnP', {}, mo('fabricExtRoutablePodSubnet', {'pool': '172.16.10.0/24'}))],
           ['#ipn', {'name': 'wan-rl', 'mtu': 9150, 'relay': '10.0.0.1'}],
           ['uni/controller/nodeidentpol', mo('fabricNodeIdentP', {'serial': 'SAL1931RL01', 'nodeId': '301', 'name': 'leaf301', 'podId': '1',
                                                                    'nodeType': 'remote-leaf-wan', 'extPoolId': '11'})],
           ['uni/tn-infra/out-multipod', mo('l3extOut', {}, mo('l3extLNodeP', {'name': 'remote-leaf-301'},
                                                                mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-301', 'rtrId': '30.30.30.30'}),
                                                                mp_lif(301, 1, 'eth1/54', '192.168.3.1/30')))],
           ['uni', RL_ACC],
           ['uni/tn-Shop/ap-Webshop/epg-Web', mo('fvAEPg', {}, mo('fvRsDomAtt', {'tDn': 'uni/phys-PhysDom-Store'}),
                                                   mo('fvRsPathAtt', {'tDn': 'topology/pod-1/paths-301/pathep-[eth1/1]', 'encap': 'vlan-110'}))]]
lab(id='30-remote-leaf', title='30 Remote Leaf in der Filiale', topic='Fabric-Architektur', level='Experte', duration='40 min',
    fabric='discovered', topology='multipod', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 29'], tools=['Fabric > Inventory > Quick Start', 'Fabric > Inventory > Pod Fabric Setup Policy', 'Fabric Membership', 'Simulation > IPN & WAN',
                                    'CLI: show ip ospf neighbors vrf overlay-1'],
   
    ipn={'routers': [ipn_router('ipn1', 1, 'ipn', IPN_IFS1, relay=['10.0.0.1']), ipn_router('ipn2', 2, 'ipn', IPN_IFS2, relay=['10.0.0.1']),
                     ipn_router('wan-rl', 1, 'wan', WAN_IFS, mtu=1500, pim=False)]},
    goals=['Ein Remote Leaf über ein WAN an Pod 1 anbinden', 'Remote Pool, External TEP Pool und Registrierung als remote-leaf-wan',
           'Uplink des Remote Leafs im Infra-L3Out und die Anforderungen an den WAN-Router'],
    intro='In der Filiale steht **leaf301** (Serial SAL1931RL01), sein Uplink eth1/54 hängt am WAN-Router **wan-rl** (192.168.3.2/30, vlan-4). '
          'Pod 1 ist bereits über das Infra-L3Out **multipod** mit dem IPN verbunden.\n\n**Design:** Remote ID **11**, Remote Pool **10.11.0.0/20**, '
          'External TEP Pool **172.16.10.0/24**, Uplink leaf301 **192.168.3.1/30**, Router ID 30.30.30.30. Das Kassensystem **store1** '
          '(10.10.10.31, vlan-110 an leaf301 eth1/1) soll in der EPG **Web** landen.',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True), mp_l3out(SPINES30), EXT30], hosts=[WEB1, APP1, STORE1],
    requirements=['leaf301 ist als Remote Leaf (ID 301) registriert und aktiv, mit OSPF zum WAN-Router.', 'store1 landet in der EPG Web und erreicht app1 auf TCP 8080.', 'Das Kassensystem erreicht App nur über das, was web-to-app erlaubt.'],
    limits=['Remote Leaf ohne Direct Traffic Forwarding und ohne Remote-Leaf-vPC; das WAN wird als ein Router simuliert.'],
    hints=['**Konzept:** Ein Remote Leaf hängt nicht an Spines, sondern über ein routbares WAN an einem Pod. Er braucht einen eigenen TEP Pool, erreichbare External TEPs im Pod, eine OSPF-Nachbarschaft zum WAN-Router und DHCP Relay im WAN zu den APICs.', '**Objekte:** Pod Fabric Setup Policy (Remote ID, Remote Pool), External TEP Pool (Routable Subnet), Infra-L3Out-Uplink für leaf301 (vlan-4, Adresse, Router ID), Registrierung als Remote Leaf. Im Tenant Shop ein Static Port für store1.', '**Prüfschritte:** *Simulation > IPN & WAN*: DHCP Relay und MTU von wan-rl. Fabric Membership: erscheint leaf301? Traffic Inspector store1 → app1.', '**Lösung:** Remote ID 11, Pool 10.11.0.0/20, External TEP 172.16.10.0/24, Uplink 192.168.3.1/30 vlan-4 Router ID 30.30.30.30, leaf301 als Remote Leaf registrieren, Access-Kette für leaf301 eth1/1 und Static Port vlan-110 an der EPG Web.'],
    cause='Es gibt weder Remote Pool noch External TEP noch Uplink für leaf301.',
    tasks=[],
    checks=[check('leaf301 als Remote Leaf aktiv', 'node', serial='SAL1931RL01', id=301),
            check('OSPF FULL zum WAN-Router', 'ipnadj', serials=['SAL1931RL01']),
            check('store1 in EPG Web gelernt', 'endpoint', host='store1', epg='uni/tn-Shop/ap-Webshop/epg-Web'),
            check('store1 → app1 tcp/8080', 'traffic', src='store1', dst='app1', proto='tcp', port=8080, expect=True),
            check('Least Privilege Kasse → App: nur TCP 8080 und Ping', 'exposure', src='store1', dst='app1', allow=['tcp/8080', 'icmp'], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum braucht ein Remote Leaf einen External TEP Pool im Pod?', 'options': ['Er erreicht den Pod über ein geroutetes WAN; die internen TEPs sind dort nicht routbar', 'Wegen der Lizenz', 'Für BGP', 'Braucht er nicht'], 'answer': 0, 'explain': 'Die External TEPs sind die routbaren Ziele der VXLAN-Tunnel aus der Filiale.'}],
    solution='Siehe Add-Remote-Leaf-Wizard; Objekte: fabricExtSetupP remoteId=11 tepPool=10.11.0.0/20, fabricExtRoutablePodSubnet 172.16.10.0/24, '
             'fabricNodeIdentP nodeType=remote-leaf-wan extPoolId=11, Node Profile mit `' + json.dumps(mp_lif(301, 1, 'eth1/54', '192.168.3.1/30')) +
             '`. Auf wan-rl: Relay 10.0.0.1 und MTU 9150.')


# ----------------------------------------------------------------------------
# Lab 31 - Multi-Site mit dem Nexus Dashboard Orchestrator
# ----------------------------------------------------------------------------
TPL31A = {'name': 'Shop-Stretched', 'tenant': 'Shop', 'sites': ['local', 'DC-HAM'], 'vrfs': ['Prod'],
          'bds': [{'name': 'BD-Web', 'vrf': 'Prod', 'subnet': '10.10.10.1/24', 'l2stretch': True, 'bum': False}],
          'aps': [{'name': 'Webshop', 'epgs': [{'name': 'Web', 'bd': 'BD-Web', 'cons': ['web-to-ham'], 'prov': []}]}],
          'contracts': [{'name': 'web-to-ham', 'filter': 'tcp/8080,icmp'}]}
TPL31B = {'name': 'HAM-Local', 'tenant': 'Shop', 'sites': ['DC-HAM'], 'vrfs': [],
          'bds': [{'name': 'BD-HAM-App', 'vrf': 'Prod', 'subnet': '10.20.20.1/24', 'l2stretch': False, 'bum': False}],
          'aps': [{'name': 'Webshop', 'epgs': [{'name': 'App-HAM', 'bd': 'BD-HAM-App', 'cons': [], 'prov': ['web-to-ham']}]}],
          'contracts': []}
INFRA31 = {'area': '0.0.0.0', 'ucastTep': '172.16.100.1/32', 'peering': 'full-mesh',
           'spines': [{'node': 201, 'port': 'eth1/31', 'ip': '10.255.1.1/30', 'evpnRid': '10.255.255.201'},
                      {'node': 202, 'port': 'eth1/31', 'ip': '10.255.1.5/30', 'evpnRid': '10.255.255.202'}]}
ISN31 = {'routers': [{'name': 'isn1', 'pod': 1, 'kind': 'isn', 'mtu': 1500, 'area': '0.0.0.0', 'pim': False, 'rp': '', 'relay': [], 'down': False,
                      'ifs': [{'serial': 'FDO2219SP01', 'port': 'eth1/31', 'vlan': 4, 'ip': '10.255.1.2/30'},
                              {'serial': 'FDO2219SP02', 'port': 'eth1/31', 'vlan': 4, 'ip': '10.255.1.6/30'}]}]}
lab(id='31-multisite-ndo', title='31 Multi-Site mit dem Nexus Dashboard Orchestrator', topic='Fabric-Architektur', level='Experte', duration='45 min',
    fabric='discovered', topology='multisite', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 29'], tools=['Simulation > Multi-Site (NDO)', 'Simulation > IPN & WAN', 'Traffic Inspector',
                                    'CLI: show bgp l2vpn evpn summary vrf overlay-1 (simuliert eingeschränkt)'],
    ipn=ISN31,
    goals=['Den lokalen APIC im NDO onboarden und eine Site ID vergeben', 'Die Infra zwischen den Sites einrichten: ISN, OSPF, BGP EVPN, Overlay Unicast TEP',
           'Objekte über Templates zwischen den Sites strecken und site-lokal deployen', 'Verstehen, was der NDO im APIC anlegt (annotation orchestrator:msc)'],
    intro='Die Fabric in Frankfurt (dieser APIC) wird mit der Fabric **DC-HAM** (Site ID 2, schon im NDO) zu einer Multi-Site-Umgebung. Die Spines hängen mit '
          '**eth1/31** am Intersite Network **isn1** (10.255.1.2 und .6, vlan-4). Der NDO steht unter **Simulation > Multi-Site (NDO)**.\n\n'
          '**Design:** Site ID **1**, OSPF Area 0, spine201 **10.255.1.1/30** (BGP-EVPN Router-ID 10.255.255.201), spine202 **10.255.1.5/30** '
          '(10.255.255.202), Overlay Unicast TEP **172.16.100.1/32**.\n\nIn DC-HAM laufen **ham-web1** (10.10.10.51, EPG Web) und **ham-app1** '
          '(10.20.20.51, EPG App-HAM).',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True)], hosts=[WEB1, APP1],
    requirements=['Die Fabric ist im NDO als Site 1 eingebunden; die Infra zwischen den Sites steht (ISN, OSPF, BGP EVPN, Overlay TEP).', 'web1 erreicht ham-web1 im selben, gestreckten Netz.', 'web1 erreicht ham-app1 auf TCP 8080, sonst nichts.', 'Objekte, die beide Sites brauchen, kommen aus dem NDO, nicht von Hand in den APIC.'],
    limits=['Der NDO und die Gegen-Site DC-HAM werden simuliert; Schema- und Template-Funktionen sind auf das Lab zugeschnitten.'],
    hints=['**Konzept:** Bei Multi-Site ist jede Fabric eigenständig; der NDO verteilt gemeinsame Objekte per Template an die Sites. Zwischen den Sites laufen OSPF (Underlay) und BGP EVPN (Overlay) über das ISN.', '**Objekte:** NDO: Site onboarden (Site ID), Infra-Konfiguration je Spine (Interface, OSPF, BGP-EVPN-Router-ID, Overlay TEP), Schema mit Templates (gestreckt und site-lokal), Deploy.', '**Prüfschritte:** NDO-Infra-Status, *Simulation > IPN & WAN*: MTU von isn1. Traffic Inspector web1 → ham-web1: Steht „ISN“ im Pfad?', '**Lösung:** Site ID 1, Infra wie im Design, ISN-MTU auf 9150, Templates Shop-Stretched (beide Sites) und HAM-Local deployen.'],
    cause='Die Site ist nicht im NDO, die Infra zwischen den Sites fehlt, und isn1 hat nur MTU 1500.',
    tasks=[],
    checks=[check('Infra zwischen den Sites ok', 'msite'),
            check('web1 → ham-web1 (L2 gestreckt)', 'traffic', src='web1', dst='ham-web1', expect=True, via='ISN'),
            check('web1 → ham-app1 tcp/8080', 'traffic', src='web1', dst='ham-app1', proto='tcp', port=8080, expect=True, via='ISN'),
            check('web1 → ham-app1 tcp/22 blockiert', 'traffic', src='web1', dst='ham-app1', proto='tcp', port=22, expect=False, reason='POLICY_', category='security')],
    questions=[{'id': 'q1', 'q': 'Woran erkennst du im APIC, dass ein Objekt vom NDO kommt?', 'options': ['An der Annotation orchestrator:msc', 'Am Namen', 'An der Farbe', 'Gar nicht'], 'answer': 0, 'explain': 'Solche Objekte sollte man nicht direkt im APIC ändern – der NDO überschreibt sie beim nächsten Deploy.'}],
    solution='NDO: onboard (Site ID 1), Infra `' + json.dumps(INFRA31) + '`, Deploy Infra; ISN-MTU auf 9150; Templates `' + json.dumps(TPL31A) +
             '` und `' + json.dumps(TPL31B) + '` deployen.')


# ----------------------------------------------------------------------------
# Lab 32 - Abnahmefall: HTTPS mit Least Privilege (neues Lab-Format)
#   Anforderungen statt Klick-Anleitung, gestufte Hinweise, Pruefungsmodus,
#   Bewertung getrennt nach Funktion und Sicherheit, Verstaendnisfragen.
# ----------------------------------------------------------------------------
WEB32 = dict(WEB1, services=['tcp/22'])
APP32 = dict(APP1, services=['tcp/22', 'tcp/443'])
SOL32 = mo('fvTenant', {'name': 'Shop'},
           filt('https', {'name': 'https', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '443', 'dToPort': '443'}),
           contract('web-to-app-https', ['https']),
           mo('fvAp', {'name': 'Webshop'},
              mo('fvAEPg', {'name': 'Web'}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-app-https'})),
              mo('fvAEPg', {'name': 'App'}, mo('fvRsProv', {'tnVzBrCPName': 'web-to-app-https'}))))

lab(id='32-https-least-privilege', title='32 Least Privilege: HTTPS von WEB zu APP', topic='Policy / Contracts', level='Einstieg',
    duration='25 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 03: Tenant, VRF, Bridge Domain und EPG anlegen können'],
    tools=['Traffic-Test (Operations > Visibility & Troubleshooting oder Simulation > Testmatrix)',
           'Tenant-Konfiguration per GUI, REST-API oder Ansible',
           'CLI auf dem Leaf: show zoning-rule, show endpoint'],
    goals=['Implicit Deny zwischen EPGs vom Routing unterscheiden', 'Filter, Contract und Subject passend zur Anforderung bauen',
           'Consumer und Provider aus der Verbindungsrichtung ableiten', 'Least Privilege prüfen: auch was blockiert sein muss'],
    intro='Der Tenant **Shop** läuft: VRF **Prod**, die Bridge Domains **BD-Web** (10.10.10.1/24) und **BD-App** (10.10.20.1/24) '
          'mit Unicast Routing, das Application Profile **Webshop** mit den EPGs **Web** und **App**. Die Access Policies sind fertig, '
          '**web1** (10.10.10.11, leaf101 eth1/1, VLAN 110) und **app1** (10.10.20.11, leaf102 eth1/2, VLAN 120) sind gelernt. '
          'Auf app1 laufen HTTPS (tcp/443) und SSH (tcp/22), auf web1 SSH.\n\n'
          'Teste zuerst den Ausgangszustand mit dem Traffic-Test: **web1 → app1, TCP 443**. Woran scheitert er – und woran nicht?',
    requirements=['web1 kann HTTPS-Verbindungen (TCP 443) zu app1 aufbauen.',
                  'Sonst ist von Web nach App nichts erlaubt: kein SSH, kein Ping, keine anderen Ports (Least Privilege).',
                  'App kann von sich aus keine Verbindungen zu Web aufbauen.',
                  'Access Policies, Bridge Domains und Routing bleiben unverändert.'],
    limits=['Contracts sind wie in ACI zustandslos: Auch die Antwort braucht eine passende Regel. '
            'Die Filter-Option Stateful erlaubt vom Provider zum Consumer nur TCP mit ACK (keine Prüfung von Sequenznummern).',
            'Subjects ohne "Apply Both Directions" (vzInTerm/vzOutTerm) haben je Richtung eigene Filter, ohne Port-Tausch.',
            'Ob auf einem Host ein Dienst läuft, ist ein simulator-spezifisches Modell (Feld Dienste am Host).',
            'ICMP wird nicht nach Type/Code unterschieden.'],
    hints=['**Konzept:** Zwischen Endpoints in verschiedenen EPGs gilt in ACI ohne Freigabe *Implicit Deny* (Whitelist-Modell). '
           'Das Routing zwischen BD-Web und BD-App ist bereits da – es fehlt etwas anderes.',
           '**Beteiligte Objekte:** Ein *Filter* beschreibt den Verkehr, ein *Contract* mit *Subject* fasst Filter zusammen, und die '
           'EPGs hängen als *Consumer* bzw. *Provider* am Contract. Alles liegt im Tenant Shop.',
           '**Prüfschritt:** Im Traffic-Test web1 → app1 tcp/443 den Schritt *Policy Anfrage* lesen und auf leaf102 '
           '`show zoning-rule` ansehen. Wer baut die Verbindung auf? Diese EPG ist Consumer. Wer bietet den Dienst an? '
           'Diese EPG ist Provider. Danach SSH und Ping testen – die müssen weiter blockiert sein.',
           '**Lösung:** Filter **https** (EtherType IP, Protokoll tcp, Destination Port 443) → Contract **web-to-app-https** '
           '(Scope VRF) mit einem Subject, das den Filter enthält (Reverse Filter Ports an) → EPG **Web** konsumiert, EPG **App** '
           'stellt bereit. Die Antwort von app1 (Quell-Port 443) kommt über die umgekehrte Regel des Subjects zurück. Ein Filter '
           'mit Protokoll *unspecified* oder ein Contract mit dem Filter *default* aus common würde zwar funktionieren, öffnet aber '
           'alles und fällt durch die Least-Privilege-Prüfung.'],
    cause='Im Ausgangszustand gibt es zwischen den EPGs Web und App keinen Contract. Endpoint Learning, Gateway und Routing sind in '
          'Ordnung – der Traffic-Test endet mit POLICY_IMPLICIT_DENY im Schritt *Policy Anfrage*.',
    config=[SERVER_ACCESS, shop_tenant()], hosts=[WEB32, APP32], tasks=[],
    checks=[check('web1 → app1 HTTPS (TCP 443) funktioniert', 'traffic', src='web1', dst='app1', proto='tcp', port=443, expect=True),
            check('web1 erreicht weiterhin sein Gateway (Routing unverändert)', 'traffic', src='web1', dst='10.10.10.1', proto='icmp', expect=True),
            check('web1 → app1 SSH (TCP 22) ist durch die Policy blockiert', 'traffic', src='web1', dst='app1', proto='tcp', port=22,
                  expect=False, reason='POLICY_', category='security'),
            check('web1 → app1 Ping ist durch die Policy blockiert', 'traffic', src='web1', dst='app1', proto='icmp',
                  expect=False, reason='POLICY_', category='security'),
            check('app1 → web1 TCP 443: App baut keine Verbindung auf', 'traffic', src='app1', dst='web1', proto='tcp', port=443,
                  expect=False, reason='POLICY_', category='security'),
            check('Least Privilege Web → App: nur tcp/443 offen', 'exposure', src='web1', dst='app1', allow=['tcp/443'], category='security'),
            check('Least Privilege App → Web: keine neuen Verbindungen', 'exposure', src='app1', dst='web1', allow=[], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum schlug HTTPS im Ausgangszustand fehl, obwohl das Routing zwischen BD-Web und BD-App funktioniert?',
                'options': ['Es fehlte eine Route zwischen den Subnetzen', 'Zwischen zwei EPGs gilt ohne Contract Implicit Deny',
                            'Der Dienst auf app1 lief nicht', 'Das VLAN von web1 war nicht im VLAN-Pool'],
                'answer': 1, 'explain': 'Routing und Policy sind in ACI getrennte Entscheidungen. Der Traffic-Test zeigt Gateway und Routing grün '
                                        'und scheitert erst an der Policy (Implicit Deny).'},
               {'id': 'q2', 'q': 'Welche EPG ist für diesen Contract der Provider?',
                'options': ['Web, weil sie die Verbindung aufbaut', 'App, weil sie den Dienst anbietet',
                            'Beide, sonst gibt es keinen Rückverkehr', 'Keine – die Rolle spielt keine Rolle'],
                'answer': 1, 'explain': 'Der Provider bietet den Dienst an (Ziel-Port 443), der Consumer baut die Verbindung auf. Vertauschte Rollen '
                                        'erlauben die Anfrage nicht.'},
               {'id': 'q3', 'q': 'Wie kommt die Antwort von app1 (Quell-Port 443) zurück zu web1, obwohl Contracts zustandslos sind?',
                'options': ['Über die Regel für die Gegenrichtung, die Quell- und Ziel-Port des Filters vertauscht',
                            'App darf damit selbst Verbindungen zu Web auf Ziel-Port 443 aufbauen',
                            'Der Contract arbeitet wie eine Stateful Firewall',
                            'Gar nicht – Antworten sind in ACI immer erlaubt'],
                'answer': 0, 'explain': 'Das Subject erzeugt bei "Apply Both Directions" mit "Reverse Filter Ports" eine Regel Provider → Consumer '
                                        'mit vertauschten Ports. Dadurch passt die Antwort (Quell-Port 443). Ohne die Option kommt die Anfrage '
                                        'durch, die Antwort nicht.'}],
    solution='Filter, Contract und Rollen (POST auf `uni/tn-Shop`):\n\n`' + json.dumps(SOL32) + '`\n\n'
             'Gleichwertig sind z. B.: Contract-Scope *tenant* statt *VRF*, der Filter im Tenant *common*, die Filter-Option *Stateful*, '
             'ein Port-Bereich 443-443. Nicht gleichwertig: Filter ohne Protokoll, Filter *default*, Port-Bereiche über 443 hinaus, vertauschte '
             'Rollen, Reverse Filter Ports aus.')


# ----------------------------------------------------------------------------
# Lab 33 - Zwei Endpoints in derselben EPG
# ----------------------------------------------------------------------------
WEB2 = host('web2', '00:50:56:10:10:12', '10.10.10.12/24', '10.10.10.1', 110, [[L102, 'eth1/3']], descr='zweiter Webserver')
lab(id='33-same-epg', title='33 Zwei Endpoints in derselben EPG', topic='Policy / Grundlagen', level='Einstieg',
    duration='15 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 03'], tools=['Traffic-Test', 'Tab Operational und Faults der EPG', 'CLI: show endpoint'],
    goals=['Kommunikation innerhalb einer EPG von Kommunikation zwischen EPGs unterscheiden',
           'Einen weiteren Endpoint an eine bestehende EPG binden'],
    intro='Der Tenant **Shop** läuft (siehe Lab 03). Ein zweiter Webserver **web2** (10.10.10.12, Gateway 10.10.10.1) ist an '
          '**leaf102 eth1/3** angeschlossen und sendet mit **VLAN 110**, genau wie web1. Er soll zur EPG **Web** gehören. '
          'Im Moment erreicht ihn niemand.',
    requirements=['web2 wird in der EPG Web gelernt.',
                  'web1 und web2 erreichen sich gegenseitig auf allen Ports.',
                  'Dafür wird kein Contract angelegt.',
                  'web2 bekommt dadurch keinen Zugang zur EPG App.'],
    limits=['Intra EPG Isolation ist in diesem Lab aus (Default).'],
    hints=['**Konzept:** Innerhalb einer EPG gilt ohne Isolation alles als erlaubt – die EPG ist die Sicherheitsgruppe. Das '
           'Problem liegt woanders: Ist web2 überhaupt in der EPG?',
           '**Ebene:** Endpoint-Zuordnung. Ein Port und ein VLAN gehören erst dann zur EPG, wenn die EPG sie kennt.',
           '**Prüfschritt:** Traffic-Test web1 → web2: Welcher Reason Code? Danach die Port-Bindungen der EPG Web ansehen – welche '
           'Ports sind dort eingetragen?',
           '**Lösung:** An der EPG Web einen Static Port für leaf102 eth1/3 mit vlan-110 anlegen. Die Access Policies erlauben Port 3 '
           'und VLAN 110 bereits. Kein Contract nötig.'],
    cause='Die EPG Web hat nur den Static Port von web1. web2 wird keiner EPG zugeordnet (EP_NOT_LEARNED).',
    config=[SERVER_ACCESS, shop_tenant()], hosts=[WEB1, WEB2, APP1], tasks=[],
    checks=[check('web2 in EPG Web gelernt', 'endpoint', host='web2', epg='uni/tn-Shop/ap-Webshop/epg-Web'),
            check('web1 → web2 SSH (TCP 22)', 'traffic', src='web1', dst='web2', proto='tcp', port=22, expect=True),
            check('web2 → web1 TCP 8443', 'traffic', src='web2', dst='web1', proto='tcp', port=8443, expect=True),
            check('Kein Contract im Tenant Shop', 'class', cls='vzBrCP', under='uni/tn-Shop/', expect=False, category='security'),
            check('web2 → app1 durch die Policy blockiert', 'traffic', src='web2', dst='app1', proto='icmp', expect=False,
                  reason='POLICY_', category='security')],
    questions=[{'id': 'q1', 'q': 'Warum braucht es zwischen web1 und web2 keinen Contract?',
                'options': ['Weil beide in derselben Bridge Domain sind', 'Weil beide in derselben EPG sind (ohne Intra EPG Isolation)',
                            'Weil beide dasselbe VLAN benutzen', 'Weil beide am selben Leaf hängen'],
                'answer': 1, 'explain': 'Entscheidend ist die EPG, nicht BD, VLAN oder Leaf. Zwei EPGs in derselben BD brauchen sehr wohl einen Contract (Lab 34).'}],
    solution='`POST /api/mo/uni/tn-Shop/ap-Webshop/epg-Web.json` mit `' + json.dumps(mo('fvAEPg', {}, mo('fvRsPathAtt', {
        'tDn': path(102, 'eth1/3'), 'encap': 'vlan-110'}))) + '`')

# ----------------------------------------------------------------------------
# Lab 34 - Zwei EPGs in derselben Bridge Domain
# ----------------------------------------------------------------------------
ADM1 = host('adm1', '00:50:56:10:10:50', '10.10.10.50/24', '10.10.10.1', 111, [[L101, 'eth1/4']], descr='Admin-Notebook')
ADMIN_EPG = mo('fvTenant', {'name': 'Shop'}, mo('fvAp', {'name': 'Webshop'}, epg('Admin', 'BD-Web', ports=[(path(101, 'eth1/4'), 111)])))
SOL34 = mo('fvTenant', {'name': 'Shop'},
           filt('ssh', {'name': 'ssh', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '22', 'dToPort': '22'}),
           contract('admin-to-web', ['ssh', 'icmp']),
           mo('fvAp', {'name': 'Webshop'},
              mo('fvAEPg', {'name': 'Admin'}, mo('fvRsCons', {'tnVzBrCPName': 'admin-to-web'})),
              mo('fvAEPg', {'name': 'Web'}, mo('fvRsProv', {'tnVzBrCPName': 'admin-to-web'}))))
lab(id='34-two-epgs-same-bd', title='34 Zwei EPGs in derselben Bridge Domain', topic='Policy / Grundlagen', level='Einstieg',
    duration='20 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 33'], tools=['Traffic-Test', 'Tenant Shop > Contracts', 'CLI: show zoning-rule'],
    goals=['Bridging und Policy getrennt betrachten: gleiches Subnetz heißt nicht „erlaubt“',
           'Eine gerichtete Freigabe für einen Admin-Zugang bauen', 'Die Wirkung zustandsloser ICMP-Regeln erkennen'],
    intro='Im Tenant **Shop** gibt es neben der EPG **Web** die EPG **Admin**. Beide liegen in **derselben Bridge Domain BD-Web** und '
          'im selben Subnetz 10.10.10.0/24. Das Admin-Notebook **adm1** (10.10.10.50, leaf101 eth1/4, VLAN 111) ist gelernt.\n\n'
          'Teste adm1 → web1 per Ping. Welche Schritte sind grün, wo endet der Test?',
    requirements=['adm1 erreicht web1 per **SSH (TCP 22)** und **Ping**.',
                  'web1 baut keine SSH-Verbindung zu adm1 auf.',
                  'Sonst ist zwischen Admin und Web nichts erlaubt.'],
    limits=['ICMP wird nicht nach Type unterschieden (Echo Request/Reply). Eine ICMP-Regel in beide Richtungen erlaubt auch Pings '
            'in der Gegenrichtung – das ist hier ausdrücklich erlaubt.'],
    hints=['**Konzept:** Gleiche Bridge Domain und gleiches Subnetz bedeuten nur, dass Layer 2 funktioniert (ARP, Bridging). '
           'Die EPG-Grenze ist trotzdem eine Policy-Grenze.',
           '**Beteiligte Objekte:** Ein Filter für SSH, der vorhandene Filter **icmp** im Tenant common, ein Contract mit Subject und '
           'die Rollen an den EPGs Admin und Web.',
           '**Prüfschritt:** Im Traffic-Test adm1 → web1 sind *ARP* und *Layer-2-Forwarding* grün, *Policy Anfrage* rot. Wer baut auf, '
           'wer bietet an? Danach web1 → adm1 TCP 22 testen.',
           '**Lösung:** Filter ssh (tcp/22) → Contract admin-to-web mit den Filtern ssh und icmp → Admin konsumiert, Web stellt bereit.'],
    cause='Zwischen den EPGs Admin und Web gibt es keinen Contract. Bridging ist in Ordnung, die Policy verwirft (POLICY_IMPLICIT_DENY).',
    config=[SERVER_ACCESS, shop_tenant(), ADMIN_EPG], hosts=[WEB1, ADM1], tasks=[],
    checks=[check('adm1 → web1 SSH', 'traffic', src='adm1', dst='web1', proto='tcp', port=22, expect=True),
            check('adm1 → web1 Ping', 'traffic', src='adm1', dst='web1', proto='icmp', expect=True),
            check('web1 → adm1 SSH durch die Policy blockiert', 'traffic', src='web1', dst='adm1', proto='tcp', port=22,
                  expect=False, reason='POLICY_', category='security'),
            check('Least Privilege Admin → Web: nur SSH und Ping', 'exposure', src='adm1', dst='web1', allow=['tcp/22', 'icmp'], category='security'),
            check('Least Privilege Web → Admin: höchstens Ping', 'exposure', src='web1', dst='adm1', allow=['icmp'], category='security')],
    questions=[{'id': 'q1', 'q': 'adm1 und web1 sind im selben Subnetz. Warum scheitert der Ping im Ausgangszustand?',
                'options': ['ARP wird nicht beantwortet', 'Die EPGs Admin und Web brauchen einen Contract, auch in derselben BD',
                            'Das Gateway fehlt', 'VLAN 111 ist nicht im Pool'],
                'answer': 1, 'explain': 'Bridging (Layer 2) funktioniert, die Policy-Entscheidung kommt danach.'},
               {'id': 'q2', 'q': 'Warum kann web1 nach der Lösung auch adm1 pingen?',
                'options': ['Weil Web auch Consumer ist', 'Weil die ICMP-Regel in der Gegenrichtung (ohne Ports) genauso passt',
                            'Weil ICMP in ACI nie gefiltert wird', 'Weil beide in derselben BD sind'],
                'answer': 1, 'explain': 'Das Subject erlaubt Provider → Consumer für denselben Filter. ICMP hat keine Ports, also passt auch ein Echo Request.'}],
    solution='`POST /api/mo/uni.json` mit `' + json.dumps(SOL34) + '`')

# ----------------------------------------------------------------------------
# Lab 35 - Falscher Port und falsche Richtung (Troubleshooting)
# ----------------------------------------------------------------------------
BROKEN35 = mo('fvTenant', {'name': 'Shop'},
              filt('https', {'name': 'https', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '8443', 'dToPort': '8443'}),
              contract('web-to-app-https', ['https']),
              mo('fvAp', {'name': 'Webshop'},
                 mo('fvAEPg', {'name': 'Web'}, mo('fvRsProv', {'tnVzBrCPName': 'web-to-app-https'})),
                 mo('fvAEPg', {'name': 'App'}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-app-https'}))))
lab(id='35-port-and-direction', title='35 Falscher Port, falsche Richtung', topic='Policy / Troubleshooting', level='Mittel',
    duration='20 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Lab 32'], tools=['Traffic Inspector (Abschnitt Angewandte Policy)', 'CLI: show zoning-rule, show zoning-filter'],
    goals=['Einen vorhandenen, aber falschen Contract analysieren statt einen neuen zu bauen',
           'Zwei unabhängige Fehler in derselben Freigabe nacheinander finden'],
    intro='Ein Kollege hat für die Anwendung auf **app1** (HTTPS, tcp/443) eine Freigabe von **web1** gebaut: den Contract '
          '**web-to-app-https**. Trotzdem meldet das Ticket: „web1 erreicht app1 per HTTPS nicht.“',
    requirements=['web1 erreicht app1 per HTTPS (TCP 443).',
                  'Die vorhandene Freigabe wird repariert; es entsteht kein zusätzlicher Contract.',
                  'Least Privilege: Web → App nur tcp/443, App baut keine Verbindungen zu Web auf.'],
    limits=['Contracts sind zustandslos; die Antwort braucht die umgekehrte Regel des Subjects.'],
    hints=['**Konzept:** Eine Freigabe kann an zwei Stellen falsch sein: *was* sie erlaubt (Filter) und *in welche Richtung* (Rollen).',
           '**Ebene:** Policy. Der Traffic Inspector zeigt für web1 → app1 tcp/443 die Entscheidung der Anfrage. '
           '`show zoning-rule` zeigt, welche EPG (pcTag) als Quelle eingetragen ist.',
           '**Prüfschritte:** Welchen Ziel-Port hat der Filter im Contract? Welche EPG ist Consumer, welche Provider? Behebe einen '
           'Fehler, teste erneut – der zweite bleibt sichtbar.',
           '**Lösung:** Filter-Entry auf Ziel-Port 443 ändern. Rollen tauschen: Web konsumiert, App stellt bereit '
           '(alte Beziehungen löschen).'],
    cause='Zwei Fehler: Filter auf Port 8443 statt 443, und die Rollen sind vertauscht (Web Provider, App Consumer).',
    config=[SERVER_ACCESS, shop_tenant(), BROKEN35], hosts=[WEB32, APP32], tasks=[],
    checks=[check('web1 → app1 HTTPS (TCP 443) funktioniert', 'traffic', src='web1', dst='app1', proto='tcp', port=443, expect=True),
            check('Die vorhandene Freigabe web-to-app-https ist im Einsatz', 'exists', dn='uni/tn-Shop/ap-Webshop/epg-Web/rscons-web-to-app-https'),
            check('Kein zusätzlicher Contract (höchstens einer im Tenant)', 'class', cls='vzBrCP', under='uni/tn-Shop/', max=1, category='security'),
            check('Least Privilege Web → App: nur tcp/443', 'exposure', src='web1', dst='app1', allow=['tcp/443'], category='security'),
            check('Least Privilege App → Web: keine neuen Verbindungen', 'exposure', src='app1', dst='web1', allow=[], category='security'),
            check('web1 → app1 SSH bleibt blockiert', 'traffic', src='web1', dst='app1', proto='tcp', port=22, expect=False,
                  reason='POLICY_', category='security')],
    questions=[{'id': 'q1', 'q': 'Warum funktionierte HTTPS auch nicht, nachdem nur der Port auf 443 korrigiert war?',
                'options': ['Weil die Rollen vertauscht waren: Die Regel erlaubt Verbindungen von App zu Web', 'Weil der Dienst nicht lief',
                            'Weil ein Neustart nötig ist', 'Weil der Filter EtherType unspecified brauchte'],
                'answer': 0, 'explain': 'Der Consumer baut auf. Mit Web als Provider passt die Anfrage von web1 (Ziel-Port 443) nur auf die '
                                        'umgekehrte Regel – und die verlangt Quell-Port 443.'}],
    solution='Filter-Entry: `POST /api/mo/uni/tn-Shop/flt-https/e-https.json` mit `{"vzEntry":{"attributes":{"dFromPort":"443","dToPort":"443"}}}`. '
             'Rollen: an der EPG Web `fvRsProv` löschen und `fvRsCons` anlegen, an der EPG App umgekehrt.')


# ----------------------------------------------------------------------------
# Lab 36 - Endpoint Move nachvollziehen
# ----------------------------------------------------------------------------
APP2 = host('app2', '00:50:56:10:20:12', '10.10.20.12/24', '10.10.20.1', 120, [[L102, 'eth1/7']], descr='Applikationsserver (umgezogen)')
PCX = host('pc-x', '00:50:56:66:00:01', '10.10.20.99/24', '10.10.20.1', 120, [[L101, 'eth1/6']], descr='Notebook am frei gewordenen Port')
OLD36 = mo('fvTenant', {'name': 'Shop'}, mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'App'},
           mo('fvRsPathAtt', {'tDn': path(101, 'eth1/6'), 'encap': 'vlan-120', 'mode': 'regular'}))))
lab(id='36-endpoint-move', title='36 Endpoint Move nachvollziehen', topic='Endpoints / Troubleshooting', level='Mittel',
    duration='25 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Lab 33'], tools=['EP Tracker mit Endpoint-Verlauf', 'Traffic Inspector', 'Faults der EPG', 'CLI: show endpoint'],
    goals=['Den Endpoint-Verlauf lesen: wo war ein Host, wo ist er jetzt', 'Verstehen, dass ACI Endpoints dort lernt, wo ihr Verkehr ankommt',
           'Alte Port-Bindungen nach einem Umzug als Sicherheitsrisiko erkennen'],
    intro='Gestern Abend wurde der Applikationsserver **app2** (10.10.20.12, VLAN 120, EPG **App**) in ein anderes Rack umgebaut. '
          'Seitdem meldet das Ticket: „web1 erreicht app2 nicht mehr auf TCP 8080.“ An app2 selbst wurde nichts geändert.\n\n'
          'Finde heraus, wo app2 vorher war und wo er jetzt angeschlossen ist.',
    requirements=['web1 erreicht app2 wieder auf TCP 8080.',
                  'app2 wird an seinem neuen Anschluss in der EPG App gelernt; app1 bleibt erreichbar.',
                  'Nach dem Umzug darf am alten Anschluss niemand mehr Zugang zur EPG App bekommen.'],
    limits=['Der Verlauf vor dem Lab-Start ist vorgegeben (Szenario). Neue Einträge entstehen, sobald du etwas änderst.',
            'Event-Codes S9101 bis S9103 sind simulator-spezifisch.'],
    hints=['**Konzept:** Die ACI lernt einen Endpoint dort, wo sein Verkehr ankommt – auf einem Port mit einer Bindung an die EPG. '
           'Zieht ein Server um, muss der neue Port zur EPG gehören. Was passiert mit der alten Bindung?',
           '**Ebene:** Endpoint-Zuordnung und Port-Bindungen der EPG App. Der EP Tracker zeigt den Verlauf von app2.',
           '**Prüfschritt:** EP Tracker: Suche nach „app2“ – wo wurde er zuletzt gelernt? Simulation > Topologie & Hosts: Wo hängt app2 '
           'jetzt? Danach: Wer ist heute am alten Port gelernt (`show endpoint` auf dem Leaf)?',
           '**Lösung:** An der EPG App einen Static Port für leaf102 eth1/7 mit vlan-120 anlegen und den alten Static Port '
           'leaf101 eth1/6 löschen. Sonst landet jedes Gerät, das dort mit VLAN 120 sendet, in der EPG App.'],
    cause='app2 hängt jetzt an leaf102 eth1/7, die EPG App hat dort keine Bindung (EP_NOT_LEARNED). Die alte Bindung leaf101 eth1/6 '
          'besteht weiter – dort ist inzwischen ein fremdes Notebook in der EPG App gelandet.',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True), OLD36], hosts=[WEB1, APP1, APP2, PCX], tasks=[],
    ephist={'app2': [{'ts': '2026-10-27T09:12:44.000+00:00', 'event': 'learned', 'where': 'leaf101 eth1/6', 'epg': 'uni/tn-Shop/ap-Webshop/epg-App',
                      'encap': 'vlan-120', 'detail': ''},
                     {'ts': '2026-10-27T18:40:02.000+00:00', 'event': 'linkdown', 'where': '-', 'epg': None, 'encap': None, 'detail': 'LINK_DOWN'},
                     {'ts': '2026-10-27T18:40:02.000+00:00', 'event': 'lost', 'where': 'leaf101 eth1/6', 'epg': 'uni/tn-Shop/ap-Webshop/epg-App',
                      'encap': None, 'detail': 'leaf101 eth1/6: kein Link'},
                     {'ts': '2026-10-27T19:05:31.000+00:00', 'event': 'linkup', 'where': '-', 'epg': None, 'encap': None, 'detail': ''}],
            'pc-x': [{'ts': '2026-10-28T08:05:10.000+00:00', 'event': 'learned', 'where': 'leaf101 eth1/6', 'epg': 'uni/tn-Shop/ap-Webshop/epg-App',
                      'encap': 'vlan-120', 'detail': ''}]},
    checks=[check('app2 in EPG App gelernt', 'endpoint', host='app2', epg='uni/tn-Shop/ap-Webshop/epg-App'),
            check('web1 → app2 TCP 8080', 'traffic', src='web1', dst='app2', proto='tcp', port=8080, expect=True),
            check('web1 → app1 TCP 8080 funktioniert weiterhin', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('Am alten Anschluss kommt niemand mehr in die EPG App', 'endpoint', host='pc-x', epg='uni/tn-Shop/ap-Webshop/epg-App',
                  category='security', expect=False)],
    questions=[{'id': 'q1', 'q': 'Warum wurde app2 nach dem Umbau nicht mehr gelernt, obwohl VLAN und IP gleich blieben?',
                'options': ['Der neue Port hat keine Bindung an die EPG App', 'app2 brauchte eine neue IP', 'Der Contract galt nur für den alten Port',
                            'Endpoints werden nur einmal pro Tag gelernt'],
                'answer': 0, 'explain': 'Die EPG-Zuordnung hängt an Port und VLAN. Ein neuer Port braucht eine eigene Bindung.'},
               {'id': 'q2', 'q': 'Warum ist die alte Bindung gefährlich?',
                'options': ['Sie verbraucht zu viel TCAM', 'Jedes Gerät, das dort mit VLAN 120 sendet, landet in der EPG App und erbt ihre Freigaben',
                            'Sie verhindert das Lernen am neuen Port', 'Sie ist nicht gefährlich'],
                'answer': 1, 'explain': 'Genau das ist pc-x passiert: Das Notebook ist in der EPG App gelandet und könnte deren Contracts nutzen.'}],
    solution='`POST /api/mo/uni/tn-Shop/ap-Webshop/epg-App.json` mit `' + json.dumps(mo('fvAEPg', {},
        mo('fvRsPathAtt', {'tDn': path(102, 'eth1/7'), 'encap': 'vlan-120'}),
        mo('fvRsPathAtt', {'tDn': path(101, 'eth1/6'), 'status': 'deleted'}))) + '`')

# ----------------------------------------------------------------------------
# Lab 37 - Interface-Ausfall oder Policy-Drop?
# ----------------------------------------------------------------------------
WEB3 = dict(host('web3', '00:50:56:10:10:13', '10.10.10.13/24', '10.10.10.1', 110, [[L101, 'eth1/7']], descr='Webserver'), linkdown=True)
START37 = [mo('fvTenant', {'name': 'Shop'}, mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'},
              mo('fvRsPathAtt', {'tDn': path(101, 'eth1/7'), 'encap': 'vlan-110', 'mode': 'regular'})))),
           mo('fabricInst', {}, mo('fabricOOServicePol', {}, mo('fabricRsOosPath', {'tDn': path(102, 'eth1/2')})))]
SOL37 = mo('fvTenant', {'name': 'Shop'},
           filt('ssh', {'name': 'ssh', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '22', 'dToPort': '22'}),
           contract('mgmt-ssh-web', ['ssh']),
           mo('fvAp', {'name': 'Webshop'},
              mo('fvAEPg', {'name': 'Web'}, mo('fvRsProv', {'tnVzBrCPName': 'mgmt-ssh-web'})),
              mo('fvAEPg', {'name': 'Mgmt'}, mo('fvRsCons', {'tnVzBrCPName': 'mgmt-ssh-web'}))))
lab(id='37-link-or-policy', title='37 Interface-Ausfall oder Policy-Drop?', topic='Fabric / Troubleshooting', level='Mittel',
    duration='25 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Labs 32 und 36'], tools=['Traffic Inspector', 'Fabric > Inventory (Interfaces, Disabled Interfaces)', 'EP Tracker',
                                           'CLI: show interface, show endpoint, show zoning-rule'],
    goals=['Physische Ursachen (Link, deaktivierter Port) von Policy-Drops unterscheiden', 'Nur beheben, was in der ACI liegt',
           'Eine Freigabe mit Least Privilege ergänzen'],
    intro='Drei Tickets kommen gleichzeitig rein. Alle Hosts sind richtig konfiguriert.\n\n'
          '- web1: leaf101 eth1/1, VLAN 110 · web3: leaf101 eth1/7, VLAN 110 (EPG Web)\n- app1: leaf102 eth1/2, VLAN 120 (EPG App)\n'
          '- jump1: leaf101 eth1/5, VLAN 140 (EPG Mgmt)',
    requirements=['Ticket 1: „web1 erreicht app1 nicht auf TCP 8080.“ – beheben.',
                  'Ticket 2: „jump1 kommt per SSH nicht auf web1.“ – beheben, jump1 darf nur SSH zu Web.',
                  'Ticket 3: „web3 ist nicht erreichbar.“ – Ursache klären. Liegt sie nicht in der ACI, nichts an der Konfiguration ändern '
                  'und den Befund für das Vor-Ort-Team notieren. Die automatische Abnahme prüft den Zustand des Anschlusses. Mit der ersten Verständnisfrage kannst du deine Diagnose selbst prüfen.'],
    limits=['Physische Ausfälle (Kabel, NIC) sind in der Simulation Ereignisse am Host (simulator-spezifisch).',
            'Disabled Interfaces werden wie beim APIC über die Out-of-Service-Policy (fabricRsOosPath) modelliert.'],
    hints=['**Konzept:** Bevor man an Contracts dreht: Ist der Host überhaupt gelernt, und hat sein Port Link? Ein Policy-Drop setzt '
           'einen gelernten Endpoint voraus.',
           '**Ebene:** Der Reason Code im Traffic Inspector trennt die Fälle: LINK_DOWN und PORT_ADMIN_DOWN sind physisch, POLICY_* ist '
           'die Policy.',
           '**Prüfschritte:** Ticket 1: Traffic-Test web1 → app1 TCP 8080 und Fabric > Inventory > Disabled Interfaces. Ticket 2: '
           'Traffic-Test jump1 → web1 TCP 22, Abschnitt Angewandte Policy. Ticket 3: Traffic-Test web1 → web3 und EP Tracker web3.',
           '**Lösung:** Ticket 1: leaf102 eth1/2 wieder aktivieren (Disabled Interface entfernen). Ticket 2: Filter ssh (tcp/22) und Contract, '
           'Web stellt bereit, Mgmt konsumiert. Ticket 3: kein Link am Port (Kabel/NIC) – außerhalb der ACI, Vor-Ort-Team.'],
    cause='Ticket 1: Port leaf102 eth1/2 ist deaktiviert (PORT_ADMIN_DOWN). Ticket 2: kein Contract zwischen Mgmt und Web '
          '(POLICY_IMPLICIT_DENY). Ticket 3: kein Link am Port von web3 (LINK_DOWN).',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True, with_mgmt=True)] + START37, hosts=[WEB1, APP1, JUMP1, WEB3], tasks=[],
    checks=[check('Ticket 1: web1 → app1 TCP 8080', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('Ticket 2: jump1 → web1 SSH', 'traffic', src='jump1', dst='web1', proto='tcp', port=22, expect=True),
            check('Least Privilege jump1 → Web: nur SSH', 'exposure', src='jump1', dst='web1', allow=['tcp/22'], category='security'),
            check('Ticket 3: Fehlerort am Anschluss von web3 bleibt nachvollziehbar', 'traffic', src='web1', dst='web3',
                  proto='icmp', expect=False, reason='LINK_DOWN'),
            check('Web baut keine Verbindungen zu jump1 auf', 'exposure', src='web1', dst='jump1', allow=[], category='security')],
    questions=[{'id': 'q1', 'q': 'Ticket 3: Was ist die Ursache bei web3?',
                'options': ['Fehlender Contract zwischen Web und Web', 'Kein Link am Leaf-Port (Kabel oder NIC) – außerhalb der ACI-Konfiguration',
                            'Der Port ist in der ACI deaktiviert', 'Das VLAN fehlt im Pool'],
                'answer': 1, 'explain': 'Der Traffic Inspector meldet LINK_DOWN: Der Port hat keinen Link. web1 und web3 sind in derselben EPG, '
                                        'ein Contract wäre nicht nötig.'},
               {'id': 'q2', 'q': 'Ticket 1: Woran erkennst du, dass es kein Policy-Problem war?',
                'options': ['Der Test endet beim Ziel-Endpoint mit PORT_ADMIN_DOWN, die Policy wird gar nicht geprüft',
                            'An einem Fault F0467', 'Der Contract fehlte', 'Gar nicht'],
                'answer': 0, 'explain': 'Ohne gelernten Endpoint kommt die Policy-Entscheidung nicht zustande. Die Tabelle „Angewandte Policy“ bleibt leer.'}],
    solution='Ticket 1: `POST /api/mo/uni/fabric/outofsvc.json` mit `{"fabricOOServicePol":{"attributes":{},"children":[{"fabricRsOosPath":'
             '{"attributes":{"tDn":"topology/pod-1/paths-102/pathep-[eth1/2]","status":"deleted"}}}]}}`.\n\nTicket 2: `' + json.dumps(SOL37) + '`')


# ----------------------------------------------------------------------------
# Lab 38 - Intra-EPG Isolation und Intra-EPG-Contract
# ----------------------------------------------------------------------------
WEB2B = mo('fvTenant', {'name': 'Shop'}, mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'},
           mo('fvRsPathAtt', {'tDn': path(102, 'eth1/3'), 'encap': 'vlan-110', 'mode': 'regular'}))))
SOL38 = mo('fvTenant', {'name': 'Shop'},
           filt('cluster-sync', {'name': 'sync', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '9100', 'dToPort': '9100'}),
           contract('web-intra', ['cluster-sync']),
           mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'}, mo('fvRsIntraEpg', {'tnVzBrCPName': 'web-intra'}))))
lab(id='38-intra-epg', title='38 Innerhalb einer EPG einschränken', topic='Policy / Mikrosegmentierung', level='Mittel',
    duration='20 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 33 und 32'], tools=['EPG > Policy (Intra EPG Isolation)', 'EPG > Contracts', 'Traffic-Test'],
    goals=['Verstehen, dass eine EPG ohne weitere Maßnahmen intern alles erlaubt',
           'Zwei Werkzeuge vergleichen: alles verbieten oder gezielt erlauben', 'Laterale Bewegung innerhalb einer Gruppe begrenzen'],
    intro='In der EPG **Web** laufen zwei Webserver: **web1** (leaf101 eth1/1) und **web2** (leaf102 eth1/3). Sie gleichen ihre Sitzungen '
          'über **TCP 9100** ab. Die Security-Abteilung möchte, dass ein kompromittierter Webserver den anderen nicht angreifen kann.\n\n'
          'Teste web1 → web2 auf TCP 22: Im Moment ist alles offen.',
    requirements=['web1 und web2 erreichen sich gegenseitig auf **TCP 9100**.',
                  'Sonst ist zwischen den Webservern nichts erlaubt – kein SSH, kein Ping.',
                  'Beide bleiben in der EPG Web; web1 erreicht app1 weiterhin auf TCP 8080.'],
    limits=['Regeln für Verkehr innerhalb einer EPG erscheinen in diesem Simulator nicht in `show zoning-rule`.',
            'Werden Isolation und ein Contract für die EPG kombiniert, wertet der Simulator den Contract. Das Zusammenspiel ist nicht '
            'gegen die Cisco-Dokumentation geprüft.'],
    hints=['**Konzept:** Innerhalb einer EPG ist ohne weitere Konfiguration alles erlaubt. Es gibt zwei Werkzeuge: alles innerhalb der '
           'EPG verbieten – oder genau festlegen, was innerhalb der EPG erlaubt ist.',
           '**Beteiligte Objekte:** Die EPG-Option *Intra EPG Isolation* (verbietet alles) und der **Intra-EPG Contract** an der EPG '
           '(erlaubt nur, was seine Filter zulassen). Dazu ein Filter für TCP 9100.',
           '**Prüfschritt:** Probiere zuerst nur *Intra EPG Isolation: Enforced* – was passiert mit TCP 9100? Danach im Traffic Inspector '
           'auf den Code achten: POLICY_INTRA_EPG_ISOLATION oder POLICY_INTRA_EPG_CONTRACT_DENY.',
           '**Lösung:** Filter tcp/9100 → Contract (z. B. web-intra) → an der EPG Web als *Intra-EPG Contract* hinzufügen. Isolation '
           'allein reicht nicht, weil sie auch TCP 9100 verbietet.'],
    cause='Ohne Isolation und ohne Intra-EPG-Contract ist innerhalb der EPG Web alles erlaubt (POLICY_SAME_EPG).',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True), WEB2B], hosts=[WEB1, WEB2, APP1], tasks=[],
    checks=[check('web1 → web2 TCP 9100', 'traffic', src='web1', dst='web2', proto='tcp', port=9100, expect=True),
            check('web2 → web1 TCP 9100', 'traffic', src='web2', dst='web1', proto='tcp', port=9100, expect=True),
            check('web2 bleibt in der EPG Web', 'endpoint', host='web2', epg='uni/tn-Shop/ap-Webshop/epg-Web'),
            check('web1 → app1 TCP 8080 weiterhin', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('web1 → web2 SSH durch die Policy blockiert', 'traffic', src='web1', dst='web2', proto='tcp', port=22, expect=False,
                  reason='POLICY_', category='security'),
            check('Least Privilege web1 → web2: nur TCP 9100', 'exposure', src='web1', dst='web2', allow=['tcp/9100'], category='security'),
            check('Least Privilege web2 → web1: nur TCP 9100', 'exposure', src='web2', dst='web1', allow=['tcp/9100'], category='security')],
    questions=[{'id': 'q1', 'q': 'Was ist der Unterschied zwischen Intra EPG Isolation und einem Intra-EPG Contract?',
                'options': ['Isolation verbietet allen Verkehr innerhalb der EPG, der Contract erlaubt gezielt einzelne Dienste',
                            'Beides ist dasselbe', 'Isolation gilt nur für ICMP', 'Der Contract gilt nur zwischen verschiedenen EPGs'],
                'answer': 0, 'explain': 'Isolation ist ein Ein/Aus-Schalter. Der Intra-EPG Contract macht die EPG zur Whitelist für Verkehr innerhalb der Gruppe.'},
               {'id': 'q2', 'q': 'Warum nicht einfach jeden Webserver in eine eigene EPG legen?',
                'options': ['Das geht technisch nicht', 'Die Gruppe hat dieselbe Rolle und dieselben Freigaben nach außen – getrennte EPGs '
                            'verdoppeln Contracts und Pflege', 'EPGs dürfen nur einen Endpoint haben', 'Weil dann das VLAN fehlt'],
                'answer': 1, 'explain': 'Die EPG beschreibt die Rolle. Intra-EPG-Regeln begrenzen die Gruppe intern, ohne das Rollenmodell aufzubrechen.'}],
    solution='`POST /api/mo/uni.json` mit `' + json.dumps(SOL38) + '`')

# ----------------------------------------------------------------------------
# Lab 39 - Preferred Group
# ----------------------------------------------------------------------------
lab(id='39-preferred-group', title='39 Preferred Group für eine Migration', topic='Policy / Contracts', level='Mittel',
    duration='20 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 04'], tools=['VRF > EPG Collection for VRF', 'EPG > Policy', 'Traffic-Test'],
    goals=['Eine Gruppe von EPGs ohne einzelne Contracts frei kommunizieren lassen', 'Erkennen, dass Nicht-Mitglieder geschützt bleiben',
           'Die Grenze zwischen „schnell funktionierend“ und Least Privilege bewusst ziehen'],
    intro='Der Webshop wird aus einem alten Netz migriert. Welche Ports Web und App untereinander brauchen, weiß noch niemand – für die '
          'Übergangszeit sollen sie sich frei erreichen. Die EPG **Mgmt** mit **jump1** bleibt dagegen streng getrennt.',
    requirements=['web1 und app1 erreichen sich gegenseitig auf allen Ports, ohne dass dafür Contracts angelegt werden.',
                  'Mgmt bleibt außen vor: Web und App erreichen jump1 nicht, jump1 erreicht Web und App nicht.',
                  'Die Policy im VRF bleibt eingeschaltet (kein VRF-weites „alles erlauben“).'],
    limits=['Prioritäten zwischen Preferred Group, vzAny und EPG-Contracts sind vereinfacht.'],
    hints=['**Konzept:** Es gibt eine Mitgliedschaft auf VRF-Ebene: Mitglieder sprechen untereinander ohne Contract, für Nicht-Mitglieder '
           'gilt weiter das Whitelist-Modell.',
           '**Beteiligte Objekte:** Die Einstellung *Preferred Group Member* am VRF (*EPG Collection for VRF*) und an jeder EPG.',
           '**Prüfschritt:** Nach dem Einschalten am VRF web1 → app1 testen – noch blockiert? Dann fehlt die Mitgliedschaft der EPGs. '
           'Im Traffic Inspector heißt der Code danach POLICY_PREFERRED_GROUP.',
           '**Lösung:** VRF Prod → EPG Collection for VRF → Preferred Group Member *Enabled*. EPGs Web und App → *Preferred Group Member: '
           'Include*. Mgmt bleibt *Exclude*.'],
    cause='Zwischen den EPGs gibt es keine Contracts und keine Preferred Group: alles Implicit Deny.',
    config=[SERVER_ACCESS, shop_tenant(with_mgmt=True)], hosts=[WEB1, APP1, JUMP1], tasks=[],
    checks=[check('web1 → app1 TCP 1433', 'traffic', src='web1', dst='app1', proto='tcp', port=1433, expect=True),
            check('app1 → web1 TCP 22', 'traffic', src='app1', dst='web1', proto='tcp', port=22, expect=True),
            check('web1 → app1 Ping', 'traffic', src='web1', dst='app1', proto='icmp', expect=True),
            check('Ohne Contracts gelöst', 'class', cls='vzBrCP', under='uni/tn-Shop/', max=0),
            check('Policy im VRF Prod bleibt eingeschaltet', 'exists', dn='uni/tn-Shop/ctx-Prod', attrs={'pcEnfPref': 'enforced'}, category='security'),
            check('web1 → jump1 durch die Policy blockiert', 'traffic', src='web1', dst='jump1', proto='icmp', expect=False, reason='POLICY_', category='security'),
            check('Least Privilege jump1 → App: nichts', 'exposure', src='jump1', dst='app1', allow=[], category='security')],
    questions=[{'id': 'q1', 'q': 'Was gilt für eine EPG, die nicht Mitglied der Preferred Group ist?',
                'options': ['Sie braucht weiterhin Contracts – zu Mitgliedern wie zu anderen', 'Sie darf alles', 'Sie wird isoliert, auch intern',
                            'Sie verliert ihre Endpoints'],
                'answer': 0, 'explain': 'Die Preferred Group öffnet nur zwischen Mitgliedern.'},
               {'id': 'q2', 'q': 'Warum ist die Preferred Group nur eine Übergangslösung?',
                'options': ['Sie ist langsam', 'Zwischen den Mitgliedern gilt kein Least Privilege mehr – das widerspricht dem Whitelist-Modell',
                            'Sie funktioniert nur 30 Tage', 'Sie kostet Lizenzen'],
                'answer': 1, 'explain': 'Sie ist praktisch für Migrationen. Danach sollten die benötigten Flüsse als Contracts gebaut werden.'}],
    solution='`POST /api/mo/uni/tn-Shop.json` mit `' + json.dumps(mo('fvTenant', {}, mo('fvCtx', {'name': 'Prod'}, mo('vzAny', {'prefGrMemb': 'enabled'})),
        mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web', 'prefGrMemb': 'include'}), mo('fvAEPg', {'name': 'App', 'prefGrMemb': 'include'})))) + '`')

# ----------------------------------------------------------------------------
# Lab 40 - IT-/OT-Segmentierung (didaktisches Beispiel)
# ----------------------------------------------------------------------------
OT_HOSTS = [host('eng1', '00:50:56:50:10:11', '10.50.10.11/24', '10.50.10.1', 150, [[L101, 'eth1/1']], descr='Engineering-Workstation'),
            host('scada1', '00:50:56:50:20:11', '10.50.20.11/24', '10.50.20.1', 160, [[L101, 'eth1/2']], descr='SCADA-/HMI-Server'),
            host('plc1', '00:50:56:50:30:11', '10.50.30.11/24', '10.50.30.1', 170, [[L102, 'eth1/1']], descr='Steuerung Linie 1'),
            host('plc2', '00:50:56:50:30:12', '10.50.30.12/24', '10.50.30.1', 170, [[L102, 'eth1/2']], descr='Steuerung Linie 2'),
            host('mon1', '00:50:56:50:40:11', '10.50.40.11/24', '10.50.40.1', 180, [[L101, 'eth1/3']], descr='Monitoring'),
            host('adm1', '00:50:56:50:50:11', '10.50.50.11/24', '10.50.50.1', 190, [[L101, 'eth1/4']], descr='Admin-Jump-Host')]
for h_, svc in zip(OT_HOSTS, (['tcp/22', 'udp/161'], ['tcp/22', 'tcp/443', 'udp/161'], ['tcp/502', 'tcp/44818', 'udp/161'],
                              ['tcp/502', 'tcp/44818', 'udp/161'], ['tcp/22'], ['tcp/22'])):
    h_['services'] = svc
OT_TENANT = mo('fvTenant', {'name': 'Werk'}, mo('fvCtx', {'name': 'OT'}),
               bd('BD-ENG', 'OT', '10.50.10.1/24'), bd('BD-SCADA', 'OT', '10.50.20.1/24'), bd('BD-PLC', 'OT', '10.50.30.1/24'),
               bd('BD-MON', 'OT', '10.50.40.1/24'), bd('BD-MGMT', 'OT', '10.50.50.1/24'),
               mo('fvAp', {'name': 'Linie1'},
                  epg('ENG', 'BD-ENG', ports=[(path(101, 'eth1/1'), 150)]), epg('SCADA', 'BD-SCADA', ports=[(path(101, 'eth1/2'), 160)]),
                  epg('PLC', 'BD-PLC', ports=[(path(102, 'eth1/1'), 170), (path(102, 'eth1/2'), 170)]),
                  epg('MON', 'BD-MON', ports=[(path(101, 'eth1/3'), 180)]), epg('MGMT', 'BD-MGMT', ports=[(path(101, 'eth1/4'), 190)])))
SOL40 = mo('fvTenant', {'name': 'Werk'},
           filt('modbus', {'name': 'modbus', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '502', 'dToPort': '502'}),
           filt('enip', {'name': 'enip', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '44818', 'dToPort': '44818'}),
           filt('snmp', {'name': 'snmp', 'etherT': 'ip', 'prot': 'udp', 'dFromPort': '161', 'dToPort': '161'}),
           filt('ssh', {'name': 'ssh', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '22', 'dToPort': '22'}),
           contract('scada-to-plc', ['modbus']), contract('eng-to-plc', ['enip']),
           contract('monitoring', ['snmp', 'icmp']), contract('admin-ssh', ['ssh']),
           mo('fvAp', {'name': 'Linie1'},
              mo('fvAEPg', {'name': 'SCADA'}, mo('fvRsCons', {'tnVzBrCPName': 'scada-to-plc'}), mo('fvRsProv', {'tnVzBrCPName': 'monitoring'}),
                 mo('fvRsProv', {'tnVzBrCPName': 'admin-ssh'})),
              mo('fvAEPg', {'name': 'ENG'}, mo('fvRsCons', {'tnVzBrCPName': 'eng-to-plc'}), mo('fvRsProv', {'tnVzBrCPName': 'monitoring'}),
                 mo('fvRsProv', {'tnVzBrCPName': 'admin-ssh'})),
              mo('fvAEPg', {'name': 'PLC', 'pcEnfPref': 'enforced'}, mo('fvRsProv', {'tnVzBrCPName': 'scada-to-plc'}),
                 mo('fvRsProv', {'tnVzBrCPName': 'eng-to-plc'}), mo('fvRsProv', {'tnVzBrCPName': 'monitoring'})),
              mo('fvAEPg', {'name': 'MON'}, mo('fvRsCons', {'tnVzBrCPName': 'monitoring'})),
              mo('fvAEPg', {'name': 'MGMT'}, mo('fvRsCons', {'tnVzBrCPName': 'admin-ssh'}))))
lab(id='40-it-ot-segmentation', title='40 IT-/OT-Segmentierung einer Fertigungslinie', topic='Policy / Praxis', level='Fortgeschritten',
    duration='60 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Labs 32, 34 und 38'], tools=['Tenant Werk > Contracts', 'EPG > Policy', 'Traffic Inspector', 'Testmatrix (Simulation)'],
    goals=['Eine Kommunikationsmatrix in Contracts übersetzen', 'Monitoring-Zugriffe von administrativen Zugriffen trennen',
           'Laterale Kommunikation verhindern – auch innerhalb einer Zone', 'Zeigen, dass „alles funktioniert“ nicht Least Privilege ist'],
    intro='Eine Fertigungslinie im Tenant **Werk** (VRF **OT**) hat fünf Zonen, jede als eigene EPG mit eigener Bridge Domain:\n\n'
          '- **ENG**: eng1, Engineering-Workstation\n- **SCADA**: scada1, SCADA-/HMI-Server\n- **PLC**: plc1, plc2, Steuerungen\n'
          '- **MON**: mon1, Monitoring\n- **MGMT**: adm1, Admin-Jump-Host\n\nIm Moment darf keine Zone mit einer anderen sprechen.',
    requirements=['SCADA → PLC: **Modbus/TCP** (tcp/502).',
                  'ENG → PLC: **EtherNet/IP** (tcp/44818) für die Programmierung.',
                  'MON → ENG, SCADA und PLC: **SNMP** (UDP/161) und **Ping**. Alle anderen Dienste bleiben gesperrt. Leserechte für SNMP setzt der Agent am Ziel durch. Der Fabric-Filter unterscheidet GET und SET auf UDP/161 nicht.',
                  'MGMT → ENG und SCADA: **SSH** (tcp/22). Kein direkter Zugriff von MGMT auf die Steuerungen.',
                  'Keine laterale Kommunikation: Die Steuerungen sprechen nicht miteinander, bauen keine Verbindungen auf, ENG und SCADA '
                  'sprechen nicht miteinander.',
                  'Alles andere bleibt zu.'],
    limits=['**Didaktisches Beispiel ohne Sicherheits- oder Verfügbarkeitsgarantie.** Reale OT-Netze folgen einem Zonen- und '
            'Conduit-Modell (z. B. IEC 62443) und brauchen zusätzlich OT-Firewalls mit Protokollprüfung (z. B. Modbus-Funktionscodes). '
            'ACI-Filter prüfen nur Layer 3/4.',
            'Contracts sind zustandslos; ICMP erlaubt auch die Gegenrichtung (Ping der Steuerung zurück zum Monitoring).'],
    hints=['**Konzept:** Jede Zeile der Matrix ist ein gerichteter Fluss: Wer baut auf (Consumer), wer bietet an (Provider), welcher '
           'Dienst (Filter). Gleiche Dienste für mehrere Ziele lassen sich in einem Contract bündeln. Laterale Bewegung *innerhalb* einer '
           'Zone ist ein eigenes Thema (Lab 38).',
           '**Beteiligte Objekte:** Filter modbus, enip, snmp, ssh (Ping: Filter icmp aus common), vier Contracts nach Zweck, Consumer- und '
           'Provider-Beziehungen der fünf EPGs, Intra EPG Isolation für die EPG PLC.',
           '**Prüfschritt:** Baue zuerst die Funktion, prüfe dann jede verbotene Richtung: plc1 → plc2, plc1 → scada1, mon1 → scada1 TCP 22, '
           'adm1 → plc1, eng1 → scada1. Die Testmatrix (Simulation > Testmatrix) zeigt alle Zonen auf einen Blick.',
           '**Lösung:** Contracts scada-to-plc (modbus: SCADA konsumiert, PLC stellt bereit), eng-to-plc (enip: ENG konsumiert, PLC stellt '
           'bereit), monitoring (snmp + icmp: MON konsumiert, ENG, SCADA, PLC stellen bereit), admin-ssh (ssh: MGMT konsumiert, ENG und '
           'SCADA stellen bereit). EPG PLC: Intra EPG Isolation *Enforced*.'],
    cause='Ohne Contracts ist zwischen den Zonen alles blockiert, innerhalb der Zone PLC aber alles offen.',
    config=[SERVER_ACCESS, OT_TENANT], hosts=OT_HOSTS, tasks=[],
    checks=[check('SCADA → plc1 Modbus', 'traffic', src='scada1', dst='plc1', proto='tcp', port=502, expect=True),
            check('SCADA → plc2 Modbus', 'traffic', src='scada1', dst='plc2', proto='tcp', port=502, expect=True),
            check('ENG → plc1 EtherNet/IP', 'traffic', src='eng1', dst='plc1', proto='tcp', port=44818, expect=True),
            check('MON → plc2 SNMP', 'traffic', src='mon1', dst='plc2', proto='udp', port=161, expect=True),
            check('MON → SCADA SNMP', 'traffic', src='mon1', dst='scada1', proto='udp', port=161, expect=True),
            check('MON → ENG Ping', 'traffic', src='mon1', dst='eng1', proto='icmp', expect=True),
            check('MGMT → SCADA SSH', 'traffic', src='adm1', dst='scada1', proto='tcp', port=22, expect=True),
            check('MGMT → ENG SSH', 'traffic', src='adm1', dst='eng1', proto='tcp', port=22, expect=True),
            check('SCADA → PLC: nur Modbus', 'exposure', src='scada1', dst='plc1', allow=['tcp/502'], category='security'),
            check('ENG → PLC: nur EtherNet/IP', 'exposure', src='eng1', dst='plc2', allow=['tcp/44818'], category='security'),
            check('MON → PLC: nur SNMP und Ping', 'exposure', src='mon1', dst='plc1', allow=['udp/161', 'icmp'], category='security'),
            check('MON → SCADA: nur SNMP und Ping (kein SSH)', 'exposure', src='mon1', dst='scada1', allow=['udp/161', 'icmp'], category='security'),
            check('MGMT → SCADA: nur SSH', 'exposure', src='adm1', dst='scada1', allow=['tcp/22'], category='security'),
            check('MGMT → PLC: nichts', 'exposure', src='adm1', dst='plc1', allow=[], category='security'),
            check('Keine laterale Kommunikation plc1 → plc2', 'exposure', src='plc1', dst='plc2', allow=[], category='security'),
            check('Steuerung baut nichts zu SCADA auf', 'exposure', src='plc1', dst='scada1', allow=[], category='security'),
            check('ENG und SCADA getrennt (ENG → SCADA)', 'exposure', src='eng1', dst='scada1', allow=[], category='security'),
            check('ENG und SCADA getrennt (SCADA → ENG)', 'exposure', src='scada1', dst='eng1', allow=[], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum bekommen Monitoring und Administration getrennte Contracts?',
                'options': ['Weil ACI nur einen Filter pro Contract erlaubt', 'Damit ein kompromittiertes Monitoring keine Administrationsrechte hat '
                            '(SNMP lesen ≠ SSH)', 'Wegen der Performance', 'Das ist egal'],
                'answer': 1, 'explain': 'Trennung nach Zweck: Wer nur beobachten muss, bekommt keine Werkzeuge zum Ändern.'},
               {'id': 'q2', 'q': 'Warum Intra EPG Isolation für die Zone PLC?',
                'options': ['Damit eine kompromittierte Steuerung die andere nicht erreicht (laterale Bewegung)', 'Damit Modbus schneller ist',
                            'Weil sonst SCADA die Steuerungen nicht erreicht', 'Weil Steuerungen kein IP sprechen'],
                'answer': 0, 'explain': 'Zwischen Zonen schützen Contracts, innerhalb der Zone braucht es eine eigene Maßnahme.'},
               {'id': 'q3', 'q': 'Ein Kollege verbindet alle Zonen mit einem Contract „permit any“. Was stimmt?',
                'options': ['Alle Funktionstests sind grün, die Least-Privilege-Prüfungen scheitern', 'Nichts funktioniert mehr',
                            'Das ist Least Privilege, weil alles geht', 'ACI lehnt so einen Contract ab'],
                'answer': 0, 'explain': '„Alles funktioniert“ ist nicht dasselbe wie „nur das Nötige ist erlaubt“.'}],
    solution='`POST /api/mo/uni.json` mit `' + json.dumps(SOL40) + '`')


# ----------------------------------------------------------------------------
# Labs 41-43: L3Out-Diagnose und Change mit Snapshot
# ----------------------------------------------------------------------------
WAN_ACCESS = access('VLAN-Pool-WAN', 300, 399, 'L3Dom-WAN', 'AAEP-WAN', 'IPG-WAN', 'IntProf-Leaf103', 'wan', 48, 48, 'SwProf-Leaf103', 103, 103, l3=True)


def wan_shop(web_cons=True, bd_public=True, bd_l3out=True):
    """Funktionierendes L3Out WAN aus Lab 06 (OSPF, Routed Interface, External EPG 0.0.0.0/0) - mit Schaltern fuer gezielte Fehler."""
    return mo('fvTenant', {'name': 'Shop'},
              filt('https', {'name': 'https', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': 'https', 'dToPort': 'https'}),
              contract('web-to-internet', ['icmp', 'https']),
              bd('BD-Web', 'Prod', '10.10.10.1/24', 'public' if bd_public else 'private', 'WAN' if bd_l3out else None),
              mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-internet'}) if web_cons else None)),
              mo('l3extOut', {'name': 'WAN'}, mo('l3extRsEctx', {'tnFvCtxName': 'Prod'}),
                 mo('l3extRsL3DomAtt', {'tDn': 'uni/l3dom-L3Dom-WAN'}), mo('ospfExtP', {'areaId': '0.0.0.1'}),
                 mo('l3extLNodeP', {'name': 'border'},
                    mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-103', 'rtrId': '1.1.1.103'}),
                    mo('l3extLIfP', {'name': 'eth48'}, mo('ospfIfP', {}),
                       mo('l3extRsPathL3OutAtt', {'tDn': path(103, 'eth1/48'), 'ifInstT': 'l3-port', 'addr': '172.16.0.1/30', 'mtu': '1500'}))),
                 mo('l3extInstP', {'name': 'Internet'}, mo('l3extSubnet', {'ip': '0.0.0.0/0'}),
                    mo('fvRsProv', {'tnVzBrCPName': 'web-to-internet'}))))


lab(id='41-route-or-contract', title='41 Routingfehler oder fehlender Contract?', topic='External Routing / Troubleshooting', level='Fortgeschritten',
    duration='25 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Lab 06'], tools=['Traffic Inspector (Ziel: IP-Adresse)', 'CLI: show ip route vrf Shop:Prod auf leaf101 und leaf103, show zoning-rule',
                                    'Simulation > Externe Router'],
    goals=['Für externen Verkehr Routing und Policy als getrennte Prüfungen lesen', 'Verstehen, wie Routen vom Border Leaf zu den anderen Leafs kommen',
           'Den Contract zum External EPG richtig zuordnen'],
    intro='Das L3Out **WAN** zum Router **wan1** (leaf103 eth1/48, OSPF) ist gebaut, die Nachbarschaft steht. Trotzdem meldet das Ticket: '
          '„web1 kommt nicht ins Internet (8.8.8.8, Ping und HTTPS).“ app1 soll weiterhin keinen Internetzugang haben.',
    requirements=['web1 erreicht 8.8.8.8 per Ping und HTTPS.',
                  'app1 hat keinen Internetzugang – blockiert durch die Policy.',
                  'Die OSPF-Nachbarschaft zu wan1 bleibt stehen, das L3Out wird nicht neu gebaut.'],
    limits=['Der externe Router ist simuliert. Er kündigt eine Default Route an und kennt 8.8.8.0/24 und 1.1.1.0/24.'],
    hints=['**Konzept:** Für Verkehr nach außen prüft der Traffic Inspector nacheinander: Route auf dem Leaf der Quelle, Route auf dem '
           'Border Leaf, Klassifizierung im External EPG, Policy, Rückweg. Bei mehreren Fehlern siehst du immer den ersten.',
           '**Ebene:** Zuerst die Route auf leaf101 (dort hängt web1), danach die Policy zwischen der EPG Web und dem External EPG Internet.',
           '**Prüfschritte:** `show ip route vrf Shop:Prod` auf leaf103 und auf leaf101 vergleichen – warum kennt leaf101 die Route nicht? '
           'Danach im Traffic Inspector den Abschnitt *Angewandte Policy* lesen: Welche Beziehung hat die EPG Web zum Contract?',
           '**Lösung:** Fehler 1 (Routing): Es fehlt die BGP Route Reflector Policy (System > System Settings > BGP Route Reflector: '
           'Fabric-AS und die Spines als Route Reflector). Ohne MP-BGP verteilt der Border Leaf seine externen Routen nicht. '
           'Fehler 2 (Policy): Die EPG Web konsumiert den Contract web-to-internet nicht.'],
    cause='Zwei Fehler: keine BGP-Route-Reflector-Policy (ROUTE_MISSING auf leaf101), und die EPG Web konsumiert den Contract nicht (POLICY_IMPLICIT_DENY).',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True), WAN_ACCESS, wan_shop(web_cons=False)], hosts=[WEB1, APP1], routers=[wan_router], tasks=[],
    checks=[check('web1 → 8.8.8.8 Ping', 'traffic', src='web1', dst='8.8.8.8', proto='icmp', expect=True),
            check('web1 → 8.8.8.8 HTTPS', 'traffic', src='web1', dst='8.8.8.8', proto='tcp', port=443, expect=True),
            check('OSPF-Nachbarschaft zu wan1 steht', 'router', name='wan1', adj='FULL'),
            check('app1 → 8.8.8.8 durch die Policy blockiert', 'traffic', src='app1', dst='8.8.8.8', proto='icmp', expect=False,
                  reason='POLICY_', category='security'),
            check('Least Privilege web1 → Internet: nur Ping und HTTPS', 'exposure', src='web1', dst='8.8.8.8', allow=['icmp', 'tcp/443'],
                  category='security')],
    questions=[{'id': 'q1', 'q': 'Warum zeigte der Traffic Inspector zuerst einen Routingfehler und erst danach den Policy-Fehler?',
                'options': ['Die Prüfschritte laufen nacheinander; der erste Fehler beendet den Test', 'Der Policy-Fehler entstand erst durch die Reparatur',
                            'Routingfehler sind wichtiger', 'Der Simulator prüft Policy nur bei TCP'],
                'answer': 0, 'explain': 'Bei mehreren Fehlern zeigt der Test den ersten. Nach jeder Reparatur neu testen.'},
               {'id': 'q2', 'q': 'Warum kannte leaf101 die externe Route nicht, obwohl leaf103 sie per OSPF gelernt hatte?',
                'options': ['Externe Routen werden in der Fabric per MP-BGP verteilt – ohne Route Reflector nicht', 'leaf101 spricht kein OSPF',
                            'Der Contract fehlte', 'Die MTU war falsch'],
                'answer': 0, 'explain': 'Der Border Leaf redistribuiert in MP-BGP, die Spines reflektieren an alle Leafs.'}],
    solution='1. BGP Route Reflector: `' + json.dumps(BGP_TREE) + '`\n\n2. An der EPG Web `fvRsCons` mit `tnVzBrCPName=web-to-internet`.')

lab(id='42-return-path', title='42 Fehlender Rückweg', topic='External Routing / Troubleshooting', level='Fortgeschritten',
    duration='20 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Lab 41'], tools=['Traffic Inspector', 'Simulation > Externe Router (gelernte Routen)', 'CLI: show ip route vrf Shop:Prod'],
    goals=['Hinweg und Rückweg getrennt betrachten', 'Verstehen, wann die ACI ein BD-Subnetz nach außen ankündigt',
           'Nur ankündigen, was außen bekannt sein soll'],
    intro='Das L3Out **WAN** steht, die Route Reflector Policy ist da, der Contract für Web ins Internet auch. Das Ticket sagt: '
          '„Pakete von web1 gehen raus, aber es kommt nichts zurück.“',
    requirements=['web1 erreicht 8.8.8.8 per Ping und HTTPS.',
                  'Der WAN-Router kennt das Netz von web1 (10.10.10.0/24).',
                  'Das Netz der Applikationsserver (10.10.20.0/24) wird nicht nach außen angekündigt.'],
    limits=['Route Control (Route Maps) ist vereinfacht; ausgewertet werden der Subnetz-Scope und die Verknüpfung BD → L3Out.'],
    hints=['**Konzept:** Damit eine Antwort zurückkommt, muss der externe Router das Quellnetz kennen. Die ACI kündigt ein BD-Subnetz '
           'nur an, wenn man es ausdrücklich erlaubt.',
           '**Ebene:** Bridge Domain BD-Web: Scope des Subnetzes und Verknüpfung mit dem L3Out.',
           '**Prüfschritt:** Im Traffic Inspector ist der letzte Schritt rot. Unter *Simulation > Externe Router* stehen die Routen, die '
           'wan1 von der ACI gelernt hat. Welche Optionen hat das Subnetz von BD-Web?',
           '**Lösung:** Im BD-Web das Subnetz 10.10.10.1/24 auf *Advertised Externally* (Scope public) stellen und das L3Out **WAN** '
           'beim BD unter *Associated L3 Outs* eintragen. BD-App bleibt privat.'],
    cause='Das Subnetz von BD-Web ist privat und das BD ist nicht mit dem L3Out verknüpft: wan1 kennt keine Route zurück (RETURN_ROUTE_MISSING).',
    config=[SERVER_ACCESS, shop_tenant(with_contracts=True), WAN_ACCESS, wan_shop(bd_public=False, bd_l3out=False), BGP_TREE],
    hosts=[WEB1, APP1], routers=[wan_router], tasks=[],
    checks=[check('web1 → 8.8.8.8 Ping', 'traffic', src='web1', dst='8.8.8.8', proto='icmp', expect=True),
            check('web1 → 8.8.8.8 HTTPS', 'traffic', src='web1', dst='8.8.8.8', proto='tcp', port=443, expect=True),
            check('wan1 kennt 10.10.10.0/24', 'learned', router='wan1', prefix='10.10.10.0/24', expect=True),
            check('10.10.20.0/24 wird nicht angekündigt', 'learned', router='wan1', prefix='10.10.20.0/24', expect=False, category='security'),
            check('app1 bleibt ohne Internetzugang', 'traffic', src='app1', dst='8.8.8.8', proto='icmp', expect=False, category='security')],
    questions=[{'id': 'q1', 'q': 'Woran erkennst du im Traffic Inspector, dass es nicht am Hinweg liegt?',
                'options': ['Route, Klassifizierung und Policy sind grün, erst der Rückweg ist rot', 'Am Fault F0467', 'Am Verdict ALLOW', 'Gar nicht'],
                'answer': 0, 'explain': 'Der Test prüft den Rückweg als eigenen Schritt (RETURN_ROUTE_MISSING).'},
               {'id': 'q2', 'q': 'Warum nicht einfach alle BD-Subnetze nach außen ankündigen?',
                'options': ['Das geht technisch nicht', 'Was außen bekannt ist, ist erreichbar – nur ankündigen, was außen gebraucht wird',
                            'Das kostet Lizenzen', 'Weil OSPF nur ein Netz kann'],
                'answer': 1, 'explain': 'Auch Routing ist ein Teil von Least Privilege: unbekannte Netze sind schwerer angreifbar.'},
               {'id': 'q3', 'q': 'BD-App wäre „Advertised Externally“ und mit dem L3Out verknüpft, aber ohne Contract zum External EPG. Wird 10.10.20.0/24 angekündigt?',
                'options': ['Nein – ohne Contract ist die BD nicht auf dem Border Leaf aktiv', 'Ja, sofort', 'Nur per BGP', 'Nur wenn app1 sendet'],
                'answer': 0, 'explain': 'Die Ankündigung setzt voraus, dass die BD auf dem Border Leaf deployt ist – in der Regel durch den Contract zum External EPG.'}],
    solution='`POST /api/mo/uni/tn-Shop/BD-BD-Web.json` mit `' + json.dumps(mo('fvBD', {}, mo('fvSubnet', {'ip': '10.10.10.1/24', 'scope': 'public'}),
        mo('fvRsBDToOut', {'tnL3extOutName': 'WAN'}))) + '`')

CHG4711 = mo('fvTenant', {'name': 'Shop'},
             mo('vzFilter', {'name': 'https'}, mo('vzEntry', {'name': 'https', 'dFromPort': '8443', 'dToPort': '8443'})),
             mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Api'}, mo('fvRsBd', {'tnFvBDName': 'BD-App'}),
                                                 mo('fvRsCons', {'tnVzBrCPName': 'web-to-app-https'}))))
lab(id='43-change-snapshot', title='43 Change mit Snapshot absichern und zurückrollen', topic='Betrieb / Change', level='Mittel',
    duration='20 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 32'], tools=['Admin > Config Rollbacks', 'Admin > Import/Export oder REST-API', 'Traffic Inspector'],
    goals=['Vor einer Änderung einen Sicherungspunkt anlegen', 'Nach der Änderung die wichtigsten Flüsse testen',
           'Eine fehlerhafte Änderung vollständig zurückrollen'],
    intro='Der Webshop aus Lab 32 läuft: web1 → app1 HTTPS ist erlaubt, alles andere zu. Ein Kollege hat den Change **CHG-4711** '
          'vorbereitet. Im Dialogdurchlauf öffnest du Shop und bearbeitest zwei Objekte im selben Entwurf: Im Filter https bekommt der Eintrag https die Zielportgrenzen 8443 und 8443. Im Application Profile Webshop bekommt die neue EPG Api die BD-App und konsumiert web-to-app-https. Übernimm den Change wie geliefert und prüfe die Wirkung. Die REST-Variante lautet:\n\n`' + json.dumps(CHG4711) + '`',
    requirements=['Vor dem Change einen Sicherungspunkt der Konfiguration anlegen, Name beginnt mit **vor-CHG4711**.',
                  'Den Change genau wie vorbereitet einspielen.',
                  'Danach testen, ob web1 app1 weiterhin per HTTPS erreicht.',
                  'Ist der Change fehlerhaft, die Konfiguration vollständig auf den Sicherungspunkt zurücksetzen.'],
    limits=['Ein Config Rollback setzt wie beim APIC nur die Konfiguration zurück, nicht die simulierte Welt (Hosts, Router).',
            'Die Bewertung erkennt den eingespielten Change am Audit-Log, deshalb muss er über die REST-API oder die Oberfläche kommen.'],
    hints=['**Konzept:** Ein Change ohne Rückweg ist ein Risiko. Der APIC kann jederzeit Snapshots der Konfiguration anlegen und auf sie '
           'zurücksetzen.',
           '**Wo:** *Admin > Config Rollbacks*: „Create a snapshot now“ und „Rollback“. Den Change spielst du unter *Admin > Import/Export* '
           '(JSON-Datei) oder per REST ein.',
           '**Prüfschritt:** Nach dem Change: Traffic Inspector web1 → app1 TCP 443. Was hat der Change außer der neuen EPG noch verändert? '
           'Das Audit-Log (*System > History*) zeigt jede Änderung.',
           '**Lösung:** Snapshot vor-CHG4711 anlegen → Change per POST einspielen → HTTPS scheitert, weil der Change den Filter https auf '
           'Port 8443 ändert → Rollback auf vor-CHG4711. Die EPG Api verschwindet dabei mit, der Change muss korrigiert neu kommen.'],
    cause='Der Change ändert nebenbei den Filter https auf Port 8443.',
    config=[SERVER_ACCESS, shop_tenant(), SOL32], hosts=[WEB32, APP32], tasks=[],
    checks=[check('Sicherungspunkt vor-CHG4711 in diesem Lab angelegt', 'snapshot', prefix='vor-CHG4711'),
            check('Change CHG-4711 wurde eingespielt (Audit-Log)', 'audited', dn='uni/tn-Shop/flt-https/e-https', contains='8443'),
            check('web1 → app1 HTTPS funktioniert', 'traffic', src='web1', dst='app1', proto='tcp', port=443, expect=True),
            check('Change vollständig zurückgerollt (keine EPG Api)', 'class', cls='fvAEPg', under='uni/tn-Shop/ap-Webshop/epg-Api', expect=False),
            check('Least Privilege Web → App: nur tcp/443', 'exposure', src='web1', dst='app1', allow=['tcp/443'], category='security')],
    questions=[{'id': 'q1', 'q': 'Was stellt ein Config Rollback wieder her?',
                'options': ['Nur die Konfiguration – gelernte Endpoints und die Außenwelt bleiben', 'Alles inklusive der Server',
                            'Nur den letzten Befehl', 'Nur die Contracts'],
                'answer': 0, 'explain': 'Der Rollback spielt den Konfigurationsstand des Snapshots ein; der operative Zustand wird daraus neu berechnet.'},
               {'id': 'q2', 'q': 'Warum den Snapshot vor dem Change und nicht danach?',
                'options': ['Danach enthält er schon den Fehler', 'Weil der APIC danach keine Snapshots mehr erlaubt', 'Das ist egal', 'Wegen der Lizenz'],
                'answer': 0, 'explain': 'Der Sicherungspunkt muss den letzten guten Stand zeigen.'}],
    solution='1. *Admin > Config Rollbacks* → Snapshot **vor-CHG4711**.\n2. Change per `POST /api/mo/uni/tn-Shop.json`.\n'
             '3. Test web1 → app1 TCP 443 scheitert (Filter auf 8443).\n4. Rollback auf vor-CHG4711.')


# ----------------------------------------------------------------------------
# Lab 44 - Access-Diagnose: drei Server, drei Ursachen
# ----------------------------------------------------------------------------
WEB2_44 = host('web2', '00:50:56:10:10:12', '10.10.10.12/24', '10.10.10.1', 110, [[L102, 'eth1/3']], descr='zweiter Webserver')
DB1 = host('db1', '00:50:56:10:30:11', '10.10.30.11/24', '10.10.30.1', 250, [[L102, 'eth1/8']], descr='Datenbankserver (VLAN vom DB-Team vorgegeben)')
FOREIGN44 = host('pc-x', '00:50:56:66:00:09', '10.10.10.99/24', '10.10.10.1', 110, [[L101, 'eth1/9']], descr='unbekanntes Gerät am freien Port')
SHOP44 = mo('fvTenant', {'name': 'Shop'}, mo('fvCtx', {'name': 'Prod'}),
            bd('BD-Web', 'Prod', '10.10.10.1/24'), bd('BD-App', 'Prod', '10.10.20.1/24'), bd('BD-DB', 'Prod', '10.10.30.1/24'),
            filt('tcp-8080', {'name': 'tcp-8080', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '8080', 'dToPort': '8080'}),
            filt('pgsql', {'name': 'pgsql', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '5432', 'dToPort': '5432'}),
            contract('web-to-app', ['tcp-8080', 'icmp']), contract('app-to-db', ['pgsql']),
            mo('fvAp', {'name': 'Webshop'},
               epg('Web', 'BD-Web', ports=[(path(101, 'eth1/1'), 110), (path(102, 'eth1/3'), 111)], cons=['web-to-app']),
               epg('App', 'BD-App', dom=None, ports=[(path(102, 'eth1/2'), 120)], prov=['web-to-app'], cons=['app-to-db']),
               epg('DB', 'BD-DB', ports=[(path(102, 'eth1/8'), 250)], prov=['app-to-db'])))
SOL44 = [['uni/tn-Shop/ap-Webshop/epg-App', mo('fvAEPg', {}, mo('fvRsDomAtt', {'tDn': 'uni/phys-PhysDom-Server'}))],
         ['uni/tn-Shop/ap-Webshop/epg-Web', mo('fvAEPg', {}, mo('fvRsPathAtt', {'tDn': path(102, 'eth1/3'), 'encap': 'vlan-110'}))],
         ['uni/infra/vlanns-[VLAN-Pool-Server]-static', mo('fvnsVlanInstP', {}, mo('fvnsEncapBlk', {'from': 'vlan-250', 'to': 'vlan-250'}))]]
lab(id='44-access-diagnosis', title='44 Access-Diagnose: drei Server, drei Ursachen', topic='Access Policies / Troubleshooting',
    level='Mittel', duration='30 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Labs 02 und 03'], tools=['Traffic Inspector', 'Faults (Tenant > Faults)', 'EP Tracker',
                                            'CLI: show vlan extended, show endpoint, moquery -c faultInst'],
    goals=['Die Access-Kette vom Server bis zur EPG Glied für Glied prüfen', 'F0467-Faults lesen und der richtigen Ursache zuordnen',
           'Nur das freigeben, was gebraucht wird'],
    intro='Der Webshop bekommt eine Datenbank. Nach dem Rollout melden drei Teams Probleme. Verkabelung und Server-Konfiguration '
          'sind geprüft und dürfen nicht verändert werden.\n\n'
          '- web1: leaf101 eth1/1, VLAN 110 · web2: leaf102 eth1/3, VLAN 110 (EPG Web)\n'
          '- app1: leaf102 eth1/2, VLAN 120 (EPG App)\n- db1: leaf102 eth1/8, VLAN 250 (EPG DB, VLAN vom DB-Team vorgegeben)\n\n'
          'Die Contracts web-to-app (TCP 8080, Ping) und app-to-db (TCP 5432) sind abgenommen.',
    requirements=['Ticket 1: „web1 erreicht app1 nicht auf TCP 8080.“',
                  'Ticket 2: „web2 erreicht app1 nicht, obwohl er genauso konfiguriert ist wie web1.“',
                  'Ticket 3: „app1 erreicht db1 nicht auf TCP 5432.“',
                  'Die VLANs der Server und die Contracts bleiben, wie sie sind.',
                  'An leaf101 eth1/9 hängt ein unbekanntes Gerät. Es darf in keiner EPG gelernt werden.'],
    limits=['Die Fault-Texte (F0467, invalid-vlan / invalid-path) folgen Cisco TechNote 220876; Unterfälle ohne Beleg sind '
            'simulator-spezifisch formuliert.',
            'Server senden in der Simulation genau ein VLAN (Trunk) und reagieren auf alle Ports, solange kein Dienstmodell gesetzt ist.'],
    hints=['**Konzept:** Ein Endpoint wird nur gelernt, wenn die ganze Kette steht: Port → Interface Policy Group → AAEP → Domain → '
           'VLAN Pool, und an der EPG Domain plus Static Port mit dem VLAN, das der Server sendet.',
           '**Ebene:** Alle drei Tickets enden im Traffic Inspector mit EP_NOT_LEARNED – die Policy wird gar nicht erst geprüft. '
           'Die Details stehen in den Faults der EPGs und in der Begründung beim Endpoint.',
           '**Prüfschritte:** Faults im Tenant Shop lesen (F0467, debug message). Für web2 die Begründung im Traffic Inspector mit '
           'der Static-Port-Konfiguration vergleichen. Für db1: Liegt VLAN 250 im Pool der Domain?',
           '**Lösung:** Ticket 1: EPG App mit der Physical Domain PhysDom-Server verknüpfen. Ticket 2: Static Port von web2 auf vlan-110 '
           'korrigieren (stand auf vlan-111). Ticket 3: VLAN 250 als Encap Block in den Pool VLAN-Pool-Server aufnehmen. '
           'Das Gerät an eth1/9 bleibt ungelernt, solange keine EPG dort deployed ist – also kein Static Leaf (ganzer Leaf) für Web.'],
    cause='Ticket 1: EPG App ohne Domain (F0467 invalid-vlan). Ticket 2: Static Port web2 mit vlan-111, der Server sendet 110. '
          'Ticket 3: vlan-250 liegt nicht im VLAN Pool der Domain (F0467 invalid-vlan).',
    config=[SERVER_ACCESS, SHOP44], hosts=[WEB1, WEB2_44, APP1, DB1, FOREIGN44], tasks=[],
    checks=[check('Ticket 1: web1 → app1 TCP 8080', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('Ticket 2: web2 → app1 TCP 8080', 'traffic', src='web2', dst='app1', proto='tcp', port=8080, expect=True),
            check('Ticket 3: app1 → db1 TCP 5432', 'traffic', src='app1', dst='db1', proto='tcp', port=5432, expect=True),
            check('db1 ist in EPG DB gelernt', 'endpoint', host='db1', epg='uni/tn-Shop/ap-Webshop/epg-DB'),
            check('Keine Konfigurationsfehler (F0467) im Tenant Shop', 'nofaults', under='uni/tn-Shop', code='F0467'),
            check('Unbekanntes Gerät an leaf101 eth1/9 wird nicht gelernt', 'endpoint', host='pc-x', expect=False, category='security'),
            check('Web erreicht die Datenbank nicht', 'traffic', src='web1', dst='db1', proto='tcp', port=5432, expect=False,
                  reason='POLICY_', category='security'),
            check('Least Privilege App → DB: nur TCP 5432', 'exposure', src='app1', dst='db1', allow=['tcp/5432'], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum zeigt der Traffic Inspector bei Ticket 1 keine Policy-Entscheidung?',
                'options': ['Weil app1 nicht gelernt ist – ohne Endpoint keine EPG und damit kein Contract-Lookup',
                            'Weil der Contract fehlt', 'Weil die Policy auf dem Spine geprüft wird', 'Weil ICMP nicht erlaubt ist'],
                'answer': 0, 'explain': 'Die Policy (Zoning Rules) gilt zwischen EPGs. Ein Paket eines ungelernten Hosts wird gar nicht '
                                        'klassifiziert – darum zuerst die Access-Kette.'},
               {'id': 'q2', 'q': 'web2: Static Port vlan-111, der Server sendet VLAN 110. Gibt es einen Fault?',
                'options': ['Nein – die Konfiguration ist gültig, sie passt nur nicht zum Server', 'Ja, F0467 invalid-vlan',
                            'Ja, ein Fault am Leaf-Port', 'Ja, weil VLAN 111 nicht im Pool ist'],
                'answer': 0, 'explain': 'vlan-111 liegt im Pool, das Deployment klappt. Der APIC weiß nicht, was der Server sendet; '
                                        'den Widerspruch sieht man erst am fehlenden Endpoint.'},
               {'id': 'q3', 'q': 'Warum ist ein Static Leaf (EPG auf dem ganzen leaf101) für web-Server hier falsch?',
                'options': ['Er deployed die EPG auf allen Ports des Leafs mit passender Domain – auch auf eth1/9 mit dem fremden Gerät',
                            'Static Leaf gibt es nicht', 'Er ist gleichwertig zum Static Port', 'Er funktioniert nur mit vPC'],
                'answer': 0, 'explain': 'Least Privilege gilt auch im Access-Teil: EPGs nur dort deployen, wo ihre Server hängen.'}],
    solution='Ticket 1: `POST /api/mo/uni/tn-Shop/ap-Webshop/epg-App.json` mit `{"fvAEPg":{"attributes":{},"children":[{"fvRsDomAtt":'
             '{"attributes":{"tDn":"uni/phys-PhysDom-Server"}}}]}}`.\n\nTicket 2: Static Port `' + path(102, 'eth1/3') + '` mit '
             '`encap` **vlan-110**.\n\nTicket 3: `POST /api/mo/uni/infra/vlanns-[VLAN-Pool-Server]-static.json` mit einem '
             '`fvnsEncapBlk` vlan-250 bis vlan-250.')


# ----------------------------------------------------------------------------
# Lab 45 - Zwei Bridge Domains in einer VRF
# ----------------------------------------------------------------------------
TEST1 = host('test1', '00:50:56:10:90:11', '10.10.90.11/24', '10.10.90.1', 190, [[L101, 'eth1/8']], descr='Testserver (Testumgebung)')
SHOP45 = mo('fvTenant', {'name': 'Shop'}, mo('fvCtx', {'name': 'Prod'}), mo('fvCtx', {'name': 'Test'}),
            bd('BD-Web', 'Prod', '10.10.10.1/24'), bd('BD-App', 'Test', '10.10.21.1/24'), bd('BD-Test', 'Test', '10.10.90.1/24'),
            filt('tcp-8080', {'name': 'tcp-8080', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '8080', 'dToPort': '8080'}),
            contract('web-to-app', ['tcp-8080', 'icmp']),
            mo('fvAp', {'name': 'Webshop'},
               epg('Web', 'BD-Web', ports=[(path(101, 'eth1/1'), 110)], cons=['web-to-app']),
               epg('App', 'BD-App', ports=[(path(102, 'eth1/2'), 120)], prov=['web-to-app'])),
            mo('fvAp', {'name': 'Labor'}, epg('Test', 'BD-Test', ports=[(path(101, 'eth1/8'), 190)])))
SOL45 = mo('fvTenant', {'name': 'Shop'}, mo('fvBD', {'name': 'BD-App'}, mo('fvRsCtx', {'tnFvCtxName': 'Prod'}),
                                            mo('fvSubnet', {'ip': '10.10.21.1/24', 'status': 'deleted'}),
                                            mo('fvSubnet', {'ip': '10.10.20.1/24', 'scope': 'private'})))
lab(id='45-two-bds-one-vrf', title='45 Zwei Bridge Domains, eine VRF', topic='Tenant / Routing', level='Einstieg',
    duration='20 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Lab 03'], tools=['Traffic Inspector', 'Tenant > Networking > Bridge Domains', 'CLI: show ip route vrf, show endpoint'],
    goals=['Verstehen, wann Routing zwischen zwei BDs ohne L3Out funktioniert', 'Gateway des Servers und BD-Subnetz abgleichen',
           'VRF-Trennung als Sicherheitsgrenze erhalten'],
    intro='Web und App liegen in eigenen Bridge Domains und sollen über die Fabric geroutet miteinander sprechen (TCP 8080). '
          'Der Contract web-to-app ist da, trotzdem kommt nichts an. In der VRF Test steht ein Testserver, der vom Webshop getrennt '
          'bleiben muss.\n\n- web1: 10.10.10.11/24, Gateway 10.10.10.1, leaf101 eth1/1, VLAN 110 (EPG Web)\n'
          '- app1: 10.10.20.11/24, Gateway 10.10.20.1, leaf102 eth1/2, VLAN 120 (EPG App)\n'
          '- test1: 10.10.90.11/24, leaf101 eth1/8, VLAN 190 (EPG Test)',
    requirements=['web1 erreicht app1 auf TCP 8080 und per Ping.',
                  'Die Adressen und Gateways der Server bleiben unverändert.',
                  'test1 erreicht weder Web noch App.',
                  'Kein Route Leaking und keine neuen Contracts.'],
    limits=['Inter-VRF-Verkehr (Shared Services) ist hier bewusst nicht gefragt.'],
    hints=['**Konzept:** Zwei BDs in derselben VRF routet der Leaf selbst (Pervasive Gateway), ein L3Out ist nicht nötig. '
           'Voraussetzung: beide BDs in derselben VRF und das BD-Subnetz ist das Gateway der Server.',
           '**Ebene:** Routing, nicht Policy. Der Traffic Inspector zeigt, an welchem Schritt es scheitert: Gateway oder VRF.',
           '**Prüfschritte:** BD-App öffnen: Welche VRF, welches Subnetz? Mit Gateway und Adresse von app1 vergleichen. '
           'CLI auf leaf102: `show ip route vrf Shop:Prod`.',
           '**Lösung:** BD-App in die VRF Prod legen und das Subnetz 10.10.21.1/24 durch 10.10.20.1/24 ersetzen. '
           'Die VRF Test bleibt für test1 allein; Route Leaking wäre die falsche Abkürzung.'],
    cause='BD-App hängt in der VRF Test und hat das Subnetz 10.10.21.1/24, app1 erwartet das Gateway 10.10.20.1.',
    config=[SERVER_ACCESS, SHOP45], hosts=[WEB1, APP1, TEST1], tasks=[],
    checks=[check('web1 → app1 TCP 8080', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('web1 → app1 Ping', 'traffic', src='web1', dst='app1', proto='icmp', expect=True),
            check('Web und App liegen in derselben VRF wie geplant (Prod)', 'class', cls='fvRsCtx', under='uni/tn-Shop/BD-BD-App/',
                  attrs={'tnFvCtxName': 'Prod'}),
            check('app1 baut keine Verbindung zu web1 auf (TCP 8080)', 'traffic', src='app1', dst='web1', proto='tcp', port=8080,
                  expect=False, reason='POLICY_'),
            check('test1 → app1 bleibt getrennt', 'traffic', src='test1', dst='app1', proto='icmp', expect=False, category='security'),
            check('test1 → web1 bleibt getrennt', 'traffic', src='test1', dst='web1', proto='icmp', expect=False, category='security'),
            check('Least Privilege Web → App: nur TCP 8080 und Ping', 'exposure', src='web1', dst='app1', allow=['tcp/8080', 'icmp'],
                  category='security')],
    questions=[{'id': 'q1', 'q': 'Wer routet zwischen BD-Web und BD-App, wenn beide in der VRF Prod liegen?',
                'options': ['Jeder Leaf mit der VRF selbst (Pervasive Gateway, Anycast)', 'Ein externer Router über einen L3Out',
                            'Die Spines', 'Der APIC'],
                'answer': 0, 'explain': 'Das BD-Subnetz ist auf allen Leafs mit der BD dasselbe Gateway; geroutet wird am Ingress-Leaf.'},
               {'id': 'q2', 'q': 'Warum ist nach der Korrektur trotzdem ein Contract nötig?',
                'options': ['Die VRF ist enforced: Zwischen zwei EPGs gilt Implicit Deny, egal ob geroutet oder gebridged',
                            'Wegen des Routings', 'Ist er nicht', 'Wegen der VLANs'],
                'answer': 0, 'explain': 'Routing und Policy sind getrennte Schritte. Routing macht das Ziel erreichbar, der Contract erlaubt den Fluss.'}],
    solution='`POST /api/mo/uni.json` mit `' + json.dumps(SOL45) + '`')

# ----------------------------------------------------------------------------
# Lab 46 - Contract-Prioritaeten: vzAny offen, ein EPG-Paar gesperrt
# ----------------------------------------------------------------------------
DB46 = host('db1', '00:50:56:10:30:11', '10.10.30.11/24', '10.10.30.1', 130, [[L102, 'eth1/3']], descr='Datenbankserver')
SHOP46 = mo('fvTenant', {'name': 'Shop'}, mo('fvCtx', {'name': 'Prod'}, mo('vzAny', {},
                                                                          mo('vzRsAnyToCons', {'tnVzBrCPName': 'vrf-open'}),
                                                                          mo('vzRsAnyToProv', {'tnVzBrCPName': 'vrf-open'}))),
            bd('BD-Web', 'Prod', '10.10.10.1/24'), bd('BD-App', 'Prod', '10.10.20.1/24'), bd('BD-DB', 'Prod', '10.10.30.1/24'),
            filt('any-ip', {'name': 'ip', 'etherT': 'ip'}),
            contract('vrf-open', ['any-ip']),
            mo('fvAp', {'name': 'Webshop'},
               epg('Web', 'BD-Web', ports=[(path(101, 'eth1/1'), 110)]),
               epg('App', 'BD-App', ports=[(path(102, 'eth1/2'), 120)]),
               epg('DB', 'BD-DB', ports=[(path(102, 'eth1/3'), 130)])))
SOL46 = mo('fvTenant', {'name': 'Shop'},
           mo('vzBrCP', {'name': 'web-to-db-deny', 'scope': 'context'},
              mo('vzSubj', {'name': 'subj', 'revFltPorts': 'yes'},
                 mo('vzRsSubjFiltAtt', {'tnVzFilterName': 'any-ip', 'action': 'deny', 'directives': 'log'}))),
           mo('fvAp', {'name': 'Webshop'},
              mo('fvAEPg', {'name': 'Web'}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-db-deny'})),
              mo('fvAEPg', {'name': 'DB'}, mo('fvRsProv', {'tnVzBrCPName': 'web-to-db-deny'}))))
lab(id='46-contract-priorities', title='46 Contract-Prioritäten: alles offen, ein Paar gesperrt', topic='Policy / Contracts',
    level='Mittel', duration='25 min', fabric='discovered', kind='requirements', modes=['guided', 'exam'],
    prerequisites=['Lab 04: vzAny und Contracts', 'Lab 32: Filter, Subject, Consumer und Provider'],
    tools=['Traffic Inspector (Schritt Policy Anfrage zeigt die Regel-Priorität)', 'CLI auf dem Leaf: show zoning-rule',
           'Tenant > Contracts, Tenant > Networking > VRFs > Prod > EPG Collection for VRF'],
    goals=['Zoning-Rule-Prioritäten lesen: welche Regel gewinnt, wenn mehrere passen',
           'Eine Ausnahme in einem offenen VRF bauen, ohne die offene Freigabe zu verändern',
           'Unterscheiden, wann die Aktion entscheidet und wann die Spezifität der Regel'],
    intro='Der Tenant **Shop** ist während der Migration bewusst offen: Im VRF **Prod** erlaubt der Contract **vrf-open** '
          '(Filter **any-ip**) jeglichen IP-Verkehr zwischen allen EPGs des VRF. Es gibt die EPGs **Web**, **App** und **DB**.\n\n'
          '- web1: 10.10.10.11, leaf101 eth1/1, VLAN 110 (EPG Web)\n'
          '- app1: 10.10.20.11, leaf102 eth1/2, VLAN 120 (EPG App)\n'
          '- db1: 10.10.30.11, leaf102 eth1/3, VLAN 130 (EPG DB)\n\n'
          'Die Security fordert vor dem nächsten Audit: Der Webserver darf die Datenbank nicht mehr erreichen. Alles andere soll offen '
          'bleiben, bis die Migration abgeschlossen ist. Teste zuerst web1 → db1 und lies im Traffic Inspector, welche Regel greift.',
    requirements=['web1 erreicht db1 nicht mehr – weder TCP 1433 noch Ping noch andere Ports.',
                  'db1 baut auch keine Verbindungen zu web1 auf.',
                  'app1 erreicht db1 weiterhin (TCP 1433 und Ping), web1 erreicht app1 weiterhin (TCP 8080).',
                  'Die offene Freigabe vrf-open und ihre Beziehungen am VRF bleiben unverändert.'],
    limits=['Die Werte von priorityOverride (Deny-Priorität) sind im Modell vorhanden, ihre Wirkung ist nicht modelliert: Die Zuordnung '
            'level1–level3 zu lowest/medium/highest ist nicht belegt. Für dieses Lab ist der Standard (default) richtig.',
            'Die Rule Expansion für Inter-VRF vzAny-to-ESG (ab APIC 6.1(2)) ist nicht modelliert.',
            'Ob auf einem Host ein Dienst läuft, ist ein simulator-spezifisches Modell; hier laufen keine Dienste-Einschränkungen.'],
    hints=['**Konzept:** In ACI können mehrere Regeln auf dasselbe Paket passen. Zuerst gewinnt die spezifischere Regel '
           '(EPG zu EPG vor vzAny), erst bei gleicher Spezifität entscheidet die Aktion. Eine Freigabe für alle EPGs liegt ganz unten.',
           '**Beteiligte Objekte:** Ein neuer Contract zwischen genau zwei EPGs, dessen Filter-Relation im Subject eine andere Aktion '
           'als permit hat. Der vorhandene Filter any-ip lässt sich wiederverwenden.',
           '**Prüfschritt:** Auf leaf102 `show zoning-rule`: Die Regeln von vrf-open stehen mit 0 → 0 und any_any_filter(17). '
           'Nach der Änderung muss es für Web ↔ DB eine Regel mit fully_qual(7) geben. Danach app1 → db1 testen – das muss offen bleiben.',
           '**Lösung:** Contract **web-to-db-deny** (Scope VRF) mit einem Subject, das den Filter **any-ip** mit Aktion **deny** '
           '(optional mit Directive **log**) enthält. EPG **Web** konsumiert, EPG **DB** stellt bereit. Die Regel Web ↔ DB hat Priorität '
           '7 und schlägt vrf-open (17). Falsch wäre ein Deny-Filter im Contract vrf-open: Das sperrt alle EPGs, nicht nur Web ↔ DB.'],
    cause='vzAny konsumiert und stellt vrf-open bereit. Dadurch gibt es Regeln 0 → 0 mit any_any_filter(17), die jeden IP-Verkehr '
          'zwischen EPGs im VRF erlauben, auch Web → DB.',
    config=[SERVER_ACCESS, SHOP46], hosts=[WEB1, APP1, DB46], tasks=[],
    checks=[check('web1 → db1 TCP 1433 ist durch die Policy blockiert', 'traffic', src='web1', dst='db1', proto='tcp', port=1433,
                  expect=False, reason='POLICY_', category='security'),
            check('web1 → db1 Ping ist durch die Policy blockiert', 'traffic', src='web1', dst='db1', proto='icmp',
                  expect=False, reason='POLICY_', category='security'),
            check('db1 → web1 TCP 22 ist durch die Policy blockiert', 'traffic', src='db1', dst='web1', proto='tcp', port=22,
                  expect=False, reason='POLICY_', category='security'),
            check('Least Privilege Web → DB: nichts offen', 'exposure', src='web1', dst='db1', allow=[], category='security'),
            check('app1 → db1 TCP 1433 funktioniert weiter', 'traffic', src='app1', dst='db1', proto='tcp', port=1433, expect=True),
            check('app1 → db1 Ping funktioniert weiter', 'traffic', src='app1', dst='db1', proto='icmp', expect=True),
            check('web1 → app1 TCP 8080 funktioniert weiter', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('vzAny konsumiert vrf-open weiterhin', 'class', cls='vzRsAnyToCons', under='uni/tn-Shop/ctx-Prod/',
                  attrs={'tnVzBrCPName': 'vrf-open'}),
            check('vzAny stellt vrf-open weiterhin bereit', 'class', cls='vzRsAnyToProv', under='uni/tn-Shop/ctx-Prod/',
                  attrs={'tnVzBrCPName': 'vrf-open'})],
    questions=[{'id': 'q1', 'q': 'Warum gewinnt ein Contract zwischen Web und DB gegen die offene vzAny-Freigabe?',
                'options': ['Weil Deny immer vor Permit geht', 'Weil die Regel EPG zu EPG spezifischer ist (Priorität 7 vor 17)',
                            'Weil der neuere Contract gewinnt', 'Weil vzAny nur für Ping gilt'],
                'answer': 1, 'explain': 'Zuerst entscheidet die Zoning-Rule-Priorität. Deny vor Permit gilt nur bei gleicher Priorität. '
                                        'Ein Permit zwischen zwei EPGs würde deshalb auch ein Deny auf vzAny-Ebene schlagen.'},
               {'id': 'q2', 'q': 'Was passiert, wenn man stattdessen im Subject von vrf-open den Filter auf deny stellt?',
                'options': ['Nur Web ↔ DB ist gesperrt', 'Jeder Verkehr zwischen EPGs im VRF ist gesperrt',
                            'Nichts, vzAny-Regeln kennen kein Deny', 'Nur DB ist gesperrt'],
                'answer': 1, 'explain': 'vrf-open gilt für alle EPGs (0 → 0). Ein Deny dort trifft jedes EPG-Paar ohne spezifischere Regel.'},
               {'id': 'q3', 'q': 'Was ändert die Directive log an einem Deny-Filter?',
                'options': ['Die Aktion wird deny,log; der Verkehr wird verworfen und protokolliert',
                            'Der Verkehr wird erlaubt und protokolliert', 'Die Priorität steigt auf 5', 'Nichts'],
                'answer': 0, 'explain': 'Log ändert die Priorität nicht. In show zoning-rule steht deny,log; bei gleichem Filter gewinnt '
                                        'deny,log vor deny.'}],
    solution='`POST /api/mo/uni.json` mit `' + json.dumps(SOL46) + '`\n\nGleichwertig: Rollen vertauscht (DB konsumiert, Web stellt '
             'bereit), ein eigener Filter mit EtherType unspecified (Priorität 9, schlägt vrf-open ebenfalls), ohne Directive log.')

# ----------------------------------------------------------------------------
# Lab 47 - F0467 encap-already-in-use: ein VLAN, zwei EPGs, ein Leaf
# ----------------------------------------------------------------------------
BATCH47 = host('batch1', '00:50:56:10:50:11', '10.10.50.11/24', '10.10.50.1', 130, [[L102, 'eth1/4']],
               descr='Batch-Server (sendet VLAN 130)')
SHOP47 = mo('fvTenant', {'name': 'Shop'}, mo('fvCtx', {'name': 'Prod'}),
            bd('BD-Web', 'Prod', '10.10.10.1/24'), bd('BD-App', 'Prod', '10.10.20.1/24'), bd('BD-Batch', 'Prod', '10.10.50.1/24'),
            filt('tcp-8080', {'name': 'tcp-8080', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '8080', 'dToPort': '8080'}),
            contract('web-to-app', ['tcp-8080', 'icmp']), contract('batch-to-app', ['tcp-8080']),
            mo('fvAp', {'name': 'Webshop'},
               epg('Web', 'BD-Web', ports=[(path(101, 'eth1/1'), 110)], cons=['web-to-app']),
               epg('App', 'BD-App', ports=[(path(102, 'eth1/2'), 120)], prov=['web-to-app', 'batch-to-app']),
               epg('Batch', 'BD-Batch', ports=[(path(102, 'eth1/4'), 120)], cons=['batch-to-app'])))
SOL47 = [['uni/tn-Shop/ap-Webshop/epg-Batch', mo('fvAEPg', {}, mo('fvRsPathAtt', {'tDn': path(102, 'eth1/4'), 'encap': 'vlan-130'}))]]
lab(id='47-encap-in-use', title='47 Ein VLAN, zwei EPGs: encap-already-in-use', topic='Access Policies / Troubleshooting',
    level='Einstieg', duration='15 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Lab 03', 'Lab 44'],
    tools=['Faults (Tenant > Faults)', 'Traffic Inspector', 'CLI: show vlan encap-id <vlan> extended, moquery -c faultInst'],
    goals=['Die dritte Ursache von F0467 erkennen und von invalid-vlan/invalid-path unterscheiden',
           'Ein VLAN-Encap pro Leaf einer EPG zuordnen', 'Einen Fehler beheben, ohne eine funktionierende EPG zu stören'],
    intro='Der Webshop bekommt einen Batch-Server. Das Team hat die EPG **Batch** angelegt und meldet: „batch1 ist nicht erreichbar, '
          'und im Tenant gibt es einen neuen Fault.“\n\n'
          '- web1: leaf101 eth1/1, VLAN 110 (EPG Web)\n- app1: leaf102 eth1/2, VLAN 120 (EPG App)\n'
          '- batch1: 10.10.50.11/24, Gateway 10.10.50.1, leaf102 eth1/4, sendet VLAN 130 (EPG Batch)\n\n'
          'Der Contract batch-to-app (TCP 8080) ist abgenommen.',
    requirements=['batch1 wird in der EPG Batch gelernt und erreicht app1 auf TCP 8080.',
                  'app1 und web1 laufen ohne Unterbrechung weiter: Die Konfiguration von App und Web bleibt unverändert.',
                  'Die Server-Konfiguration (VLANs) bleibt unverändert.',
                  'Im Tenant Shop bleibt kein F0467 offen.'],
    limits=['Per-Port VLAN (VLAN-Scope Port Local), das laut TechNote mehrere EPGs mit gleichem VLAN auf einem Leaf erlaubt, '
            'ist nicht modelliert.',
            'Welche der beiden EPGs den Fault bekommt, entscheidet die Reihenfolge des Deployments; im Simulator ist sie fest.'],
    hints=['**Konzept:** Ein VLAN-Encap gilt standardmäßig für den ganzen Leaf (globaler Scope): Auf einem Leaf kann vlan-X nur zu '
           'einer EPG gehören.',
           '**Ebene:** Access, nicht Policy. Der Fault F0467 nennt im debug message die Ursache und die EPG, die das VLAN schon nutzt.',
           '**Prüfschritte:** Fault im Tenant Shop lesen. Auf leaf102 `show vlan encap-id 120 extended` und `show vlan encap-id 130 extended`: '
           'Welche EPG hat welches VLAN? Mit dem VLAN vergleichen, das batch1 sendet.',
           '**Lösung:** Static Port der EPG Batch (leaf102 eth1/4) von vlan-120 auf **vlan-130** ändern – das sendet batch1, und vlan-130 '
           'ist auf leaf102 frei. App und Web bleiben, wie sie sind.'],
    cause='Der Static Port der EPG Batch steht auf vlan-120, das auf leaf102 schon die EPG App nutzt (F0467 encap-already-in-use). '
          'batch1 sendet ohnehin VLAN 130.',
    config=[SERVER_ACCESS, SHOP47], hosts=[WEB1, APP1, BATCH47], tasks=[],
    checks=[check('batch1 ist in EPG Batch gelernt', 'endpoint', host='batch1', epg='uni/tn-Shop/ap-Webshop/epg-Batch'),
            check('batch1 → app1 TCP 8080', 'traffic', src='batch1', dst='app1', proto='tcp', port=8080, expect=True),
            check('web1 → app1 TCP 8080 läuft weiter', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('App behält ihr VLAN', 'class', cls='fvRsPathAtt', under='uni/tn-Shop/ap-Webshop/epg-App/',
                  attrs={'encap': 'vlan-120'}),
            check('Keine Konfigurationsfehler (F0467) im Tenant Shop', 'nofaults', under='uni/tn-Shop', code='F0467'),
            check('batch1 erreicht web1 nicht', 'traffic', src='batch1', dst='web1', proto='tcp', port=8080, expect=False,
                  reason='POLICY_', category='security'),
            check('Least Privilege Batch → App: nur TCP 8080', 'exposure', src='batch1', dst='app1', allow=['tcp/8080'],
                  category='security')],
    questions=[{'id': 'q1', 'q': 'Was sagt „encap-already-in-use: Encap (vlan-120) is already in use by Shop:Webshop:App“?',
                'options': ['Auf diesem Leaf gehört vlan-120 schon der EPG App; eine zweite EPG kann es dort nicht nutzen',
                            'vlan-120 fehlt im VLAN Pool', 'Die EPG hat keine Domain', 'Der Port ist in einem Port-Channel'],
                'answer': 0, 'explain': 'Das ist die dritte Ursache von F0467. invalid-vlan (Pool/Domain) und invalid-path '
                                        '(Access-Kette) sind die beiden anderen.'},
               {'id': 'q2', 'q': 'Welche Abhilfe nennt der TechNote zusätzlich, wenn beide EPGs wirklich dasselbe VLAN brauchen?',
                'options': ['Per-Port VLAN (VLAN-Scope Port Local) oder einen anderen Leaf/vPC nutzen',
                            'Den Contract löschen', 'Die Bridge Domain tauschen', 'Unicast Routing ausschalten'],
                'answer': 0, 'explain': 'Mit Port-Local-Scope kann dasselbe VLAN auf verschiedenen Ports eines Leafs zu verschiedenen '
                                        'EPGs gehören. Im Simulator ist das nicht modelliert.'}],
    solution='`POST /api/mo/uni/tn-Shop/ap-Webshop/epg-Batch.json` mit `' + json.dumps(SOL47[0][1]) + '`')

SHOP48 = mo('fvTenant', {'name': 'Shop'}, mo('fvCtx', {'name': 'Prod'}),
             bd('BD-Web', 'Prod', '10.10.10.1/24'), bd('BD-App', 'Prod', '10.10.20.1/24'),
             mo('fvAp', {'name': 'Webshop'},
                epg('Web', 'BD-Web', ports=[(path(101, 'eth1/1'), 110)], cons=['web-to-app']),
                epg('App', 'BD-App', ports=[(path(102, 'eth1/2'), 120), (path(102, 'eth1/3'), 120)], prov=['web-to-app'])),
             filt('tcp-8080', {'name': 'tcp-8080', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '8080', 'dToPort': '8080'}),
             contract('web-to-app', ['tcp-8080', 'icmp']))
APP1_48 = dict(APP1, descr='Applikationsserver (Active, besitzt die VIP 10.10.20.11)')
APP2_48 = dict(host('app2', '00:50:56:10:20:12', '10.10.20.11/24', '10.10.20.1', 120, [[L102, 'eth1/3']],
                    descr='Applikationsserver (Standby, gleiche VIP)'), standby=True)
SOL48 = [['uni/tn-Shop/ctx-Prod', mo('fvCtx', {'ipDataPlaneLearning': 'disabled'})]]

lab(id='48-vip-dataplane-learning', title='48 VIP nach Failover: Traffic landet beim Standby', topic='Endpoint Learning / Troubleshooting',
    level='Fortgeschritten', duration='20 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Lab 04', 'Lab 28'],
    tools=['Traffic Inspector', 'Endpoints (Operations > EP Tracker)', 'Faults', 'CLI: show endpoint ip 10.10.20.11'],
    goals=['Verstehen, wie die ACI lokale IPs per Data Plane lernt', 'Das VIP-Problem bei Active/Standby erkennen',
           'Die passende Endpoint-Learning-Option finden und ihre Folgen einschätzen'],
    intro='Die Applikation läuft als Active/Standby-Paar mit der gemeinsamen IP **10.10.20.11** (VIP). Nach einem Failover-Test '
          'ist app1 wieder Active und hat per GARP die VIP übernommen. app2 ist Standby, hat aber beim Rollenwechsel noch TCP RST '
          'von der VIP gesendet.\n\n'
          '- web1: leaf101 eth1/1, VLAN 110 (EPG Web)\n- app1 (Active): leaf102 eth1/2, VLAN 120 (EPG App)\n'
          '- app2 (Standby): leaf102 eth1/3, VLAN 120 (EPG App), gleiche IP 10.10.20.11\n\n'
          'Das Team meldet: „web1 erreicht die Applikation nicht mehr, obwohl app1 läuft und der Contract stimmt.“',
    requirements=['web1 erreicht die VIP auf app1 über TCP 8080.',
                  'Die Fabric führt die VIP dauerhaft am Active, auch wenn der Standby noch Pakete von der VIP sendet.',
                  'Dieselbe Lernregel soll für alle heutigen und künftigen Bridge Domains im Routingkontext Prod gelten. Die lokalen Learning-Einstellungen an BD-Web und BD-App bleiben auf ihrem Ausgangswert.',
                  'Server, Contract und Static Ports bleiben unverändert.',
                  'Im Tenant Shop bleibt kein Warn-Fault zur VIP offen.'],
    limits=['Der Simulator nimmt den ungünstigen Endzustand aus dem White Paper an: Das letzte Paket von der VIP kam vom Standby. '
            'Zeitverhalten (Aging, Host Tracking) ist nicht modelliert.',
            'Die Option IP Data-plane Learning an BD- oder EPG-Subnetzen (ab APIC 5.2) ist nicht modelliert.',
            'Fault S1692 ist simulator-spezifisch.'],
    hints=['**Konzept:** Ein Leaf lernt die Quell-IP jedes Pakets (Data Plane Learning). Sendet der Standby noch ein Paket von '
           'der VIP, zeigt der Endpoint-Eintrag der VIP auf dessen Port.',
           '**Ebene:** Endpoint Learning, nicht Policy. Der Traffic Inspector bricht vor der Policy ab.',
           '**Prüfschritte:** Endpoints ansehen: An welchem Port ist 10.10.20.11 gelernt, an welchem nur eine MAC? Faults im Tenant lesen.',
           '**Lösung:** In der VRF Prod **IP Data-plane Learning** auf `disabled` setzen. Dann lernt der Leaf lokale IPs nur aus '
           'ARP/GARP/ND, also vom Active. Die BD-Option *Endpoint Data-plane Learning* ist laut Cisco nur für PBR gedacht.'],
    cause='IP Data-plane Learning ist in der VRF aktiv. Der TCP RST des Standby app2 hat die VIP an leaf102 eth1/3 gelernt.',
    config=[SERVER_ACCESS, SHOP48], hosts=[WEB1, APP1_48, APP2_48], tasks=[],
    checks=[check('web1 → app1 (VIP) TCP 8080', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
            check('Gemeinsame IP-Lernregel im Routingkontext Prod', 'class', cls='fvCtx', under='uni/tn-Shop/',
                  attrs={'name': 'Prod', 'ipDataPlaneLearning': 'disabled'}),
            *[check('Lokale Learning-Einstellung an ' + name + ' unverändert', 'class', cls='fvBD', under='uni/tn-Shop/',
                    attrs={'name': name, 'ipLearning': 'yes'}) for name in ('BD-Web', 'BD-App')],
            check('Kein VIP-Fault (S1692) im Tenant Shop', 'nofaults', under='uni/tn-Shop', code='S1692'),
            check('Static Port des Standby bleibt', 'class', cls='fvRsPathAtt', under='uni/tn-Shop/ap-Webshop/epg-App/',
                  attrs={'tDn': path(102, 'eth1/3'), 'encap': 'vlan-120'}),
            check('Least Privilege Web → App: nur TCP 8080 und ICMP', 'exposure', src='web1', dst='app1',
                  allow=['tcp/8080', 'icmp'], category='security')],
    questions=[{'id': 'q1', 'q': 'Warum landet der Traffic an die VIP beim Standby?',
                'options': ['Der Leaf hat die VIP aus einem Datenpaket des Standby (TCP RST) gelernt',
                            'Der Contract erlaubt nur den Standby', 'Der Standby hat ein anderes VLAN',
                            'ARP Flooding ist aus'],
                'answer': 0, 'explain': 'Mit IP Data-plane Learning aktualisiert jedes Paket die IP-zu-Port-Bindung. Der GARP des '
                                        'Active wird vom späteren RST des Standby überschrieben.'},
               {'id': 'q2', 'q': 'Was lernt ein Leaf, wenn IP Data-plane Learning aus ist?',
                'options': ['Lokale MACs weiter per Data Plane, lokale IPs nur per ARP/GARP/ND',
                            'Gar keine Endpoints mehr', 'Nur Remote-Endpoints', 'Nur IPs, keine MACs'],
                'answer': 0, 'explain': 'So steht es im White Paper (Table 2): MACs weiter per Data Plane, lokale IPs über die '
                                        'Control Plane, Remote-IPs nicht aus Unicast-Paketen.'}],
    solution='`POST /api/mo/uni/tn-Shop/ctx-Prod.json` mit `' + json.dumps(SOL48[0][1]) + '`')

# ----------------------------------------------------------------------------
# Maschinenlesbare Musterloesungen (fuer die Tests: [URL-DN, Body])
# ----------------------------------------------------------------------------
BGP_RR = ['uni/fabric/bgpInstP-default', mo('bgpInstPol', {}, mo('bgpAsP', {'asn': '65001'}),
                                            mo('bgpRRP', {}, mo('bgpRRNodePEp', {'id': '201'}), mo('bgpRRNodePEp', {'id': '202'})))]
SOLUTIONS = {
    '00-day0-apic-setup': [['#setup', SETUP00]] + [['uni/controller/nodeidentpol', mo('fabricNodeIdentP', {'serial': s_, 'nodeId': str(i), 'name': n})]
                                                   for s_, i, n in [(L101, 101, 'leaf101'), (L102, 102, 'leaf102')]],
    '01-fabric-discovery': [['uni/controller/nodeidentpol', mo('fabricNodeIdentP', {'serial': s_, 'nodeId': str(i), 'name': n})]
                            for s_, i, n in [(L101, 101, 'leaf101'), (L102, 102, 'leaf102'), ('FDO2219SP01', 201, 'spine201'),
                                             ('FDO2219SP02', 202, 'spine202'), (L103, 103, 'leaf103'), (L104, 104, 'leaf104')]] + [BGP_RR],
    '02-access-policies': [['uni', SERVER_ACCESS]],
    '03-tenant-epg': [['uni', shop_tenant()]],
    '04-contracts': [['uni', shop_tenant(with_contracts=True, with_mgmt=True)],
                     ['uni/tn-Shop', mo('fvTenant', {'name': 'Shop'}, *vzany_solution)],
                     ['uni/tn-Shop/ctx-Prod/any', mo('vzAny', {}, mo('vzRsAnyToProv', {'tnVzBrCPName': 'mgmt-ssh'}))],
                     ['uni/tn-Shop/ap-Webshop/epg-Mgmt', mo('fvAEPg', {}, mo('fvRsCons', {'tnVzBrCPName': 'mgmt-ssh'}))]],
    '05-vpc-lacp': [['uni', access('VLAN-Pool-Server', 100, 199, 'PhysDom-Server', 'AAEP-Server', 'IPG-vPC-db1',
                                   'IntProf-Leaf103-104', 'db1', 10, 10, 'SwProf-Leaf103-104', 103, 104,
                                   pg_cls='infraAccBndlGrp', pg_extra=[mo('infraRsLacpPol', {'tnLacpLagPolName': 'LACP-Active'})],
                                   extra_infra=[mo('lacpLagPol', {'name': 'LACP-Active', 'mode': 'active'})])],
                    ['uni/fabric/protpol', mo('fabricExplicitGEp', {'name': 'vpc-103-104', 'id': '34'},
                                              mo('fabricNodePEp', {'id': '103'}), mo('fabricNodePEp', {'id': '104'}))],
                    ['uni', mo('fvTenant', {'name': 'Shop'}, bd('BD-DB', 'Prod', '10.10.30.1/24'),
                               filt('mysql', {'name': 'mysql', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '3306', 'dToPort': '3306'}),
                               contract('app-to-db', ['mysql']),
                               mo('fvAp', {'name': 'Webshop'},
                                  epg('DB', 'BD-DB', ports=[('topology/pod-1/protpaths-103-104/pathep-[IPG-vPC-db1]', 130)], prov=['app-to-db']),
                                  mo('fvAEPg', {'name': 'App'}, mo('fvRsCons', {'tnVzBrCPName': 'app-to-db'}))))]],
    '06-l3out-ospf': [['uni', access('VLAN-Pool-WAN', 300, 399, 'L3Dom-WAN', 'AAEP-WAN', 'IPG-WAN', 'IntProf-Leaf103', 'wan',
                                     48, 48, 'SwProf-Leaf103', 103, 103, l3=True)],
                      ['uni', mo('fvTenant', {'name': 'Shop'},
                                 filt('https', {'name': 'https', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': 'https', 'dToPort': 'https'}),
                                 contract('web-to-internet', ['icmp', 'https']),
                                 bd('BD-Web', 'Prod', '10.10.10.1/24', 'public', 'WAN'),
                                 mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-internet'}))),
                                 mo('l3extOut', {'name': 'WAN'}, mo('l3extRsEctx', {'tnFvCtxName': 'Prod'}),
                                    mo('l3extRsL3DomAtt', {'tDn': 'uni/l3dom-L3Dom-WAN'}), mo('ospfExtP', {'areaId': '0.0.0.1'}),
                                    mo('l3extLNodeP', {'name': 'border'},
                                       mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-103', 'rtrId': '1.1.1.103'}),
                                       mo('l3extLIfP', {'name': 'eth48'}, mo('ospfIfP', {}),
                                          mo('l3extRsPathL3OutAtt', {'tDn': path(103, 'eth1/48'), 'ifInstT': 'l3-port',
                                                                     'addr': '172.16.0.1/30', 'mtu': '1500'}))),
                                    mo('l3extInstP', {'name': 'Internet'}, mo('l3extSubnet', {'ip': '0.0.0.0/0'}),
                                       mo('fvRsProv', {'tnVzBrCPName': 'web-to-internet'}))))], BGP_RR],
    '07-troubleshooting': [['uni/infra/vlanns-[VLAN-Pool-Ops]-static', mo('fvnsVlanInstP', {}, mo('fvnsEncapBlk', {'from': 'vlan-150', 'to': 'vlan-199'}))],
                           ['uni/infra/accportprof-IntProf-Ops/hports-Ops-Ports-typ-range', mo('infraHPortS', {}, mo('infraPortBlk', {'name': 'block3', 'fromPort': '12', 'toPort': '12'}))],
                           ['uni/tn-Ops/flt-http/e-http', mo('vzEntry', {'dFromPort': 'http', 'dToPort': 'http'})],
                           ['uni/tn-Ops/BD-BD-App', mo('fvBD', {'unicastRoute': 'yes'})],
                           ['uni/tn-Ops/ap-Ops/epg-Backup', mo('fvAEPg', {}, mo('fvRsBd', {'tnFvBDName': 'BD-Backup'}))],
                           ['uni/tn-Ops/brc-web-to-app/subj-subj', mo('vzSubj', {'revFltPorts': 'yes'})]],
    '08-rest-api': [['uni', mo('fvTenant', {'name': 'Automation'}, mo('fvCtx', {'name': 'v1'}), bd('bd1', 'v1', '192.168.1.1/24'),
                               mo('fvAp', {'name': 'app'}, epg('epg1', 'bd1', dom=None)), mo('aaaDomainRef', {'name': 'Auto-Dom'}))],
                    ['uni/userext', mo('aaaUserEp', {}, mo('aaaDomain', {'name': 'Auto-Dom'}),
                                       mo('aaaUser', {'name': 'ansible', 'pwd': 'Ansible#2026'},
                                          mo('aaaUserDomain', {'name': 'Auto-Dom'}, mo('aaaUserRole', {'name': 'tenant-admin', 'privType': 'writePriv'}))))]],
    '09-l3out-bgp': [BGP_RR,
                     ['uni', access('VLAN-Pool-ISP', 300, 310, 'L3Dom-ISP', 'AAEP-ISP', 'IPG-ISP', 'IntProf-Leaf104', 'isp',
                                    47, 47, 'SwProf-Leaf104', 104, 104, l3=True)],
                     ['uni', mo('fvTenant', {'name': 'Shop'},
                                contract('web-to-isp', ['icmp']),
                                bd('BD-Web', 'Prod', '10.10.10.1/24', 'public', 'ISP'),
                                mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-isp'}))),
                                mo('l3extOut', {'name': 'ISP'}, mo('l3extRsEctx', {'tnFvCtxName': 'Prod'}),
                                   mo('l3extRsL3DomAtt', {'tDn': 'uni/l3dom-L3Dom-ISP'}), mo('bgpExtP', {}),
                                   mo('l3extLNodeP', {'name': 'border'},
                                      mo('l3extRsNodeL3OutAtt', {'tDn': 'topology/pod-1/node-104', 'rtrId': '1.1.1.104'}),
                                      mo('l3extLIfP', {'name': 'eth47'},
                                         mo('l3extRsPathL3OutAtt', {'tDn': path(104, 'eth1/47'), 'ifInstT': 'sub-interface',
                                                                    'encap': 'vlan-301', 'addr': '172.16.1.1/30'},
                                            mo('bgpPeerP', {'addr': '172.16.1.2'}, mo('bgpAsP', {'asn': '65100'}))))),
                                   mo('l3extInstP', {'name': 'Internet'}, mo('l3extSubnet', {'ip': '0.0.0.0/0'}),
                                      mo('l3extSubnet', {'ip': '172.16.1.0/30'}),
                                      mo('fvRsProv', {'tnVzBrCPName': 'web-to-isp'}))))]],
    '10-mgmt-ntp': [['uni/tn-mgmt/mgmtp-default/oob-default', mo('mgmtOoB', {}, *[mo('mgmtRsOoBStNode', {'tDn': 'topology/pod-1/node-%d' % i, 'addr': '192.168.10.%d/24' % i, 'gw': '192.168.10.1'}) for i, _ in NODES_ALL])],
                    ['uni/fabric/time-default', mo('datetimePol', {}, mo('datetimeNtpProv', {'name': '192.168.10.250'}, mo('datetimeRsNtpProvToEpg', {'tDn': 'uni/tn-mgmt/mgmtp-default/oob-default'})))],
                    ['uni/fabric/funcprof', mo('fabricFuncP', {}, mo('fabricPodPGrp', {'name': 'PodPol'}, mo('fabricRsTimePol', {'tnDatetimePolName': 'default'})))],
                    ['uni/fabric/podprof-default/pods-default-typ-ALL', mo('fabricPodS', {}, mo('fabricRsPodPGrp', {'tDn': 'uni/fabric/funcprof/podpgrp-PodPol'}))]],
    '11-static-leaf-taboo': [['uni/tn-Shop', mo('fvTenant', {}, mo('vzTaboo', {'name': 'no-ping'}, mo('vzTSubj', {'name': 'deny'}, mo('vzRsDenyRule', {'tnVzFilterName': 'icmp'}))),
                                                mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'App'}, mo('fvRsNodeAtt', {'tDn': 'topology/pod-1/node-102', 'encap': 'vlan-120'}),
                                                                                    mo('fvRsProtBy', {'tnVzTabooName': 'no-ping'}))))]],
    '12-vmm-vcenter': [['uni', VMM12],
                       ['uni/tn-Shop/ap-Webshop', mo('fvAp', {}, *[mo('fvAEPg', {'name': n}, mo('fvRsDomAtt', {'tDn': 'uni/vmmp-VMware/dom-VDS-Prod', 'resImedcy': 'immediate'})) for n in ('Web', 'App')])]],
    '13-shared-services': [['uni/tn-Shared', mo('fvTenant', {},
                               filt('dns', {'name': 'dns', 'etherT': 'ip', 'prot': 'udp', 'dFromPort': 'dns', 'dToPort': 'dns'}),
                               contract('dns', ['dns'], scope='global'),
                               mo('fvAp', {'name': 'Infra'}, mo('fvAEPg', {'name': 'DNS'}, mo('fvRsProv', {'tnVzBrCPName': 'dns'}),
                                                                 mo('fvSubnet', {'ip': '10.99.0.1/24', 'scope': 'private,shared'}))))],
                           ['uni/tn-Shop', mo('fvTenant', {}, mo('vzCPIf', {'name': 'dns'}, mo('vzRsIf', {'tDn': 'uni/tn-Shared/brc-dns'})),
                                              mo('fvBD', {'name': 'BD-Web'}, mo('fvSubnet', {'ip': '10.10.10.1/24', 'scope': 'private,shared'})),
                                              mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web'}, mo('fvRsConsIf', {'tnVzCPIfName': 'dns'}))))]],
    '15-transit-route-control': [['uni', SOL15]],
    '16-service-graph-pbr': SOL16,
    '17-l3out-vpc-svi-bfd': [['uni', SOL17]],
    '18-ebgp-loopback-md5-summary': [['uni', SOL18]],
    '19-eigrp-static-track': [['uni', SOL19]],
    '20-floating-svi': [['uni', SOL20]],
    '21-aaa-tacacs-rbac': SOL21,
    '22-inband-management': [['uni', INBACC22], ['uni', INB22],
                             ['uni/userext', mo('aaaUserEp', {}, mo('aaaRadiusEp', {},
                                 mo('aaaRadiusProvider', {'name': '192.168.20.41', 'key': 'Rad#2026'},
                                    mo('aaaRsSecProvToEpg', {'tDn': 'uni/tn-mgmt/mgmtp-default/inb-default'})),
                                 mo('aaaRadiusProviderGroup', {'name': 'RAD'}, mo('aaaProviderRef', {'name': '192.168.20.41'}))),
                                 mo('aaaLoginDomain', {'name': 'RAD'}, mo('aaaDomainAuth', {'realm': 'radius', 'providerGroup': 'RAD'})))]],
    '23-esg-useg': [['uni', SOL23]],
    '24-firmware-upgrade': [['uni/fabric', FW24_DL], ['uni/controller/ctrlrfwpol', mo('firmwareCtrlrFwP', {'version': 'apic-6.0(6c)'})],
                            ['uni/controller/ctrlrmaintpol', mo('maintCtrlrMaintP', {'adminSt': 'triggered'})],
                            ['uni', mo('polUni', {}, upg_group('Odd', [101, 103, 201], True))],
                            ['uni', mo('polUni', {}, upg_group('Even', [102, 104, 202], True))]],
    '25-config-export-import': [['uni/fabric', RL25], ['uni/fabric', IMP25],
                                ['uni/exportcryptkey', mo('pkiExportEncryptionKey', {'strongEncryptionEnabled': 'yes', 'passphrase': 'Nightly-Backup#2026'})],
                                ['uni/fabric', EXP25]],
    '26-monitoring-snmp-syslog': [['uni/tn-mgmt/mgmtp-default', mo('mgmtMgmtP', {}, OOB26)], ['uni', mo('polUni', {}, SNMP26)],
                                  ['uni/fabric/podprof-default/pods-default-typ-ALL/rspodPGrp', mo('fabricRsPodPGrp', {'tDn': 'uni/fabric/funcprof/podpgrp-PodPol'})],
                                  ['#monitor-test', {'severity': 'major'}]],
    '27-dhcp-relay': [['uni', RELAY27],
                      ['uni/tn-Office', mo('fvTenant', {}, filt('dhcp', {'name': 'bootps', 'etherT': 'ip', 'prot': 'udp', 'dFromPort': '67', 'dToPort': '68'}),
                                         mo('vzBrCP', {'name': 'clients-to-services'}, mo('vzSubj', {'name': 'subj'},
                                            mo('vzRsSubjFiltAtt', {'tnVzFilterName': 'default', 'status': 'deleted'}),
                                            mo('vzRsSubjFiltAtt', {'tnVzFilterName': 'dhcp'}))))]],
    '28-mcp-loop-qos': [['uni/infra/mcpInstP-default', MCP28], ['uni/infra/epLoopProtectP-default', mo('epLoopProtectP', {'adminSt': 'enabled'})],
                        ['uni/tn-Shop/ap-Webshop/epg-App', mo('fvAEPg', {'prio': 'level2'})]],
    '29-multipod': [['uni', mp_l3out(SPINES29)], ['uni', EXT29],
                    ['uni/controller/setuppol', mo('fabricSetupPol', {}, mo('fabricSetupP', {'podId': '2', 'tepPool': '10.1.0.0/16'}))],
                    ['#ipn', {'name': 'ipn1', 'relay': '10.0.0.1'}], ['#ipn', {'name': 'ipn2', 'relay': '10.0.0.1', 'mtu': 9150}]] +
                   [['uni/controller/nodeidentpol', mo('fabricNodeIdentP', {'serial': s_, 'nodeId': str(i), 'name': n, 'podId': '2'})]
                    for s_, i, n in [('FDO2219SP03', 203, 'spine203'), ('FDO2219SP04', 204, 'spine204'), ('SAL1931LA05', 105, 'leaf105'),
                                     ('SAL1931LA06', 106, 'leaf106')]],
    '30-remote-leaf': RLSOL30,
    '31-multisite-ndo': [['#ndo', {'op': 'onboard', 'user': 'admin', 'pwd': 'admin', 'siteId': '1'}], ['#ndo', {'op': 'infra', 'infra': INFRA31}],
                         ['#ndo', {'op': 'deployInfra'}], ['#ipn', {'name': 'isn1', 'mtu': 9150}],
                         ['#ndo', {'op': 'template', 'template': TPL31A}], ['#ndo', {'op': 'deploy', 'name': 'Shop-Stretched'}],
                         ['#ndo', {'op': 'template', 'template': TPL31B}], ['#ndo', {'op': 'deploy', 'name': 'HAM-Local'}]],
    '14-l2out-migration': [['uni', L2ACC14], ['uni', L2OUT14], ['uni/tn-Shop/BD-BD-Migration', mo('fvBD', {'arpFlood': 'yes'})]],
    '32-https-least-privilege': [['uni', SOL32]],
    '33-same-epg': [['uni/tn-Shop/ap-Webshop/epg-Web', mo('fvAEPg', {}, mo('fvRsPathAtt', {'tDn': path(102, 'eth1/3'), 'encap': 'vlan-110'}))]],
    '34-two-epgs-same-bd': [['uni', SOL34]],
    '36-endpoint-move': [['uni/tn-Shop/ap-Webshop/epg-App', mo('fvAEPg', {}, mo('fvRsPathAtt', {'tDn': path(102, 'eth1/7'), 'encap': 'vlan-120'}),
                                                                  mo('fvRsPathAtt', {'tDn': path(101, 'eth1/6'), 'status': 'deleted'}))]],
    '37-link-or-policy': [['uni/fabric/outofsvc', mo('fabricOOServicePol', {}, mo('fabricRsOosPath', {'tDn': path(102, 'eth1/2'), 'status': 'deleted'}))],
                          ['uni', SOL37]],
    '38-intra-epg': [['uni', SOL38]],
    '39-preferred-group': [['uni/tn-Shop', mo('fvTenant', {}, mo('fvCtx', {'name': 'Prod'}, mo('vzAny', {'prefGrMemb': 'enabled'})),
                                              mo('fvAp', {'name': 'Webshop'}, mo('fvAEPg', {'name': 'Web', 'prefGrMemb': 'include'}),
                                                 mo('fvAEPg', {'name': 'App', 'prefGrMemb': 'include'})))]],
    '40-it-ot-segmentation': [['uni', SOL40]],
    '41-route-or-contract': [BGP_RR, ['uni/tn-Shop/ap-Webshop/epg-Web', mo('fvAEPg', {}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-internet'}))]],
    '42-return-path': [['uni/tn-Shop/BD-BD-Web', mo('fvBD', {}, mo('fvSubnet', {'ip': '10.10.10.1/24', 'scope': 'public'}),
                                                     mo('fvRsBDToOut', {'tnL3extOutName': 'WAN'}))]],
    '43-change-snapshot': [['#snapshot', {'op': 'create', 'name': 'vor-CHG4711'}], ['#change', ['uni/tn-Shop', CHG4711]],
                           ['#snapshot', {'op': 'rollback', 'name': 'vor-CHG4711'}]],
    '35-port-and-direction': [['uni/tn-Shop/flt-https/e-https', mo('vzEntry', {'dFromPort': '443', 'dToPort': '443'})],
                              ['uni/tn-Shop/ap-Webshop/epg-Web', mo('fvAEPg', {}, mo('fvRsProv', {'tnVzBrCPName': 'web-to-app-https', 'status': 'deleted'}),
                                                                   mo('fvRsCons', {'tnVzBrCPName': 'web-to-app-https'}))],
                              ['uni/tn-Shop/ap-Webshop/epg-App', mo('fvAEPg', {}, mo('fvRsCons', {'tnVzBrCPName': 'web-to-app-https', 'status': 'deleted'}),
                                                                   mo('fvRsProv', {'tnVzBrCPName': 'web-to-app-https'}))]],
    '44-access-diagnosis': SOL44,
    '45-two-bds-one-vrf': [['uni', SOL45]],
    '46-contract-priorities': [['uni', SOL46]],
    '47-encap-in-use': SOL47,
    '48-vip-dataplane-learning': SOL48,
}


VMM_DOMAIN = 'uni/vmmp-VMware/dom-VDS-Prod'
SHOP_AP = 'uni/tn-Shop/ap-Webshop'


def vm_binding(name):
    return mo('fvAEPg', {'name': name}, mo('fvRsDomAtt', {'tDn': VMM_DOMAIN, 'resImedcy': 'immediate'}))


def vmm_shop(*bound_epgs):
    bindings = mo('fvTenant', {'name': 'Shop'}, mo('fvAp', {'name': 'Webshop'}, *map(vm_binding, bound_epgs)))
    return [SERVER_ACCESS, ESXI_ACCESS, shop_tenant(with_contracts=True), VMM12, bindings]


def service_checks():
    return [
        check('VDS-Prod mit vcsa01 verbunden', 'vmm', dn=VMM_DOMAIN),
        check('web-vm1 in Web gelernt', 'endpoint', host='web-vm1', epg=SHOP_AP + '/epg-Web'),
        check('app-vm1 in App gelernt', 'endpoint', host='app-vm1', epg=SHOP_AP + '/epg-App'),
        check('Bare Metal: web1 → app1 TCP 8080', 'traffic', src='web1', dst='app1', proto='tcp', port=8080, expect=True),
        check('Virtuell: web-vm1 → app-vm1 TCP 8080', 'traffic', src='web-vm1', dst='app-vm1', proto='tcp', port=8080, expect=True),
        check('Web → App: SSH scheitert an der Policy', 'traffic', src='web-vm1', dst='app-vm1', proto='tcp', port=22,
              expect=False, reason='POLICY_', category='security'),
        check('Erlaubte Dienste Web → App: ICMP und TCP 8080', 'exposure', src='web1', dst='app1',
              allow=['icmp', 'tcp/8080'], category='security'),
        check('Rückrichtung: App eröffnet nur ICMP', 'exposure', src='app1', dst='web1', allow=['icmp'], category='security')]


lab(id='49-vmm-portgroup', title='49 Nur die App-VM fehlt', topic='VMM / Troubleshooting', level='Mittel',
    duration='25 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Labs 12 und 36'], tools=['Simulation > vCenter', 'CLI: show endpoint', 'Traffic Inspector'],
    goals=['Eine Störung auf eine EPG eingrenzen', 'Controllerverbindung, Port Group und Endpoint auseinanderhalten'],
    intro='web-vm1 erreicht app-vm1 auf TCP 8080 nicht. Beide VMs sollen dieselben Dienste nutzen wie web1 und app1. '
          'Beginne mit web1 → app1 auf TCP 8080. Notiere, welche gemeinsame Ursache dieser Vergleich weniger wahrscheinlich macht. '
          'Öffne Simulation > vCenter. Vergleiche für jede VM den Network Adapter mit den tatsächlich vorhandenen Distributed Port Groups. Prüfe auf leaf101 und leaf102 mit `show endpoint` die MAC-Adressen aus der VM-Tabelle. Welche Beobachtung trennt ein gemeinsames Controllerproblem von einem Fehler nur auf der App-Seite?',
    requirements=['Stelle den App-Dienst für die beiden VMs wieder her. Die funktionierende Bare-Metal-Verbindung muss erhalten bleiben.',
                  'Belege die Reparatur mit beiden gelernten VMs, einem erfolgreichen Dienstaufruf und einem gezielt abgewiesenen SSH-Aufruf.'],
    limits=['Port Groups und Endpoint Learning werden im Simulator berechnet. ESXi-Tasks und zeitversetzte vCenter-Ereignisse fehlen.'],
    hints=['Vergleiche denselben Dienst über die physischen und virtuellen Server.',
           'Prüfe, ob der Controller verbunden ist und welche der beiden erwarteten Port Groups fehlt.',
           'Vergleiche im Tenant Shop die Domain-Beziehungen der EPGs Web und App.',
           'Ordne der EPG App die bestehende VMM-Domain VDS-Prod mit sofortiger Auflösung zu.'],
    cause='Der App-EPG fehlt die Beziehung zur VMM-Domain.', tasks=[], config=vmm_shop('Web'),
    hosts=[WEB1, APP1], vcenters=[VC12], checks=service_checks(),
    questions=[{'id': 'q1', 'q': 'Was zeigt der erfolgreiche Test von web1 nach app1?',
                'options': ['Der gemeinsame Contract erlaubt den Dienst für dieses EPG-Paar.', 'Beide VMs sind gelernt.',
                            'Der ESXi-Uplink funktioniert.'], 'answer': 0,
                'explain': 'Der Bare-Metal-Pfad nutzt denselben Contract. VMM-Anbindung und VM-Learning prüfst du separat.'}],
    solution='Unter Shop / Webshop / App die VMM-Domain VDS-Prod wie bei Web zuordnen. Die App-Port-Group und der Endpoint erscheinen.')
SOLUTIONS['49-vmm-portgroup'] = [[SHOP_AP, mo('fvAp', {}, vm_binding('App'))]]

SERVICE_ENTRY = 'uni/tn-Shop/flt-tcp-8080/e-tcp-8080'
drift = mo('fvTenant', {'name': 'Shop'}, filt('tcp-8080',
          {'name': 'tcp-8080', 'etherT': 'ip', 'prot': 'tcp', 'dFromPort': '8081', 'dToPort': '8081'}))
lab(id='50-service-drift', title='50 Abschlussfall: Ping grün, Dienst gestört', topic='Day 2 / REST und Policy', level='Fortgeschritten',
    duration='35 min', fabric='discovered', kind='troubleshooting', modes=['guided', 'exam'],
    prerequisites=['Labs 08, 35 und 49'], tools=['Traffic Inspector', 'CLI: show zoning-rule', 'API Inspector', 'APIC-REST-API'],
    goals=['Zwei mögliche Fehlerdomänen durch Vergleichstests trennen', 'Eine Policy-Änderung per REST reproduzierbar prüfen'],
    intro='Nach einem Change ist der Webshop gestört. Starte mit einer kleinen Testmatrix: web1 → app1 und web-vm1 → app-vm1, '
          'jeweils Ping und TCP 8080. Notiere vor der Änderung, welcher Befund für oder gegen ein VMM-Problem spricht. '
          'Prüfe beide Endpoints und entscheide anhand deiner Messwerte, ob du als Nächstes die VM-Anbindung oder die Dienstfreigabe untersuchst. Begründe deine Wahl. Vergleiche bei der Policy den erwarteten Dienst mit den wirksamen Attributen des Filtereintrags.',
    requirements=['Stelle TCP 8080 für beide Hostpaare wieder her. Ping bleibt erlaubt, SSH und andere TCP-Dienste bleiben gesperrt.',
                  'Dialogdurchlauf: Öffne die Eigenschaften des ermittelten Filtereintrags. Lies beide Zielportgrenzen, korrigiere sie und öffne denselben Eintrag nach dem Speichern erneut. Prüfe den zuvor offenen Dienst und die Rückrichtung.',
                  'REST-Vertiefung: Nutze den REST-Client aus Lab 08 oder die Entwicklerkonsole des angemeldeten Trainer-Tabs. Der DN ist der Objektpfad. Mit `await API.mo(dn)` liest du ihn, mit `await API.postMo(dn, body)` sendest du deinen APIC-JSON-Objektbaum. Setze dn auf den ermittelten Pfad und body auf deine Änderung. Im API Inspector siehst du Methode, URL und Antwort. Wiederhole den POST und lies denselben DN erneut. '
                  'Vergleiche Attribute und Anzahl der Einträge. Protokolliere Vorher, Nachher und die Gegenprobe in Rückrichtung.'],
    limits=['Automatisch bewertet werden Objektzustand und Verkehrsverhalten. Den REST-Ablauf und die beiden GET-Ergebnisse vergleichst du selbst.'],
    hints=['Trenne Endpoint Learning von Dienstfreigabe. Sind beide VMs in der vorgesehenen EPG sichtbar?',
           'Vergleiche den TCP-Zielport im Trace mit dem Bereich im Filtereintrag.',
           'Lies GET /api/mo/uni/tn-Shop/flt-tcp-8080/e-tcp-8080.json und prüfe die beiden Portgrenzen.',
           'Setze dFromPort und dToPort des vorhandenen vzEntry auf 8080 und sende denselben POST zweimal.'],
    cause='Der vorhandene Filtereintrag erlaubt TCP 8081 anstelle des vorgesehenen Dienstes.',
    tasks=[], config=vmm_shop('Web', 'App') + [drift], hosts=[WEB1, APP1], vcenters=[VC12],
    checks=service_checks() + [check('Der bestehende Service-Eintrag entspricht der Freigabe', 'exists', dn=SERVICE_ENTRY,
                                     attrs={'prot': 'tcp', 'dFromPort': '8080', 'dToPort': '8080'}),
                               check('Der zuvor irrtümlich offene Dienst wird durch Policy verworfen', 'traffic', src='web1', dst='app1',
                                     proto='tcp', port=8081, expect=False, reason='POLICY_', category='security')],
    questions=[{'id': 'q1', 'q': 'Woran erkennst du nach dem zweiten POST die idempotente Änderung?',
                'options': ['Beide POSTs liefern HTTP 200.', 'Der Objektbaum enthält denselben Eintrag mit denselben Portgrenzen.',
                            'Ein Ping gelingt.'], 'answer': 1, 'explain': 'Entscheidend ist der erneut gelesene Zustand.'}],
    solution='POST /api/mo/' + SERVICE_ENTRY + '.json mit einem vzEntry und den beiden Zielportgrenzen 8080. '
             'Nach Wiederholung liefert der GET dasselbe Objekt. Den alten Port 8081 und SSH im Traffic Inspector prüfen.')
SOLUTIONS['50-service-drift'] = [[SERVICE_ENTRY, mo('vzEntry', {'dFromPort': '8080', 'dToPort': '8080'})]]


# Jeder Einstieg verknüpft eine Beobachtungsfrage mit der passenden Ansicht.
ENTRY_VIEWS = {
    'cli': ('Switch-CLI öffnen', ['cli']),
    'flow': ('Traffic Inspector', ['ops', 'vis']),
    'membership': ('Fabric Membership', ['fabric', 'inventory', 'membership']),
    'tenant': ('Tenant-Übersicht', ['tenants', 'all']),
    'routers': ('Externe Router', ['sim', 'routers']),
    'aaa': ('AAA-Server', ['sim', 'aaasrv']),
    'servers': ('Fileserver & Monitoring', ['sim', 'servers']),
    'policy': ('Policy-Matrix', ['ops', 'policy']),
    'faults': ('Faults', ['system', 'faults']),
    'hosts': ('Topologie & Hosts', ['sim', 'topo']),
    'firmware': ('Firmware', ['admin', 'firmware']),
    'ep': ('EP Tracker', ['ops', 'ep']),
    'vmm': ('vCenter', ['sim', 'vcenter']),
    'legacy': ('Legacy-Switches', ['sim', 'legacy']),
    'ipn': ('IPN & WAN', ['sim', 'ipn']),
    'ndo': ('Multi-Site (NDO)', ['sim', 'ndo']),
}
ENTRY_STEPS = {
    1: ('membership', 'Öffne den Reiter Nodes Pending Registration. Vergleiche die sichtbaren Seriennummern mit dem Auftrag. Welche Nodes warten auf Registrierung?'),
    2: ('flow', 'Sende einen Ping von h1 nach h2. Erreicht der Trace bereits die Policy-Prüfung? Notiere den ersten fehlgeschlagenen Schritt.'),
    3: ('hosts', 'Vergleiche bei web1 und app1 IP, Gateway und VLAN. Welche beiden Gateway-Adressen muss die Fabric später bereitstellen?'),
    4: ('flow', 'Teste web1 → app1 mit TCP 8080 und anschließend ICMP. Prüfe, ob die Endpoints vor der Policy-Prüfung gefunden werden.'),
    5: ('hosts', 'Suche db1 und verfolge seine beiden Links. Welche zwei Leaf-Ports gehören zu demselben Server?'),
    6: ('routers', 'Lies bei wan1 die lokale Adresse, den Uplink und den Nachbarschaftsstatus. Welche Angaben braucht die Fabric als Gegenstelle?'),
    7: ('flow', 'Beginne mit app1 → 10.20.20.1 per ICMP. Wähle das Gateway als freie Zieladresse. Notiere den ersten Fehlerort, bevor du das nächste Ticket untersuchst.'),
    8: ('tenant', 'Öffne den API Inspector oben rechts und lade die Tenant-Übersicht erneut. Suche den GET für die Liste. Ist Automation schon vorhanden?'),
    9: ('routers', 'Suche isp1. Notiere den Anschluss, das AS und den Zustand der BGP-Nachbarschaft. Vergleiche die Werte mit dem Design.'),
    10: ('cli', 'Wähle oben in der CLI leaf101 aus und führe show ntp peer-status aus. Welcher Peer ist vor der Änderung synchronisiert?'),
    11: ('flow', 'Teste web1 → app1 und web1 → app2 mit TCP 8080. Vergleiche die erste Stelle, an der sich die Traces unterscheiden.'),
    12: ('vmm', 'Vergleiche die Network Adapter der VMs mit der Liste der Distributed Port Groups. Welche Netze sollen später am vCenter erscheinen?'),
    13: ('flow', 'Teste web1 → dns1 mit UDP 53. Verfolge den Weg von der Quell-EPG bis zum ersten fehlgeschlagenen Schritt.'),
    14: ('flow', 'Teste web2 → old-srv mit ICMP. Gib old-srv bei Bedarf als freien Zielnamen ein. Notiere, ob der Pfad ins alte Netz zustande kommt.'),
    15: ('flow', 'Wähle für Quelle und Ziel die freie Eingabe. Teste 192.168.50.10 → 8.8.8.8 mit ICMP. Vergleiche den Pfad mit web1 → 8.8.8.8.'),
    16: ('flow', 'Teste web1 → app1 mit TCP 8080. Durchläuft der erfolgreiche oder fehlgeschlagene Pfad bereits ein Servicegerät?'),
    17: ('routers', 'Suche core1. Vergleiche die Links des Port-Channels und den Nachbarschaftsstatus mit der geforderten Redundanz.'),
    18: ('flow', 'Teste die freie Quelladresse 192.168.50.10 gegen web1 per ICMP. Prüfe danach am Partner-Router, ob eine BGP-Sitzung besteht.'),
    19: ('routers', 'Vergleiche die zwei externen Router. Notiere für jede Verbindung, welches Routingverfahren die Aufgabenstellung vorsieht.'),
    20: ('routers', 'Suche vrtr1. Notiere seinen aktuellen Anschluss, bevor du die Erreichbarkeit nach einem Standortwechsel beurteilst.'),
    21: ('aaa', 'Suche den ISE-Server. Vergleiche die hinterlegten Benutzerrollen mit den im Auftrag geforderten Rechten.'),
    22: ('aaa', 'Suche den RADIUS-Server und seine Adresse. Über welches Netz muss die Fabric ihn laut Auftrag erreichen?'),
    23: ('flow', 'Vergleiche web1 → app1 mit web-inf → app1, jeweils TCP 8080. Soll dieselbe Policy auch für das infizierte System gelten?'),
    24: ('firmware', 'Notiere die laufenden Versionen und die vPC-Paare aus dem Auftrag. Welcher Partner muss während eines Reloads weiterleiten?'),
    25: ('servers', 'Suche im Backup-Verzeichnis die Sicherung vor dem Ausfall. Vergleiche Dateinamen und Sicherungsumfang mit dem fehlenden Tenant.'),
    26: ('servers', 'Ordne Syslog-, SNMP- und Mail-Empfänger ihren Adressen zu. Prüfe am Ende dort den tatsächlichen Eingang eines Testereignisses.'),
    27: ('hosts', 'Suche pc1 und pc2. Welche IP-Adresse haben sie vor der Änderung, und wie sollen sie später eine Adresse erhalten?'),
    28: ('legacy', 'Suche cat-lager und verfolge beide Uplinks. Was zeigt der Simulator über den Zustand der Schleife?'),
    29: ('ipn', 'Vergleiche die Verbindungen zu den beiden Pods. Welche Komponenten liegen zwischen den Spines?'),
    30: ('ipn', 'Verfolge den Anschluss der Filiale im WAN. Über welchen Zwischenrouter soll leaf301 die Fabric erreichen?'),
    31: ('ndo', 'Vergleiche Frankfurt und DC-HAM im Site-Inventar. Welche Site ist bereits bekannt, und welche Schritte sind laut Status noch offen?'),
    32: ('flow', 'Teste web1 → app1 mit TCP 443 und web1 → 10.10.10.1 per ICMP. Erkläre, warum ein erreichbares Gateway noch keinen erfolgreichen HTTPS-Test beweist.'),
    33: ('flow', 'Teste web1 → web2 mit TCP 22. Prüfe zuerst, in welchen EPGs die beiden Endpoints gelernt sind.'),
    34: ('flow', 'Teste adm1 → web1 mit TCP 22. Welche Schritte für die Weiterleitung gelingen vor der Policy-Entscheidung?'),
    35: ('policy', 'Vergleiche in der Matrix die Freigaben Web → App und App → Web. Notiere Richtung und Dienst, bevor du den ersten Filter bearbeitest.'),
    36: ('ep', 'Suche app2 im EP Tracker. Vergleiche den früheren Port im Verlauf mit dem aktuellen physischen Anschluss.'),
    37: ('flow', 'Vergleiche web1 → app1 auf TCP 8080 und jump1 → web1 auf TCP 22. Ordne den ersten Fehler jedes Traces einem Anschluss oder einer Policy zu.'),
    38: ('flow', 'Teste web1 → web2 mit TCP 9100, dann die Rückrichtung. Welche Kommunikation innerhalb der EPG erlaubt der Ausgangszustand?'),
    39: ('flow', 'Teste web1 → app1 mit TCP 1433 und app1 → web1 mit TCP 22. Notiere, welche Flüsse die Migration zeitweise ermöglichen soll.'),
    40: ('flow', 'Teste scada1 → plc1 und scada1 → plc2 mit TCP 502. Vergleiche das Ist-Ergebnis mit den erlaubten Beziehungen im Auftrag.'),
    41: ('flow', 'Teste web1 → 8.8.8.8 mit ICMP. Lies den ersten Abbruchpunkt. Wiederhole exakt denselben Test nach jeder einzelnen Änderung.'),
    42: ('flow', 'Teste web1 → 8.8.8.8 mit ICMP. Trenne die Schritte der Anfrage von denen der Antwort. Auf welcher Seite fehlt der nächste Hop?'),
    43: ('flow', 'Teste web1 → app1 mit TCP 443 und TCP 22. Halte diese Referenzwerte fest, bevor du den ersten Snapshot erstellst.'),
    44: ('faults', 'Lies bei den offenen Faults den betroffenen Objektpfad. Vergleiche ihn mit den drei gemeldeten Serveranschlüssen. Welches Ticket erklärt der erste Fault?'),
    45: ('flow', 'Teste web1 → app1 auf TCP 8080. Prüfe den Routing-Schritt zwischen den beiden Bridge Domains, bevor du eine Freigabe änderst.'),
    46: ('flow', 'Vergleiche web1 → db1 und app1 → db1 auf TCP 1433. Welche Regel entscheidet heute über die beiden Anfragen?'),
    47: ('faults', 'Lies beim neuen Fault den Objektpfad, den Leaf-Port und das VLAN. Vergleiche den Port mit dem bereits funktionierenden App-Pfad.'),
    48: ('flow', 'Teste web1 → app1 auf TCP 8080. Vergleiche den im Trace erreichten Server mit dem vorgesehenen Besitzer der virtuellen IP.'),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith('.json'):
            os.remove(os.path.join(OUT, f))
    for l in LABS:
        number = int(l['id'].split('-')[0])
        if number in ENTRY_STEPS:
            key, text = ENTRY_STEPS[number]
            label, view = ENTRY_VIEWS[key]
            l['firstStep'] = {'text': text, 'label': label, 'view': view}
        l.setdefault('config', [])
        l.setdefault('hosts', [])
        l.setdefault('routers', [])
        l.setdefault('vcenters', [])
        l.setdefault('devices', [])
        l.setdefault('aaa', [])
        l.setdefault('switches', [])
        l['solutionConfig'] = SOLUTIONS[l['id']]
        with open(os.path.join(OUT, l['id'] + '.json'), 'w', encoding='utf-8') as f:
            json.dump(l, f, ensure_ascii=False, indent=1)
    print('%d Labs geschrieben nach %s' % (len(LABS), OUT))


if __name__ == '__main__':
    main()
