import unittest

from gridworld.networking.client import build_request
from gridworld.route_hints import route_hint
from gridworld.world import World


class RouteTests(unittest.TestCase):
    def world(self, *rows):
        world = World()
        world.setup([list(row) for row in rows], [0, 0])
        return world

    def test_two_legs_can_share_cells(self):
        world = self.world("..G", "T##")
        self.assertEqual(route_hint(world, [0, 0], [1, 0])["direction"], "s")
        self.assertEqual(route_hint(world, [1, 0])["direction"], "w")

    def test_goal_blocks_first_leg(self):
        with self.assertRaisesRegex(ValueError, "before the goal"):
            route_hint(self.world(".GT"), [0, 0], [0, 2])

    def test_disconnected_goal(self):
        with self.assertRaisesRegex(ValueError, "from that treasure"):
            route_hint(self.world(".T#G"), [0, 0], [0, 1])

    def test_unavailable_targets(self):
        world = self.world(".TG")
        world.collect_treasure([0, 1])
        for target in ([0, 1], [-1, 0], [False, 0], "T"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                route_hint(world, [0, 0], target)

    def test_follow_hints_around_goal_without_looping(self):
        world = self.world(".GT", "...")
        position = [0, 0]
        seen = set()
        while position != [0, 2]:
            self.assertNotIn(tuple(position), seen)
            self.assertFalse(world.is_goal(position))
            seen.add(tuple(position))
            direction = route_hint(world, position, [0, 2])["direction"]
            dr, dc = {"w": (-1, 0), "s": (1, 0), "a": (0, -1), "d": (0, 1)}[direction]
            position = [position[0] + dr, position[1] + dc]
        self.assertEqual(world.grid[0][2], "T")

    def test_cli(self):
        self.assertEqual(build_request("h"), {"type": "hint"})
        self.assertEqual(build_request("HINT 2 0"), {"type": "hint", "treasure": [2, 0]})
        with self.assertRaises(ValueError):
            build_request("h two three")
