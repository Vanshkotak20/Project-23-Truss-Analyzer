"""Matplotlib drawing routine shared by the app and its documentation sample."""

from __future__ import annotations

import matplotlib.pyplot as plt


def plot_truss(joints, members, loads, analysis=None):
    """Draw joints, supports, applied loads, and analyzed axial member forces."""
    figure, axis = plt.subplots(figsize=(8.0, 4.7), constrained_layout=True)
    coordinates = {joint["label"]: (float(joint["x"]), float(joint["y"])) for joint in joints}
    force_rows = {label: (value, kind) for label, value, kind in analysis.forces} if analysis else {}
    max_force = max((abs(value) for label, (value, kind) in force_rows.items() if kind != "REACTION"), default=1.0) or 1.0
    for member in members:
        start, end = coordinates[member["start"]], coordinates[member["end"]]
        value, kind = force_rows.get(member["label"], (0.0, ""))
        color = {"TENSION": "#5689a5", "COMPRESSION": "#cf7064", "ZERO": "#879780"}.get(kind, "#81947c")
        width = 2.0 + 3.0 * abs(value) / max_force if analysis else 2.5
        axis.plot([start[0], end[0]], [start[1], end[1]], color=color, linewidth=width,
                  solid_capstyle="round", zorder=2)
        mid_x, mid_y = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        label = f"{member['label']}  {abs(value):.2f}" if analysis else member["label"]
        axis.text(mid_x, mid_y, label, fontsize=8, ha="center", va="center",
                  bbox={"boxstyle": "round,pad=0.23", "facecolor": "white", "edgecolor": "#e5e9e2", "alpha": .93}, zorder=4)
    for joint in joints:
        label = joint["label"]
        x, y = coordinates[label]
        axis.scatter([x], [y], s=48, facecolor="white", edgecolor="#557653", linewidth=1.6, zorder=5)
        axis.annotate(label, (x, y), xytext=(7, 7), textcoords="offset points", fontsize=9,
                      weight="bold", color="#26342b")
        support = joint.get("support", "none")
        if support in {"pin", "roller_y", "roller_x"}:
            axis.scatter([x], [y - .16], marker="^", s=90 if support == "pin" else 75,
                         facecolor="#e7eee4", edgecolor="#6f916b", linewidth=1.1, zorder=3)
        fx, fy = loads.get(label, (0.0, 0.0))
        if abs(fx) > 1e-10 or abs(fy) > 1e-10:
            arrow_scale = .35 / max(abs(fx), abs(fy))
            dx, dy = fx * arrow_scale, fy * arrow_scale
            axis.annotate("", xy=(x + dx, y + dy), xytext=(x, y),
                          arrowprops={"arrowstyle": "-|>", "color": "#b18a57", "lw": 1.7}, zorder=6)
            axis.text(x + dx * 1.1, y + dy * 1.1, f"({fx:g}, {fy:g}) kN", fontsize=7, color="#9a7443")
    if coordinates:
        xs, ys = [point[0] for point in coordinates.values()], [point[1] for point in coordinates.values()]
        margin = max(max(xs) - min(xs), max(ys) - min(ys), 1.0) * .25
        axis.set_xlim(min(xs) - margin, max(xs) + margin)
        axis.set_ylim(min(ys) - margin, max(ys) + margin)
    axis.set_aspect("equal", adjustable="box")
    axis.set_xlabel("X (m)", fontsize=8)
    axis.set_ylabel("Y (m)", fontsize=8)
    axis.grid(color="#e9ece7", linewidth=.6)
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color("#dce1d8")
    return figure
