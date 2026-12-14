"""Synthetic scheduling inputs; units are MiB, seconds and watt-hours."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Node:
    name: str
    ram_mib: int
    speed: float
    watts: float
    capabilities: frozenset[str] = frozenset()
    datasets: frozenset[str] = frozenset()

    def __post_init__(self):
        if not self.name or self.ram_mib <= 0 or not math.isfinite(self.speed) or self.speed <= 0 or not math.isfinite(self.watts) or self.watts < 0:
            raise ValueError('invalid node capacity')


@dataclass(frozen=True)
class Job:
    name: str
    ram_mib: int
    work_seconds: float
    dataset: str = ''
    transfer_mib: int = 0
    requires: frozenset[str] = frozenset()

    def __post_init__(self):
        if not self.name or self.ram_mib <= 0 or not math.isfinite(self.work_seconds) or self.work_seconds <= 0 or self.transfer_mib < 0:
            raise ValueError('invalid job requirements')
