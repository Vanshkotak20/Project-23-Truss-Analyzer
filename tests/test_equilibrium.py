import unittest

from math_engine.equilibrium import analyze_truss, build_equilibrium_system


class TrussEquilibriumTests(unittest.TestCase):
    def setUp(self):
        self.simple_joints = [
            {"label": "A", "x": 0, "y": 0, "support": "pin"},
            {"label": "B", "x": 6, "y": 0, "support": "roller_y"},
            {"label": "C", "x": 3, "y": 3, "support": "none"},
        ]
        self.simple_members = [
            {"label": "M1", "start": "A", "end": "B"},
            {"label": "M2", "start": "A", "end": "C"},
            {"label": "M3", "start": "B", "end": "C"},
        ]

    def test_simple_bridge_reactions_and_member_states(self):
        result = analyze_truss(self.simple_joints, self.simple_members, {"C": (0, -10)})
        self.assertEqual(result.status, "stable")
        forces = {label: (value, kind) for label, value, kind in result.forces}
        self.assertAlmostEqual(forces["R_Ay"][0], 5.0)
        self.assertAlmostEqual(forces["R_By"][0], 5.0)
        self.assertAlmostEqual(forces["M1"][0], 5.0)
        self.assertEqual(forces["M1"][1], "TENSION")
        self.assertAlmostEqual(forces["M2"][0], -7.0710678119)
        self.assertEqual(forces["M2"][1], "COMPRESSION")

    def test_unstable_square_frame_is_singular(self):
        joints = [
            {"label": "A", "x": 0, "y": 0, "support": "pin"},
            {"label": "B", "x": 5, "y": 0, "support": "roller_y"},
            {"label": "C", "x": 5, "y": 4, "support": "none"},
            {"label": "D", "x": 0, "y": 4, "support": "none"},
        ]
        members = [
            {"label": "M1", "start": "A", "end": "B"},
            {"label": "M2", "start": "B", "end": "C"},
            {"label": "M3", "start": "C", "end": "D"},
            {"label": "M4", "start": "D", "end": "A"},
            {"label": "M5", "start": "A", "end": "B"},
        ]
        result = analyze_truss(joints, members, {"C": (5, -8)})
        self.assertEqual(result.status, "inconsistent")
        self.assertEqual(result.determinant, 0.0)
        self.assertLess(result.rank, 8)

    def test_input_errors_are_reported(self):
        with self.assertRaises(ValueError):
            build_equilibrium_system(self.simple_joints, [{"label": "M1", "start": "A", "end": "Z"}])
        duplicate = [self.simple_joints[0], self.simple_joints[0]]
        with self.assertRaises(ValueError):
            build_equilibrium_system(duplicate, [])

    def test_king_post_matches_hand_solution(self):
        joints = [
            {"label": "A", "x": 0, "y": 0, "support": "pin"},
            {"label": "B", "x": 4, "y": 0, "support": "none"},
            {"label": "C", "x": 8, "y": 0, "support": "roller_y"},
            {"label": "D", "x": 2, "y": 3, "support": "none"},
            {"label": "E", "x": 6, "y": 3, "support": "none"},
        ]
        members = [
            {"label": "M1", "start": "A", "end": "B"}, {"label": "M2", "start": "B", "end": "C"},
            {"label": "M3", "start": "A", "end": "D"}, {"label": "M4", "start": "D", "end": "E"},
            {"label": "M5", "start": "E", "end": "C"}, {"label": "M6", "start": "D", "end": "B"},
            {"label": "M7", "start": "D", "end": "C"},
        ]
        result = analyze_truss(joints, members, {"D": (0, -6), "E": (0, -12)})
        self.assertEqual(result.status, "stable")
        forces = {label: (value, kind) for label, value, kind in result.forces}
        self.assertAlmostEqual(forces["M5"][0], -14.4222051019, places=6)
        self.assertEqual(forces["M5"][1], "COMPRESSION")
        self.assertAlmostEqual(forces["M6"][0], 0.0, places=7)


if __name__ == "__main__":
    unittest.main()
