"""Build and solve joint force-balance equations for a planar truss."""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot
from typing import Mapping, Sequence

from .linear_algebra import determinant, matrix_rank, null_space_basis, solve_linear_system


@dataclass(frozen=True)
class TrussAnalysis:
    status: str
    message: str
    matrix: tuple[tuple[float, ...], ...]
    rhs: tuple[float, ...]
    equation_labels: tuple[str, ...]
    unknown_labels: tuple[str, ...]
    forces: tuple[tuple[str, float, str], ...]
    rank: int
    determinant: float | None
    force_nullity: int
    mechanism_nullity: int


def _reaction_labels(joint: Mapping) -> list[str]:
    support = str(joint.get("support", "none")).lower()
    label = str(joint["label"])
    if support == "pin":
        return [f"R_{label}x", f"R_{label}y"]
    if support in {"rollery", "roller_y"}:
        return [f"R_{label}y"]
    if support in {"rollerx", "roller_x"}:
        return [f"R_{label}x"]
    if support in {"none", ""}:
        return []
    raise ValueError(f"Unknown support type: {support}")


def build_equilibrium_system(
    joints: Sequence[Mapping], members: Sequence[Mapping], loads: Mapping[str, tuple[float, float]] | None = None
):
    """Return A, b and labels for all horizontal and vertical joint balances."""
    loads = loads or {}
    labels = [str(joint["label"]) for joint in joints]
    if len(set(labels)) != len(labels):
        raise ValueError("Joint labels must be unique.")
    by_label = {str(joint["label"]): joint for joint in joints}
    member_names = [str(member.get("label", f"M{i + 1}")) for i, member in enumerate(members)]
    if len(set(member_names)) != len(member_names):
        raise ValueError("Member labels must be unique.")
    reaction_names = [name for joint in joints for name in _reaction_labels(joint)]
    unknowns = member_names + reaction_names
    reaction_index = {name: len(member_names) + i for i, name in enumerate(reaction_names)}
    rows: list[list[float]] = []
    rhs: list[float] = []
    equation_labels: list[str] = []
    for joint in joints:
        label = str(joint["label"])
        for axis in ("x", "y"):
            row = [0.0] * len(unknowns)
            for member_index, member in enumerate(members):
                start, end = str(member["start"]), str(member["end"])
                if label not in (start, end):
                    continue
                other_label = end if label == start else start
                if other_label not in by_label:
                    raise ValueError(f"Member {member_names[member_index]} refers to missing joint {other_label}.")
                other = by_label[other_label]
                dx, dy = float(other["x"]) - float(joint["x"]), float(other["y"]) - float(joint["y"])
                length = hypot(dx, dy)
                if length <= 1e-12:
                    raise ValueError(f"Member {member_names[member_index]} has zero length.")
                row[member_index] = (dx if axis == "x" else dy) / length
            for reaction in _reaction_labels(joint):
                reaction_axis = reaction[-1]
                if reaction_axis == axis:
                    row[reaction_index[reaction]] = 1.0
            fx, fy = loads.get(label, (0.0, 0.0))
            rows.append(row)
            rhs.append(-float(fx if axis == "x" else fy))
            equation_labels.append(f"{label}_{axis.upper()}")
    return rows, rhs, equation_labels, unknowns


def analyze_truss(
    joints: Sequence[Mapping], members: Sequence[Mapping], loads: Mapping[str, tuple[float, float]] | None = None,
    tolerance: float = 1e-9,
) -> TrussAnalysis:
    """Analyze a truss and distinguish mechanisms from non-unique forces."""
    matrix, rhs, equation_labels, unknowns = build_equilibrium_system(joints, members, loads)
    row_count, column_count = len(matrix), len(unknowns)
    rank = matrix_rank(matrix, ncols=column_count, tolerance=tolerance)
    det = determinant(matrix, tolerance=tolerance) if row_count == column_count else None
    solution = solve_linear_system(matrix, rhs, tolerance=tolerance)
    augmented_rank = matrix_rank([row + [value] for row, value in zip(matrix, rhs)], ncols=column_count + 1, tolerance=tolerance)
    inconsistent = augmented_rank > rank
    mechanism_nullity = max(0, row_count - rank)
    force_nullity = max(0, column_count - rank)
    if inconsistent:
        status, message = "inconsistent", "The entered loads cannot be balanced by the available bars and supports."
    elif mechanism_nullity:
        status, message = "unstable", "The equilibrium matrix has dependent balance equations; the model has a mechanism or lacks support restraint."
    elif force_nullity:
        status, message = "indeterminate", "The structure can balance the loads, but redundant unknown forces prevent a unique member-force solution."
    else:
        status, message = "stable", "The system has a unique force solution for this load case."
    force_rows = []
    for label, value in zip(unknowns, solution.values):
        if label.startswith("M"):
            kind = "TENSION" if value > tolerance else ("COMPRESSION" if value < -tolerance else "ZERO")
        else:
            kind = "REACTION"
        force_rows.append((label, value, kind))
    return TrussAnalysis(
        status=status,
        message=message,
        matrix=tuple(tuple(value for value in row) for row in matrix),
        rhs=tuple(rhs),
        equation_labels=tuple(equation_labels),
        unknown_labels=tuple(unknowns),
        forces=tuple(force_rows),
        rank=rank,
        determinant=det,
        force_nullity=force_nullity,
        mechanism_nullity=mechanism_nullity,
    )
