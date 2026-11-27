"""SQLite repository for designs, joints, members, loads, and member forces."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "truss_analyzer.sqlite3"
SCHEMA = Path(__file__).with_name("schema.sql")


def connect(db_path: str | Path = DEFAULT_DB) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def managed_connection(db_path: str | Path = DEFAULT_DB):
    """Open, commit or roll back, and always close a database connection."""
    connection = connect(db_path)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(db_path: str | Path = DEFAULT_DB) -> None:
    with managed_connection(db_path) as connection:
        connection.executescript(SCHEMA.read_text(encoding="utf-8"))


def list_designs(db_path: str | Path = DEFAULT_DB) -> list[dict]:
    initialize_database(db_path)
    with managed_connection(db_path) as connection:
        rows = connection.execute(
            "SELECT id, name, created_at, updated_at FROM designs ORDER BY updated_at DESC, id DESC"
        ).fetchall()
        return [dict(row) for row in rows]


def save_design(
    name: str,
    joints: Sequence[Mapping],
    members: Sequence[Mapping],
    loads: Mapping[str, tuple[float, float]],
    analysis=None,
    design_id: int | None = None,
    db_path: str | Path = DEFAULT_DB,
) -> int:
    """Create or replace one design and its latest saved force results."""
    initialize_database(db_path)
    with managed_connection(db_path) as connection:
        with connection:
            if design_id is None:
                cursor = connection.execute("INSERT INTO designs(name) VALUES (?)", (name.strip() or "Untitled truss",))
                design_id = int(cursor.lastrowid)
            else:
                exists = connection.execute("SELECT id FROM designs WHERE id = ?", (design_id,)).fetchone()
                if exists is None:
                    cursor = connection.execute("INSERT INTO designs(name) VALUES (?)", (name.strip() or "Untitled truss",))
                    design_id = int(cursor.lastrowid)
                else:
                    connection.execute(
                        "UPDATE designs SET name = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (name.strip() or "Untitled truss", design_id),
                    )
                    connection.execute("DELETE FROM joints WHERE design_id = ?", (design_id,))

            joint_ids: dict[str, int] = {}
            for joint in joints:
                cursor = connection.execute(
                    "INSERT INTO joints(design_id, label, x, y, support_type) VALUES (?, ?, ?, ?, ?)",
                    (design_id, str(joint["label"]), float(joint["x"]), float(joint["y"]), str(joint.get("support", "none")).lower()),
                )
                joint_ids[str(joint["label"])] = int(cursor.lastrowid)

            member_ids: dict[str, int] = {}
            for index, member in enumerate(members, start=1):
                label = str(member.get("label", f"M{index}"))
                cursor = connection.execute(
                    "INSERT INTO members(design_id, label, start_joint_id, end_joint_id) VALUES (?, ?, ?, ?)",
                    (design_id, label, joint_ids[str(member["start"])], joint_ids[str(member["end"])]),
                )
                member_ids[label] = int(cursor.lastrowid)

            for label, (fx, fy) in loads.items():
                if label in joint_ids:
                    connection.execute(
                        "INSERT INTO loads(design_id, joint_id, fx, fy) VALUES (?, ?, ?, ?)",
                        (design_id, joint_ids[label], float(fx), float(fy)),
                    )

            if analysis is not None:
                for label, value, kind in analysis.forces:
                    if kind == "REACTION" or label not in member_ids:
                        continue
                    connection.execute(
                        "INSERT INTO member_forces(design_id, member_id, force_kn, force_type) VALUES (?, ?, ?, ?)",
                        (design_id, member_ids[label], float(value), kind),
                    )
        return int(design_id)


def load_design(design_id: int, db_path: str | Path = DEFAULT_DB) -> dict:
    initialize_database(db_path)
    with managed_connection(db_path) as connection:
        design = connection.execute("SELECT id, name FROM designs WHERE id = ?", (design_id,)).fetchone()
        if design is None:
            raise KeyError(f"Design {design_id} does not exist.")
        joints_rows = connection.execute(
            "SELECT id, label, x, y, support_type FROM joints WHERE design_id = ? ORDER BY id", (design_id,)
        ).fetchall()
        joint_labels = {int(row["id"]): str(row["label"]) for row in joints_rows}
        members_rows = connection.execute(
            "SELECT label, start_joint_id, end_joint_id FROM members WHERE design_id = ? ORDER BY id", (design_id,)
        ).fetchall()
        loads_rows = connection.execute(
            "SELECT joint_id, fx, fy FROM loads WHERE design_id = ?", (design_id,)
        ).fetchall()
        return {
            "id": int(design["id"]),
            "name": str(design["name"]),
            "joints": [
                {"label": str(row["label"]), "x": float(row["x"]), "y": float(row["y"]), "support": str(row["support_type"])}
                for row in joints_rows
            ],
            "members": [
                {"label": str(row["label"]), "start": joint_labels[int(row["start_joint_id"])], "end": joint_labels[int(row["end_joint_id"])]}
                for row in members_rows
            ],
            "loads": {
                joint_labels[int(row["joint_id"])]: (float(row["fx"]), float(row["fy"])) for row in loads_rows
            },
        }


def saved_member_forces(design_id: int, db_path: str | Path = DEFAULT_DB) -> list[dict]:
    initialize_database(db_path)
    with managed_connection(db_path) as connection:
        rows = connection.execute(
            """SELECT m.label, mf.force_kn, mf.force_type
               FROM member_forces AS mf JOIN members AS m ON m.id = mf.member_id
               WHERE mf.design_id = ? ORDER BY m.id""",
            (design_id,),
        ).fetchall()
        return [dict(row) for row in rows]
