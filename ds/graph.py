"""Adjacency-list graph operations and a from-scratch merge sort."""

from __future__ import annotations

from collections import deque
from typing import Mapping, Sequence


class TrussGraph:
    """A truss represented as joints (vertices) connected by members (edges)."""

    def __init__(self, joints: Sequence[Mapping], members: Sequence[Mapping]):
        self.adjacency: dict[str, list[tuple[str, str]]] = {str(joint["label"]): [] for joint in joints}
        for index, member in enumerate(members, start=1):
            label = str(member.get("label", f"M{index}"))
            start, end = str(member["start"]), str(member["end"])
            if start not in self.adjacency or end not in self.adjacency:
                raise ValueError(f"Member {label} refers to an unknown joint.")
            self.adjacency[start].append((end, label))
            self.adjacency[end].append((start, label))

    def connected_components(self) -> list[list[str]]:
        """Return joint groups; breadth-first search is O(V + E)."""
        seen: set[str] = set()
        components: list[list[str]] = []
        for start in self.adjacency:
            if start in seen:
                continue
            queue = deque([start])
            seen.add(start)
            component = []
            while queue:
                node = queue.popleft()
                component.append(node)
                for neighbor, _ in self.adjacency[node]:
                    if neighbor not in seen:
                        seen.add(neighbor)
                        queue.append(neighbor)
            components.append(component)
        return components

    def has_isolated_joints(self) -> list[str]:
        return [joint for joint, edges in self.adjacency.items() if not edges]


def sort_members_by_force(members: Sequence[Mapping], force_by_label: Mapping[str, float], descending: bool = True) -> list[dict]:
    """Merge-sort member rows by absolute axial force, in O(M log M)."""
    items = [dict(member) for member in members]

    def key(item):
        return abs(float(force_by_label.get(str(item.get("label", "")), 0.0)))

    def merge_sort(values):
        if len(values) <= 1:
            return values
        middle = len(values) // 2
        left, right = merge_sort(values[:middle]), merge_sort(values[middle:])
        merged = []
        i = j = 0
        while i < len(left) and j < len(right):
            left_key, right_key = key(left[i]), key(right[j])
            take_left = left_key >= right_key if descending else left_key <= right_key
            if take_left:
                merged.append(left[i]); i += 1
            else:
                merged.append(right[j]); j += 1
        merged.extend(left[i:]); merged.extend(right[j:])
        return merged

    return merge_sort(items)
