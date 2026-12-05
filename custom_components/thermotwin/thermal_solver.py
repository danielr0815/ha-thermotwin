"""Conservative backward Euler for passive, capacity-weighted networks."""

from dataclasses import dataclass, field
from functools import lru_cache
from math import fsum


@lru_cache(maxsize=128)
def _factor(
    time_diagonal: tuple[float, ...], edges: tuple[tuple[int, int, float], ...],
    boundaries: tuple[tuple[int, float], ...],
) -> tuple[tuple, tuple]:
    """Keep the original elimination order for each complete coefficient matrix."""
    size = len(time_diagonal)
    matrix = [[0.0] * size for _ in time_diagonal]
    for node, diagonal in enumerate(time_diagonal):
        matrix[node][node] = diagonal
    for source, target, conductance in edges:
        matrix[target][target] += conductance
        matrix[target][source] -= conductance
    for node, conductance in boundaries:
        matrix[node][node] += conductance

    operations = []
    for column in range(size):
        pivot = matrix[column][column]
        for row_number in range(column + 1, size):
            row = matrix[row_number]
            if row[column]:
                ratio = row[column] / pivot
                for index in range(column + 1, size):
                    row[index] -= ratio * matrix[column][index]
                operations.append((column, row_number, ratio))
    rows = tuple(
        (row[index], tuple((column, value) for column, value in enumerate(row) if column > index and value))
        for index, row in enumerate(matrix)
    )
    return tuple(operations), rows


@dataclass
class LinearBalance:
    capacities: tuple[float, ...]
    edges: list[tuple[int, int, float]] = field(default_factory=list)
    boundaries: list[tuple[int, float, float]] = field(default_factory=list)

    def reciprocal(self, first: int, second: int, conductance: float) -> None:
        self.edges.extend(((first, second, conductance), (second, first, conductance)))

    def advance(
        self, previous: list[float], seconds: float, loads: list[float],
    ) -> tuple[list[float], tuple[float, ...]]:
        """Rows contain capacity/dt and passive outflow on the diagonal.

        Off-diagonal entries are non-positive. Strict diagonal dominance
        ensures the inverse is nonnegative, so a passive step cannot create
        new extrema. Heat and tracer differences use identical edge semantics.
        """
        time_diagonal = tuple(capacity / seconds for capacity in self.capacities)
        size = len(previous)
        rhs = [scale * value + load for scale, value, load in zip(time_diagonal, previous, loads, strict=True)]
        for node, conductance, value in self.boundaries:
            rhs[node] += conductance * value

        operations, rows = _factor(
            time_diagonal, tuple(self.edges), tuple((node, conductance) for node, conductance, _ in self.boundaries),
        )
        for column, row_number, ratio in operations:
            rhs[row_number] -= ratio * rhs[column]

        result = [0.0] * size
        for index in range(size - 1, -1, -1):
            diagonal, coefficients = rows[index]
            weighted = fsum(value * result[column] for column, value in coefficients)
            result[index] = (rhs[index] - weighted) / diagonal

        flux = loads.copy()
        for source, target, conductance in self.edges:
            flux[target] += conductance * (result[source] - result[target])
        for node, conductance, value in self.boundaries:
            flux[node] += conductance * (value - result[node])
        # Diagnose numerical equation residual, including external terms.
        residual = tuple(
            abs(scale * (after - before) - net)
            for scale, before, after, net in zip(time_diagonal, previous, result, flux, strict=True)
        )
        return result, residual
