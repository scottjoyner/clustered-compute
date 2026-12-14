"""Compare latency-first and energy-first policies on identical inputs."""
from dataclasses import asdict
from placement import candidates


def simulate(nodes, jobs, bandwidth=100., policy='latency', energy_budget=None):
    if policy not in ('latency', 'energy'):
        raise ValueError('unknown policy')
    if len({n.name for n in nodes}) != len(nodes) or len({j.name for j in jobs}) != len(jobs):
        raise ValueError('duplicate identity')
    if energy_budget is not None and (not 0 <= energy_budget < float('inf')):
        raise ValueError('invalid energy budget')
    free = {n.name: 0. for n in nodes}
    placements, rejected = [], []
    used = 0.
    for job in jobs:
        feasible = list(candidates(job, nodes, free, bandwidth))
        if energy_budget is not None:
            feasible = [p for p in feasible if used + p.watt_hours <= energy_budget]
        if not feasible:
            rejected.append(job.name)
            continue
        key = (lambda p: (p.finish, p.watt_hours, p.node)) if policy == 'latency' else (lambda p: (p.watt_hours, p.finish, p.node))
        p = min(feasible, key=key)
        free[p.node] = p.finish
        used += p.watt_hours
        placements.append(p)
    return {'placements': [asdict(p) for p in placements], 'rejected': rejected,
            'makespan_seconds': max(free.values(), default=0.), 'watt_hours': used,
            'transfer_mib': sum(p.transfer_mib for p in placements)}
