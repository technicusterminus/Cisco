"""Recompute the control cases behind selected multi-answer ENCOR questions."""
import ast
import re
import unittest

import sprint_automation_cases
import sprint_scenarios
import sprint_security_cases


class CaseControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exhibit, cls.options = {}, {}
        for module in (sprint_scenarios, sprint_security_cases, sprint_automation_cases):
            for key, _, prompt, good, bad, _ in module.CASES:
                cls.exhibit[key] = prompt
                cls.options[key] = good + bad

    def check_options(self, key, predicate):
        valid = [o for o in self.options[key] if predicate(o)]
        self.assertEqual(valid, list(self.options[key][:2]), key)

    def test_bundle_failure_domains(self):
        pdus, feeds = self.exhibit["X03"].splitlines()[1:3]
        supply = dict(zip(pdus.split()[1:], feeds.split()[1:], strict=True))

        def feasible(plan):
            _, outlets, _, slots, _, minimum = plan.split()
            cards = slots.split(",")
            worst = min(len(cards) - cards.count(c) for c in set(cards))
            return (len({supply[p] for p in outlets.split("/")}) == 2
                    and worst >= int(minimum) and 10 * worst >= 19)

        self.check_options("X03", feasible)

    def test_onboarding_stages(self):
        anomalies, global_alerts = {}, set()
        for row in self.exhibit["X08"].splitlines()[2:5]:
            site, _, assoc, eap, ack = row.split()
            a, b, c = map(int, (assoc, eap, ack))
            if c > 1500:
                global_alerts.add(site)
            limits = (350, 500, 1000) if site == "C" else (150, 400, 600)
            anomalies[site] = tuple(t > limit for t, limit in zip((a, b-a, c-b), limits))
        self.assertEqual(global_alerts, {"A", "C"})
        self.assertEqual(anomalies["A"], (False, True, False))
        self.assertEqual(anomalies["B"], anomalies["A"])
        self.assertFalse(any(anomalies["C"]))

    def test_vlan_and_forwarding_controls(self):
        rows = [r.split() for r in self.exhibit["X11"].splitlines()[2:5]]
        live = {port: (radius if radius != "-" else vlan, path)
                for port, _, vlan, radius, path, _ in rows}
        self.assertEqual(live["C"], ("30", "U2"))

        def succeeds(option):
            port = option[4]
            vlan, path = live[port]
            if "reauthoriz" in option:
                vlan = "30"
            return vlan == "30" and (path == "U2" or "U2" in option or "restore" in option)

        self.check_options("X11", succeeds)

    def test_final_firewall_matches(self):
        rows = self.exhibit["X14"].splitlines()
        rules = {}
        for row in rows[2:6]:
            seq, _, group, app, transport = row.split()
            rules[seq] = group, app, transport
        result = {}
        for row in rows[7:12]:
            flow, membership, application, service = row.split()
            matches = [seq for seq, (group, app, transport) in rules.items()
                       if group in ["any", *membership.split(",")]
                       and app in ("any", application) and transport in ("any", service)]
            result[flow] = (matches[0], "30" if "30" in matches else matches[0])

        def correct(option):
            flow, first, _, final = option.split()
            return result[flow] == (first, final)

        self.check_options("X14", correct)

    def test_edr_join_uses_event_time(self):
        rows = self.exhibit["X23"].splitlines()
        bindings = {r.split()[0]: r.split()[1:] for r in rows[2:5]}
        affected = set()
        for row in rows[6:11]:
            stamp, port, digest, event = row.split(maxsplit=3)
            minute = int(stamp.split(":")[1]) - 3
            if minute > 0 and digest == "H9" and event.startswith("process start"):
                affected.add(bindings[port][int(minute >= 20)])
        self.check_options("X23", lambda o: o.split()[1] in affected)

    def test_api_effective_permissions(self):
        grants = {}
        for row in self.exhibit["X26"].splitlines()[2:7]:
            cells = row.split()
            for start in range(0, len(cells), 4):
                name, *sites = cells[start:start+4]
                grants[name] = {(method, site) for method, values in
                                zip(("GET", "PATCH", "PUT"), sites, strict=True)
                                for site in values.split(",") if site != "-"}

        def conforms(option):
            _, token, _, _, first, _, second = option.split()
            roles = grants[first] | grants[second] | {("GET", "8")}
            return grants[token] & roles == {("GET", "7"), ("GET", "8"), ("PATCH", "7")}

        self.check_options("X26", conforms)

    def test_containment_and_role_boundaries(self):
        late = set()
        for row in self.exhibit["X29"].splitlines()[2:7]:
            host, detected, offset, _, active, acl = row.split()
            start = int(detected[-2:]) - int(offset)
            # Q3 tests source port 443, so the 51000 probe is still passing.
            end = 15 if active == "pending" or acl == "Q3" else int(active[-2:])
            if end - start > 5:
                late.add(host)
        self.check_options("X29", lambda o: o.split()[1] in late)

        eligible, access = set(), set()
        for row in self.exhibit["X36"].splitlines()[2:7]:
            client, agent, beat, tamper, session, prior, request, result = row.split()
            if float(agent) >= 5.2 and beat >= "14:45" and tamper == "on":
                eligible.add(client)
            # P1 covers .8-.11 and P3 includes 443. P2 covers only .8-.9.
            if (request if result == "ACK" else prior) in {"P1", "P3"}:
                access.add(session)
        self.assertEqual(eligible - access, {"s46"})
        self.check_options("X36", lambda o: o.split()[1] in access - eligible)

    def test_inventory_pagination(self):
        rows = [r.split()[1:] for r in self.exhibit["X39"].splitlines()[2:9]]

        def trace(step, limit):
            offsets, ids = [1], []
            for _ in range(limit):
                start = offsets[-1] - 1
                page = rows[start:start+3]
                hits = [r for r in page if r[2] == "Unreachable"]
                switches = [r[0] for r in hits if r[1] == "switch"]
                ids.extend(switches)
                offsets.append(offsets[-1] + len((page, hits, switches)[step]))
            return offsets, ids

        self.assertEqual(trace(1, 3), ([1, 3, 4, 5], ["c3", "c3", "f6"]))
        self.assertEqual(trace(0, 3), ([1, 4, 7, 8], ["c3", "f6"]))
        self.assertEqual(trace(2, 2)[0], [1, 2, 3])

    def test_branch_poll_deadline(self):
        pull, batch = map(int, re.findall(r"\d+", self.exhibit["X42"].splitlines()[1]))

        def allowed(option):
            period, readback = map(int, re.findall(r"\d+", option))
            return (option.startswith("Branch HTTPS pull, local NETCONF")
                    and period + pull + 2 * batch + readback <= 480)

        self.check_options("X42", allowed)

    def test_inventory_join_and_bfd_sequences(self):
        rows = self.exhibit["X45"].splitlines()
        inventory = {}
        for row in rows[2:7]:
            device, site, ip, _ = row.split()
            inventory[site, device] = ip[-2:]
        suffixes = rows[7].split()[3:]
        observations = {}
        for row in rows[8:10]:
            color, _, seq, *states = row.split()
            for suffix, state in zip(suffixes, states, strict=True):
                observations[suffix, color] = int(seq), state
        for suffix, color, seq, state in re.findall(r"(\.\d) (\w+) (\d+) (\w+)", rows[11]):
            if int(seq) > observations[suffix, color][0]:
                observations[suffix, color] = int(seq), state

        def outage(option):
            _, site, device = option.split()
            ip = inventory[site, device]
            return all(observations[ip, color][1] == "down" for color in ("MPLS", "INET"))

        self.check_options("X45", outage)

    def test_agent_cache_and_remote_writes(self):
        first = second = cache = "A"
        snapshots = {}
        for minute in range(3, 21):
            intent = "D" if minute >= 16 else "B" if minute >= 6 else "A"
            if minute == 4:
                first = second = "C"
            if minute == 18:
                first = "C"
            if minute % 5 == 0:
                if minute >= 11:
                    cache = intent
                first = cache
            if minute % 5 == 2 and minute >= 14:
                second = intent
            snapshots[minute] = first, second

        def correct(option):
            stamp, _, r1, _, r2 = option.split()
            return snapshots[int(stamp[3:5])] == (r1, r2)

        self.check_options("X53", correct)

    def test_bfd_service_policy(self):
        sessions = {}
        for row in self.exhibit["X54"].splitlines():
            if not row.startswith(" "):
                continue
            seq, peer, color, state, loss = row.split()
            key = peer, color
            if key not in sessions or int(seq) > sessions[key][0]:
                sessions[key] = int(seq), state, loss

        def correct(option):
            peer, traffic, count = option.split()
            available = [color for (edge, color), (_, state, loss) in sessions.items()
                         if edge == peer and state == "up"
                         and (traffic == "data" or (float(loss.rstrip("%")) <= 1
                              and (peer == "R8" or color == "biz-internet")))]
            return len(available) == int(count)

        self.check_options("X54", correct)

    def test_failed_rollback_and_retry(self):
        rows = self.exhibit["X57"].splitlines()
        state = {k: int(v) for k, v in re.findall(r"([A-F])=(\d)", rows[2])}
        data = ast.parse("\n".join(rows[3:8]))
        self.assertEqual(state, {arg.arg: ast.literal_eval(arg.value)
                                 for arg in data.body[0].value.keywords})
        target = dict(A=2, B=2, C=1, D=1, E=1, F=1)

        def difference():
            return {k: v for k, v in target.items() if state[k] != v}

        self.assertEqual(difference(), {"B": 2, "D": 1, "F": 1})
        for name, value in difference().items():
            if name == "D":
                break
            state[name] = value
        self.assertEqual(sum(state.values()), 10)
        self.assertEqual(difference(), {"D": 1, "F": 1})
        state.update(difference())
        self.assertEqual(difference(), {})
        self.assertEqual(sum(state.values()), 8)


if __name__ == "__main__":
    unittest.main()
