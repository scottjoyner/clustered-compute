"""Deterministic, serial-per-node placement, with hard capability gates."""
from dataclasses import dataclass
import math
from model import Job, Node


@dataclass(frozen=True)
class Placement:
    job: str
    node: str
    start: float
    finish: float
    watt_hours: float
    transfer_mib: int


def candidates(job: Job, nodes: list[Node], available: dict[str, float], bandwidth: float):
    if not math.isfinite(bandwidth) or bandwidth <= 0:
        raise ValueError('bandwidth must be positive MiB/s')
    for node in nodes:
        if job.ram_mib > node.ram_mib or not job.requires <= node.capabilities:
            continue
        transfer = job.transfer_mib if job.dataset and job.dataset not in node.datasets else 0
        duration = job.work_seconds / node.speed + transfer / bandwidth
        start = available[node.name]
        yield Placement(job.name, node.name, start, start + duration,
                        duration * node.watts / 3600, transfer)
