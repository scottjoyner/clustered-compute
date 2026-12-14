import unittest
from model import Node, Job
from simulate import simulate
from benchmark import benchmark


class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.nodes = [Node('fast', 8, 4, 180, frozenset({'gpu'})),
                      Node('slow', 4, 1, 10, datasets=frozenset({'d'}))]

    def test_capability_and_memory(self):
        r = simulate(self.nodes, [Job('gpu', 4, 20, requires=frozenset({'gpu'})), Job('too-big', 9, 1)])
        self.assertEqual(r['placements'][0]['node'], 'fast')
        self.assertEqual(r['rejected'], ['too-big'])

    def test_energy_and_latency(self):
        job = [Job('x', 2, 40)]
        self.assertEqual(simulate(self.nodes, job)['placements'][0]['node'], 'fast')
        self.assertEqual(simulate(self.nodes, job, policy='energy')['placements'][0]['node'], 'slow')
        self.assertEqual(simulate(self.nodes, job, energy_budget=0)['rejected'], ['x'])

    def test_locality_and_serialization(self):
        jobs = [Job(str(i), 2, 40, 'd', 1000) for i in range(2)]
        r = simulate([self.nodes[1]], jobs)
        self.assertEqual(r['transfer_mib'], 0)
        self.assertEqual(r['placements'][1]['start'], 40)
        self.assertEqual(r['makespan_seconds'], 80)

    def test_remote_transfer(self):
        r = simulate([self.nodes[0]], [Job('x', 2, 40, 'd', 1000)], bandwidth=100)
        self.assertEqual(r['makespan_seconds'], 20)
        self.assertEqual(r['transfer_mib'], 1000)

    def test_seeded_benchmark(self):
        self.assertEqual(benchmark(42), benchmark(42))
        for p in benchmark(42)['policies'].values():
            self.assertEqual(len(p['placements']), 32)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            Node('bad', 1, 0, 1)
        with self.assertRaises(ValueError):
            simulate(self.nodes, [Job('x', 1, 1)], bandwidth=0)
        with self.assertRaises(ValueError):
            simulate(self.nodes * 2, [])


if __name__ == '__main__':
    unittest.main()
