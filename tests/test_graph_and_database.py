import tempfile
import unittest
import sqlite3
from pathlib import Path

from db.database import list_designs, load_design, save_design, saved_member_forces
from ds.graph import TrussGraph, sort_members_by_force
from math_engine.equilibrium import analyze_truss

TEMP_ROOT = Path(__file__).resolve().parents[1] / "tmp"
TEMP_ROOT.mkdir(parents=True, exist_ok=True)


class GraphTests(unittest.TestCase):
    def test_components_and_isolated_joint(self):
        graph = TrussGraph(
            [{"label": "A"}, {"label": "B"}, {"label": "C"}, {"label": "D"}],
            [{"label": "M1", "start": "A", "end": "B"}, {"label": "M2", "start": "B", "end": "C"}],
        )
        self.assertEqual(graph.connected_components(), [["A", "B", "C"], ["D"]])
        self.assertEqual(graph.has_isolated_joints(), ["D"])

    def test_force_sort_order_and_stability(self):
        members = [{"label": "M1"}, {"label": "M2"}, {"label": "M3"}]
        forces = {"M1": 3, "M2": -8, "M3": 8}
        self.assertEqual([m["label"] for m in sort_members_by_force(members, forces)], ["M2", "M3", "M1"])
        self.assertEqual([m["label"] for m in sort_members_by_force(members, forces, descending=False)], ["M1", "M2", "M3"])

    def test_unknown_graph_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            TrussGraph([{"label": "A"}], [{"label": "M1", "start": "A", "end": "B"}])


class DatabaseTests(unittest.TestCase):
    def test_sample_sql_loads_into_fresh_schema(self):
        with tempfile.TemporaryDirectory(dir=TEMP_ROOT) as directory:
            db_path = Path(directory) / "sample.sqlite3"
            schema = Path(__file__).resolve().parents[1] / "db" / "schema.sql"
            sample = Path(__file__).resolve().parents[1] / "db" / "sample_data.sql"
            connection = sqlite3.connect(db_path)
            try:
                connection.execute("PRAGMA foreign_keys = ON")
                connection.executescript(schema.read_text(encoding="utf-8"))
                connection.executescript(sample.read_text(encoding="utf-8"))
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM joints").fetchone()[0], 3)
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM members").fetchone()[0], 3)
                self.assertEqual(connection.execute("SELECT fy FROM loads").fetchone()[0], -10.0)
            finally:
                connection.close()

    def test_design_and_force_round_trip(self):
        with tempfile.TemporaryDirectory(dir=TEMP_ROOT) as directory:
            db_path = Path(directory) / "trusses.sqlite3"
            joints = [
                {"label": "A", "x": 0, "y": 0, "support": "pin"},
                {"label": "B", "x": 6, "y": 0, "support": "roller_y"},
                {"label": "C", "x": 3, "y": 3, "support": "none"},
            ]
            members = [
                {"label": "M1", "start": "A", "end": "B"},
                {"label": "M2", "start": "A", "end": "C"},
                {"label": "M3", "start": "B", "end": "C"},
            ]
            loads = {"C": (0, -10)}
            analysis = analyze_truss(joints, members, loads)
            design_id = save_design("Test bridge", joints, members, loads, analysis, db_path=db_path)
            loaded = load_design(design_id, db_path)
            self.assertEqual(loaded["name"], "Test bridge")
            self.assertEqual(loaded["members"], members)
            self.assertEqual(loaded["loads"], loads)
            saved_forces = saved_member_forces(design_id, db_path)
            self.assertEqual(len(saved_forces), 3)
            self.assertEqual([item["name"] for item in list_designs(db_path)], ["Test bridge"])

    def test_update_replaces_existing_design_rows(self):
        with tempfile.TemporaryDirectory(dir=TEMP_ROOT) as directory:
            db_path = Path(directory) / "trusses.sqlite3"
            joints = [{"label": "A", "x": 0, "y": 0, "support": "pin"}, {"label": "B", "x": 1, "y": 0, "support": "roller_y"}]
            members = [{"label": "M1", "start": "A", "end": "B"}]
            design_id = save_design("Initial", joints, members, {}, db_path=db_path)
            updated_id = save_design("Updated", joints, members, {}, design_id=design_id, db_path=db_path)
            self.assertEqual(updated_id, design_id)
            self.assertEqual(load_design(design_id, db_path)["name"], "Updated")
            self.assertEqual(len(list_designs(db_path)), 1)


if __name__ == "__main__":
    unittest.main()
