"""Render a real analyzer result diagram for the README and project evidence."""

from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".build" / "matplotlib"))

from math_engine.equilibrium import analyze_truss
from app.visualization import plot_truss
import matplotlib.pyplot as plt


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
loads = {"C": (0.0, -10.0)}
analysis = analyze_truss(joints, members, loads)
figure = plot_truss(joints, members, loads, analysis)
figure.suptitle("Simple span bridge · 10 kN apex load", color="#26342b", fontsize=13, weight="bold")
figure.text(.5, -.015, "Blue: tension   ·   Red: compression", ha="center", color="#657067", fontsize=9)
output = ROOT / "docs" / "screenshots" / "simple-span-result.png"
output.parent.mkdir(parents=True, exist_ok=True)
figure.savefig(output, dpi=180, bbox_inches="tight", facecolor="white")
plt.close(figure)
print(output)
