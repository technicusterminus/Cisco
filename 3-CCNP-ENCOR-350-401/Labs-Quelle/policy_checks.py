"""Policy checks for the numbered ENCOR labs, using only submitted evidence."""
import ipaddress
import re
from collections import defaultdict


def prefix_policy(config):
    """Normalize an IPv4 prefix list to accepted intervals for each length.

    Sequence numbers order the clauses but are not part of the outcome.
    Subtract all earlier matches, including denies, before adding a permit.
    """
    lists = defaultdict(dict)
    for line in config.splitlines():
        if not line.startswith("ip prefix-list "):
            continue
        match = re.fullmatch(
            r"ip prefix-list (\S+) (?:seq (\d+) )?(permit|deny) (\S+)"
            r"(?: ge (\d+))?(?: le (\d+))?", " ".join(line.split()))
        if not match:
            if re.match(r"ip prefix-list \S+ description ", line):
                continue
            raise ValueError("prefix-list")
        name, seq, action, cidr, ge, le = match.groups()
        net = ipaddress.IPv4Network(cidr)
        low = int(ge or net.prefixlen)
        high = int(le or (32 if ge else net.prefixlen))
        rules = lists[name]
        order = int(seq) if seq else max(rules, default=0) + 5
        if order in rules or not net.prefixlen <= low <= high <= 32:
            raise ValueError("prefix-list")
        rules[order] = (action, net, low, high)
    return {name: accepted(rules) for name, rules in lists.items()}


def accepted(rules):
    result = []
    for length in range(33):
        entries = [(int(net.network_address), int(net.broadcast_address) + 1, action)
                   for _, (action, net, lo, hi) in sorted(rules.items()) if lo <= length <= hi]
        # Every possible prefix start within one interval has the same verdict.
        edges = sorted({edge for start, stop, _ in entries for edge in (start, stop)})
        for left, right in zip(edges, edges[1:]):
            verdict = next((action for start, stop, action in entries if start <= left < stop), "deny")
            if verdict == "permit":
                if result and result[-1][0] == length and result[-1][2] == left:
                    left = result.pop()[1]
                result.append((length, left, right))
    return result


def acl_line(cmd):
    cmd = re.sub(r"^(\d+) (permit |deny )", r"\2", cmd)
    cmd = re.sub(r"\beq www\b", "eq 80", cmd)
    cmd = re.sub(r"\beq domain\b", "eq 53", cmd)
    for service, port in (("telnet", 23), ("ssh", 22), ("https", 443)):
        cmd = re.sub(r"\beq "+service+r"\b", "eq "+str(port), cmd)
    cmd = re.sub(r"\b0\.0\.0\.0 255\.255\.255\.255\b", "any", cmd)
    return re.sub(r"\b(\d+\.\d+\.\d+\.\d+) 0\.0\.0\.0\b", r"host \1", cmd)


def access_lists(config):
    """Preserve IOS first-match order. Ignore remarks and printed line numbers."""
    groups = defaultdict(list)
    current = None
    for line in config.splitlines():
        if not line.strip():
            continue
        cmd = acl_line(" ".join(line.split()))
        if not line[0].isspace():
            current = None
            header = re.fullmatch(r"ip access-list (?:extended|standard) (\S+)", cmd)
            if header:
                current = header[1]
            numbered = re.fullmatch(r"access-list (\d+) ((?:permit|deny) .+)", cmd)
            if numbered:
                groups[numbered[1]].append(numbered[2])
        elif current and cmd.startswith(("permit ", "deny ")):
            groups[current].append(cmd)
    return groups


def same_acl(expected, actual):
    # Neighboring permits with the same action can be reordered. Keep denies,
    # logging and all changes of action as explicit boundaries.
    def groups(lines):
        result = []
        for line in lines:
            if line.startswith("permit ") and " log" not in line:
                if not result or not isinstance(result[-1], set):
                    result.append(set())
                result[-1].add(line)
            else:
                result.append(line)
        return result
    return groups(expected) == groups(actual)


def policy_errors(n, host, target, cfg):
    errors = set()
    if n in (24, 27, 34):
        try:
            submitted = prefix_policy(cfg)
            for name, rules in prefix_policy(target).items():
                if submitted.get(name) != rules:
                    errors.add(("Prefix-Liste " + name,))
        except ValueError:
            errors.add(("Prefix-Liste ungültig",))
    if n in (4, 9, 10, 17, 23, 29, 32, 33):
        submitted = access_lists(cfg)
        for name, lines in access_lists(target).items():
            if not same_acl(lines, submitted.get(name, [])):
                errors.add(("ACL " + name,))
    if n == 3 and host == "R1":
        rules = re.findall(r"^ip as-path access-list 1 (permit|deny) +(.+?) *$", cfg, re.M)
        if rules not in ([("permit", "^$")], [("permit", "^$"), ("deny", ".*")]):
            errors.add(("BGP-Transitfilter",))
    return errors
