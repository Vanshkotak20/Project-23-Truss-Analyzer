"""Small linear algebra routines implemented without NumPy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

Matrix = Sequence[Sequence[float]]


@dataclass(frozen=True)
class LinearSolution:
    """Result of solving A x = b by row reduction."""

    status: str  # unique, infinite, or inconsistent
    values: tuple[float, ...]  # particular solution; free variables are set to zero
    rank: int
    pivot_columns: tuple[int, ...]


def _validate_matrix(matrix: Matrix, ncols: int | None = None) -> tuple[list[list[float]], int]:
    rows = [list(map(float, row)) for row in matrix]
    width = len(rows[0]) if rows else (ncols or 0)
    if any(len(row) != width for row in rows):
        raise ValueError("All matrix rows must have the same number of columns.")
    if ncols is not None and rows and width != ncols:
        raise ValueError("The supplied column count does not match the matrix.")
    return rows, width


def _rref(matrix: Matrix, ncols: int | None = None, tolerance: float = 1e-10):
    """Return a reduced row-echelon copy and its pivot columns."""
    work, width = _validate_matrix(matrix, ncols)
    pivot_columns: list[int] = []
    pivot_row = 0
    for column in range(width):
        if pivot_row >= len(work):
            break
        best = max(range(pivot_row, len(work)), key=lambda r: abs(work[r][column]))
        if abs(work[best][column]) <= tolerance:
            continue
        work[pivot_row], work[best] = work[best], work[pivot_row]
        pivot = work[pivot_row][column]
        work[pivot_row] = [value / pivot for value in work[pivot_row]]
        for row_index, row in enumerate(work):
            if row_index == pivot_row:
                continue
            factor = row[column]
            if abs(factor) > tolerance:
                work[row_index] = [value - factor * pivot_value for value, pivot_value in zip(row, work[pivot_row])]
        pivot_columns.append(column)
        pivot_row += 1
    for row in work:
        for index, value in enumerate(row):
            if abs(value) <= tolerance:
                row[index] = 0.0
    return work, tuple(pivot_columns), width


def matrix_rank(matrix: Matrix, ncols: int | None = None, tolerance: float = 1e-10) -> int:
    """Compute rank as the number of pivots found by Gaussian elimination."""
    _, pivots, _ = _rref(matrix, ncols=ncols, tolerance=tolerance)
    return len(pivots)


def determinant(matrix: Matrix, tolerance: float = 1e-10) -> float:
    """Compute a square matrix determinant using elimination and pivoting."""
    work, width = _validate_matrix(matrix)
    if len(work) != width:
        raise ValueError("A determinant is defined here only for square matrices.")
    if width == 0:
        return 1.0
    result = 1.0
    sign = 1.0
    for column in range(width):
        best = max(range(column, width), key=lambda r: abs(work[r][column]))
        if abs(work[best][column]) <= tolerance:
            return 0.0
        if best != column:
            work[column], work[best] = work[best], work[column]
            sign *= -1.0
        pivot = work[column][column]
        result *= pivot
        for row_index in range(column + 1, width):
            factor = work[row_index][column] / pivot
            for j in range(column + 1, width):
                work[row_index][j] -= factor * work[column][j]
    return sign * result


def solve_linear_system(matrix: Matrix, rhs: Sequence[float], tolerance: float = 1e-10) -> LinearSolution:
    """Solve A x = b with Gauss-Jordan elimination and partial pivoting.

    For infinitely many solutions, return one particular solution with all
    free variables set to zero. ``status`` distinguishes that case from a
    unique solution and from an inconsistent system.
    """
    coefficients, width = _validate_matrix(matrix)
    if len(coefficients) != len(rhs):
        raise ValueError("The number of right-hand-side values must match the rows of A.")
    augmented = [row + [float(value)] for row, value in zip(coefficients, rhs)]
    pivot_columns: list[int] = []
    pivot_row = 0
    for column in range(width):
        if pivot_row >= len(augmented):
            break
        best = max(range(pivot_row, len(augmented)), key=lambda r: abs(augmented[r][column]))
        if abs(augmented[best][column]) <= tolerance:
            continue
        augmented[pivot_row], augmented[best] = augmented[best], augmented[pivot_row]
        pivot = augmented[pivot_row][column]
        augmented[pivot_row] = [value / pivot for value in augmented[pivot_row]]
        for row_index, row in enumerate(augmented):
            if row_index == pivot_row:
                continue
            factor = row[column]
            if abs(factor) > tolerance:
                augmented[row_index] = [value - factor * pv for value, pv in zip(row, augmented[pivot_row])]
        pivot_columns.append(column)
        pivot_row += 1

    for row in augmented:
        for index, value in enumerate(row):
            if abs(value) <= tolerance:
                row[index] = 0.0
    rank = len(pivot_columns)
    inconsistent = any(
        all(abs(value) <= tolerance for value in row[:width]) and abs(row[width]) > tolerance
        for row in augmented
    )
    values = [0.0] * width
    if not inconsistent:
        for row_index, column in enumerate(pivot_columns):
            values[column] = augmented[row_index][width]
    status = "inconsistent" if inconsistent else ("unique" if rank == width else "infinite")
    return LinearSolution(status, tuple(values), rank, tuple(pivot_columns))


def null_space_basis(matrix: Matrix, ncols: int | None = None, tolerance: float = 1e-10) -> tuple[tuple[float, ...], ...]:
    """Return a basis for the null space of a matrix as a tuple of vectors."""
    reduced, pivots, width = _rref(matrix, ncols=ncols, tolerance=tolerance)
    free_columns = [column for column in range(width) if column not in pivots]
    basis = []
    for free_column in free_columns:
        vector = [0.0] * width
        vector[free_column] = 1.0
        for row_index, pivot_column in enumerate(pivots):
            vector[pivot_column] = -reduced[row_index][free_column]
        basis.append(tuple(vector))
    return tuple(basis)
