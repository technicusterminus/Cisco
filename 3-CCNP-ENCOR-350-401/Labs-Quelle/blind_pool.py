"""Service objectives and ticket-to-skill mapping for the disposable incident labs."""
import json
import secrets

# A single objective covers all tickets unless the lab combines different skills.
CASES = {
    "01": ("3.2.b", "R1 must learn 10.1.16.0/22 and 198.51.100.0/24. Preserve authenticated links and the existing primary and standby roles."),
    "02": ("3.2.a 3.2.a 3.2.a 3.2.b", "Restore internal IPv4 route exchange and IPv6 connectivity between the branch routers. Preserve authentication and summarization."),
    "03": ("3.2.c", "R3 must see 203.0.113.0/24 and 198.51.100.0/24. At R1 prefer 10.12.0.2 for 198.51.100.0/24 with preference 200. Preserve outbound filtering."),
    "04": ("3.2.d 5.2.a 4.4 3.2.d", "Restore the designated client path via 10.0.13.2 and the ordinary path via 10.0.12.2. Keep automatic path monitoring operational."),
    "05": ("3.1.b 3.1.a 3.1.a 3.1.a 3.1.a 3.1.b", "Restore gateway access from H1 and H3 to 10.10.10.1 and H2 to 10.10.20.1. Preserve segment boundaries and redundant paths."),
    "06": ("3.1.c", "Restore the ENCOR campus region. SW1 and SW2 must lead instances 1 and 2 respectively. Prevent access devices from changing the topology."),
    "07": ("3.3.c", "Restore a single resilient gateway per segment. Preserve the intended primary, shift service on uplink loss and restore preference after recovery."),
    "08": ("3.3.a 3.3.a 3.3.a 4.1", "Operations cannot reliably correlate events across devices. Restore authenticated time distribution and delivery of notifications including severity 5."),
    "09": ("3.3.b 5.2.a 3.3.b 3.3.b", "Restore simultaneous Internet access for 192.168.10.0/24 using the outside interface address. Publish 172.16.0.10 as 203.0.113.10 without broadening access."),
    "10": ("5.2.a 5.2.a 5.2.b 5.2.a 5.2.b", "Restore the approved inbound services, management from 192.168.10.0/24 and rate protection for control traffic. Keep the default deny policy."),
    "11": ("5.1.b 5.1.b 5.1.b 5.1.a 5.1.a", "Restore central remote login and shell authorization with local fallback during outages. Retain five-minute idle expiry and delegated interface status access."),
    "12": ("3.3.d", "Restore delivery of the internal live stream across the routed campus. Preserve the existing meeting point and receiver-driven distribution."),
    "13": ("2.2.a 3.1.a 3.2.b 3.2.b", "Restore reachability to 192.168.2.0 within each customer network. BLUE uses tag 200. Preserve complete isolation between RED and BLUE."),
    "14": ("2.2.b 2.2.b 2.2.b 3.2.b 3.2.b", "Restore encrypted site-to-site service and dynamic reachability across the private link. Keep transport addresses reachable outside the overlay."),
    "15": ("2.3.a", "Both sites must locate remote endpoints and exchange traffic again. Preserve site identities, the existing registration service and shared authentication."),
    "16": ("2.3.b 2.3.b 2.3.b 3.2.b 3.1.a", "Restore the same segment 10 across both leaves. Preserve the tenant mapping, peer replication and routed transport. Do not bridge the physical core."),
    "17": ("1.4", "Users report poor calls under load. Restore the 2 Mbps WAN limit, priority treatment for voice and ordinary treatment for guest traffic."),
    "18": ("4.2", "Restore inbound traffic accounting at 10.20.20.10. Analysts must distinguish both application ports. Preserve the local capture session."),
    "19": ("5.3 4.6 4.6 6.6 4.4", "Secure management clients cannot complete their workflow. Restore both management interfaces, local web authentication, link-change handling and monitoring of 2.2.2.2."),
    "23": ("3.1.a 3.3.c 3.2.b 3.3.b 5.2.a 3.1.c 3.1.b 3.3.a 5.1.a 3.2.b", "Restore external service from segments 10 and 20 without bypassing the segment 20 restrictions. Retain gateway and link redundancy, time service and secure administration."),
    "24": ("3.2.c 3.2.c 3.2.c 2.2.b 2.2.b 2.2.b 3.2.b 3.2.b 2.2.a", "Restore protected branch connectivity to 192.168.2.0/24 across the provider. Preserve transport advertisements and guest isolation."),
    "25": ("3.2.a", "Restore internal reachability across all branches. Preserve authenticated links, the four-network aggregate and the remote site's limited advertisements."),
    "26": ("3.2.c 3.2.c 3.2.c 3.2.c 3.2.c 3.2.b", "Restore distribution of provider routes and their attributes across the core. Prefer ISP1 and preserve loopback-based sessions."),
    "27": ("3.2.a 3.2.b 3.2.a 3.2.a 3.2.a 3.2.b", "Restore approved routes across both routing domains. Keep subnet detail, existing filters and loop prevention intact."),
    "28": ("3.2.b", "Restore branch reachability and the four-network summary. Preserve authentication, external reachability and the intended reduced routing table."),
    "29": ("3.2.d 5.2.a 3.2.d 3.2.d 3.2.d", "Restore the designated path from 10.1.0.12 via 10.0.13.2 to the server. Preserve normal forwarding for other clients and the return path."),
    "30": ("3.2.c 3.2.b 3.2.b 3.2.a 3.2.a 3.2.d 3.2.b 3.2.d", "Restore provider access from the internal sites and the return path. Preserve route boundaries, branch summaries and default reachability."),
    "31": ("3.1.c", "Restore the existing campus region at revision 1. Retain the intended distribution roles and prevent the legacy segment from taking control."),
    "32": ("3.3.d", "Restore delivery of the source-specific channel from 192.168.1.10 to 232.1.1.1 and the bidirectional service for 239.2.0.0/16. Retain inter-site discovery."),
    "33": ("3.2.b 5.2.a 4.1 4.1", "Restore reachability to the server network. Operations must be able to locate intermediate hops, detect the destination and review notification-level events."),
    "34": ("3.2.b", "Restore internal route exchange and intended prefix visibility across the area boundaries. Preserve filtering and consistent packet sizes."),
    "35": ("4.4", "Restore primary forwarding via 10.0.12.2 with automatic backup and working delay measurements. Preserve the agreed performance thresholds."),
    "36": ("6.6", "Restore automated configuration backups and event handling. Preserve command behavior, correct execution order and the intended trigger conditions."),
    "37": ("3.2.c", "Restore authorized prefix exchange at both provider edges. Prevent transit, preserve the allowed default and retain all approved internal networks."),
}


def incident(number):
    return "Following a change window, operations reported degraded service. " + CASES[number][1]


def next_lab(journal):
    """Select unseen labs first, then sample the least attempted labs."""
    counts = dict.fromkeys(CASES, 0)
    if journal.exists():
        for line in journal.read_text(encoding="utf8").splitlines():
            try:
                row = json.loads(line)
                if isinstance(row, list) and len(row) >= 4 and row[3] == "Grader CML Blind":
                    number = str(row[1]).zfill(2)
                    if number in counts:
                        counts[number] += 1
            except ValueError:
                continue
    least = min(counts.values())
    return secrets.choice([n for n, count in counts.items() if count == least])


def topic_results(number, before, after, chosen):
    """Group by failing skill, preserving the distinction between regression and dependency."""
    codes = CASES[number][0].split()
    rows = {}
    for k, state in after.items():
        if state == "wartet" or (k not in chosen and state == "gelöst"):
            continue
        code = codes[0] if len(codes) == 1 else codes[k-1]
        entry = rows.setdefault(code, {"code": code, "ok": True})
        if state != "gelöst":
            entry["ok"] = False
            if before.get(k) == "gelöst":
                entry["cause"] = "impact"
            else:
                entry.setdefault("cause", "evidence")
    return list(rows.values())
