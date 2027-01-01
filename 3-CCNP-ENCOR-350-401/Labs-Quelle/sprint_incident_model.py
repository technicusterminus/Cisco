"""Inputs to the offline multi-device exercises. No device or network access."""
from typing import Callable, NamedTuple


class Fault(NamedTuple):
    host: str
    context: tuple[str, ...]
    target: str
    wrong: str
    why: str
    aliases: tuple[str, ...] = ()


class Probe(NamedTuple):
    label: str
    observed: str
    ok: bool


class Incident(NamedTuple):
    mission: str
    topology: str
    faults: tuple[Fault, ...]
    broken: frozenset[int]
    views: Callable[[frozenset[int]], dict[str, dict[str, str]]]
    probes: Callable[[frozenset[int]], tuple[Probe, ...]]
