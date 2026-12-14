"""Seeded, synthetic workload comparison. No Ray or cluster connections."""
import argparse
import json
import random
from model import Node, Job
from simulate import simulate


def benchmark(seed=42, count=32):
    if count < 1:
        raise ValueError('count must be positive')
    rng = random.Random(seed)
    nodes = [Node('fast', 8192, 4, 180, frozenset({'gpu'})),
             Node('efficient', 4096, 1.5, 25, datasets=frozenset({'media'})),
             Node('edge', 2048, 1, 12)]
    jobs = [Job(f'job-{i}', rng.choice([1024, 2048, 4096]), rng.randint(10, 120),
                'media', rng.randint(100, 800), frozenset({'gpu'}) if i % 5 == 0 else frozenset())
            for i in range(count)]
    return {'seed': seed, 'jobs': count, 'synthetic': True,
            'policies': {p: simulate(nodes, jobs, policy=p) for p in ('latency', 'energy')}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--count', type=int, default=32)
    args = parser.parse_args()
    print(json.dumps(benchmark(args.seed, args.count), indent=2, sort_keys=True))
