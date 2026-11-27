"""Interactive Streamlit interface for the Project 23 truss analyzer."""

from __future__ import annotations

import sys
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from db.database import DEFAULT_DB, list_designs, load_design, save_design
from ds.graph import TrussGraph, sort_members_by_force
from math_engine.equilibrium import TrussAnalysis, analyze_truss
from app.visualization import plot_truss

st.set_page_config(page_title="Span | Truss Analyzer", page_icon="⌂", layout="wide")

PRESETS = {
    "Simple span bridge": {
        "name": "Simple span bridge",
        "joints": [
            {"label": "A", "x": 0.0, "y": 0.0, "support": "pin"},
            {"label": "B", "x": 6.0, "y": 0.0, "support": "roller_y"},
            {"label": "C", "x": 3.0, "y": 3.0, "support": "none"},
        ],
        "members": [
            {"label": "M1", "start": "A", "end": "B"},
            {"label": "M2", "start": "A", "end": "C"},
            {"label": "M3", "start": "B", "end": "C"},
        ],
        "loads": {"C": (0.0, -10.0)},
    },
    "King post truss": {
        "name": "King post truss",
        "joints": [
            {"label": "A", "x": 0.0, "y": 0.0, "support": "pin"},
            {"label": "B", "x": 4.0, "y": 0.0, "support": "none"},
            {"label": "C", "x": 8.0, "y": 0.0, "support": "roller_y"},
            {"label": "D", "x": 2.0, "y": 3.0, "support": "none"},
            {"label": "E", "x": 6.0, "y": 3.0, "support": "none"},
        ],
        "members": [
            {"label": "M1", "start": "A", "end": "B"},
            {"label": "M2", "start": "B", "end": "C"},
            {"label": "M3", "start": "A", "end": "D"},
            {"label": "M4", "start": "D", "end": "E"},
            {"label": "M5", "start": "E", "end": "C"},
            {"label": "M6", "start": "D", "end": "B"},
            {"label": "M7", "start": "D", "end": "C"},
        ],
        "loads": {"D": (0.0, -6.0), "E": (0.0, -12.0)},
    },
    "Unstable square frame": {
        "name": "Unstable square frame",
        "joints": [
            {"label": "A", "x": 0.0, "y": 0.0, "support": "pin"},
            {"label": "B", "x": 5.0, "y": 0.0, "support": "roller_y"},
            {"label": "C", "x": 5.0, "y": 4.0, "support": "none"},
            {"label": "D", "x": 0.0, "y": 4.0, "support": "none"},
        ],
        "members": [
            {"label": "M1", "start": "A", "end": "B"},
            {"label": "M2", "start": "B", "end": "C"},
            {"label": "M3", "start": "C", "end": "D"},
            {"label": "M4", "start": "D", "end": "A"},
            {"label": "M5", "start": "A", "end": "B"},
        ],
        "loads": {"C": (5.0, -8.0)},
    },
}
SUPPORT_LABELS = {"none": "None", "pin": "Pin", "roller_y": "Roller Y", "roller_x": "Roller X"}
SUPPORT_CODES = {value: key for key, value in SUPPORT_LABELS.items()}


def _joint_frame(joints, loads):
    return pd.DataFrame([
        {
            "Joint": joint["label"], "X (m)": float(joint["x"]), "Y (m)": float(joint["y"]),
            "Support": SUPPORT_LABELS.get(joint.get("support", "none"), joint.get("support", "None")),
            "Load X (kN)": float(loads.get(joint["label"], (0.0, 0.0))[0]),
            "Load Y (kN)": float(loads.get(joint["label"], (0.0, 0.0))[1]),
        }
        for joint in joints
    ], columns=["Joint", "X (m)", "Y (m)", "Support", "Load X (kN)", "Load Y (kN)"])


def _member_frame(members):
    return pd.DataFrame([{"Member": m["label"], "Start": m["start"], "End": m["end"]} for m in members],
                        columns=["Member", "Start", "End"])


def _state_from_design(design, design_id=None):
    st.session_state.design_name = design["name"]
    st.session_state.joints_editor = _joint_frame(design["joints"], design["loads"])
    st.session_state.members_editor = _member_frame(design["members"])
    st.session_state.current_design_id = design_id if design_id is not None else design.get("id")
    st.session_state.last_analysis = None
    st.session_state.editor_revision = st.session_state.get("editor_revision", 0) + 1


def _current_model(joint_frame, member_frame):
    if joint_frame.empty:
        raise ValueError("Add at least one joint.")
    joints = []
    loads = {}
    for row in joint_frame.to_dict("records"):
        label = str(row.get("Joint", "")).strip()
        if not label or label.lower() == "nan":
            continue
        support_label = str(row.get("Support", "None"))
        if support_label not in SUPPORT_CODES:
            raise ValueError(f"Unknown support type at joint {label}.")
        x, y = float(row.get("X (m)", 0.0)), float(row.get("Y (m)", 0.0))
        fx, fy = float(row.get("Load X (kN)", 0.0)), float(row.get("Load Y (kN)", 0.0))
        if not all(isfinite(value) for value in (x, y, fx, fy)):
            raise ValueError(f"Coordinates and loads at joint {label} must be finite numbers.")
        joints.append({
            "label": label,
            "x": x,
            "y": y,
            "support": SUPPORT_CODES[support_label],
        })
        loads[label] = (fx, fy)
    if len({j["label"] for j in joints}) != len(joints):
        raise ValueError("Joint labels must be unique.")
    members = []
    for index, row in enumerate(member_frame.to_dict("records"), start=1):
        start, end = str(row.get("Start", "")).strip(), str(row.get("End", "")).strip()
        if start.lower() == "nan" or end.lower() == "nan" or not start or not end:
            continue
        members.append({"label": str(row.get("Member", f"M{index}")).strip() or f"M{index}", "start": start, "end": end})
    if not members:
        raise ValueError("Add at least one member.")
    joint_labels = {joint["label"] for joint in joints}
    for member in members:
        if member["start"] not in joint_labels or member["end"] not in joint_labels:
            raise ValueError(f"{member['label']} refers to a joint that is missing.")
        if member["start"] == member["end"]:
            raise ValueError(f"{member['label']} must connect two different joints.")
    return joints, members, loads


def _format_equation(row, rhs, names):
    terms = []
    for coefficient, name in zip(row, names):
        if abs(coefficient) < 1e-10:
            continue
        magnitude = abs(coefficient)
        value = f"{magnitude:.3f}" if abs(magnitude - 1.0) > 1e-8 else ""
        term = f"{value}{name}"
        if not terms:
            terms.append(f"−{term}" if coefficient < 0 else term)
        else:
            terms.append((" − " if coefficient < 0 else " + ") + term)
    return ("".join(terms) if terms else "0") + f" = {rhs:.3f}"


def _init_state():
    if "joints_editor" not in st.session_state:
        _state_from_design(PRESETS["Simple span bridge"], None)
        st.session_state.current_design_id = None
        st.session_state.editor_revision = 0
    st.session_state.setdefault("design_name", "Simple span bridge")
    st.session_state.setdefault("last_analysis", None)
    st.session_state.setdefault("current_design_id", None)
    st.session_state.setdefault("editor_revision", 0)


_init_state()

st.markdown("## Span · Truss analyzer")
st.caption("Project 23 · Joint equilibrium, member forces, and stability")

with st.sidebar:
    st.subheader("Saved designs")
    try:
        saved_designs = list_designs(DEFAULT_DB)
        if saved_designs:
            selected = st.selectbox("Open a saved design", saved_designs, format_func=lambda d: f"{d['name']}  ·  #{d['id']}")
            if st.button("Open selected design", width="stretch"):
                _state_from_design(load_design(selected["id"], DEFAULT_DB), selected["id"])
                st.rerun()
        else:
            st.caption("Saved designs will appear here.")
    except Exception as error:
        st.error(f"Database could not be opened: {error}")
    st.divider()
    st.caption("Examples")
    selected_preset = st.selectbox("Load a truss example", list(PRESETS))
    if st.button("Load example", width="stretch"):
        _state_from_design(PRESETS[selected_preset], None)
        st.rerun()

st.markdown("### 1 · Set up the truss")
design_name = st.text_input("Design name", key="design_name")
left, right = st.columns([1.15, .85], gap="large")
revision = st.session_state.editor_revision
with left:
    st.markdown("**Joints, supports, and applied loads**")
    joint_frame = st.data_editor(
        st.session_state.joints_editor,
        key=f"joint_editor_{revision}",
        num_rows="dynamic",
        width="stretch",
        hide_index=True,
        column_config={
            "Joint": st.column_config.TextColumn(required=True),
            "X (m)": st.column_config.NumberColumn(step=.5, format="%.2f"),
            "Y (m)": st.column_config.NumberColumn(step=.5, format="%.2f"),
            "Support": st.column_config.SelectboxColumn(options=list(SUPPORT_CODES), required=True),
            "Load X (kN)": st.column_config.NumberColumn(step=1.0, format="%.2f"),
            "Load Y (kN)": st.column_config.NumberColumn(step=1.0, format="%.2f"),
        },
    )
    st.markdown("**Members**")
    member_frame = st.data_editor(
        st.session_state.members_editor,
        key=f"member_editor_{revision}",
        num_rows="dynamic",
        width="stretch",
        hide_index=True,
        column_config={
            "Member": st.column_config.TextColumn(required=True),
            "Start": st.column_config.TextColumn(required=True),
            "End": st.column_config.TextColumn(required=True),
        },
    )
    analyze_button, save_button = st.columns(2)
    analyze_clicked = analyze_button.button("Analyze truss", type="primary", width="stretch")
    save_clicked = save_button.button("Save design", width="stretch")

if analyze_clicked:
    try:
        model_joints, model_members, model_loads = _current_model(joint_frame, member_frame)
        st.session_state.joints_editor = joint_frame
        st.session_state.members_editor = member_frame
        st.session_state.last_analysis = analyze_truss(model_joints, model_members, model_loads)
        st.session_state.current_model = (model_joints, model_members, model_loads)
    except (ValueError, KeyError, TypeError) as error:
        st.error(str(error))
if save_clicked:
    try:
        model_joints, model_members, model_loads = _current_model(joint_frame, member_frame)
        result = st.session_state.last_analysis
        if st.session_state.get("current_model") != (model_joints, model_members, model_loads):
            result = None
        saved_id = save_design(
            design_name, model_joints, model_members, model_loads, result,
            st.session_state.current_design_id, DEFAULT_DB,
        )
        st.session_state.current_design_id = saved_id
        st.success(f"Saved '{design_name}' to the SQLite database.")
    except (ValueError, KeyError, TypeError) as error:
        st.error(str(error))

st.markdown("### 2 · Structure view and results")
try:
    current_joints, current_members, current_loads = _current_model(joint_frame, member_frame)
    current_analysis: TrussAnalysis | None = st.session_state.last_analysis
    if current_analysis and st.session_state.get("current_model") != (current_joints, current_members, current_loads):
        current_analysis = None
    view_col, result_col = st.columns([1.1, .9], gap="large")
    with view_col:
        figure = plot_truss(current_joints, current_members, current_loads, current_analysis)
        st.pyplot(figure, width="stretch")
        import matplotlib.pyplot as plt
        plt.close(figure)
        st.caption("Blue = tension · Red = compression · Green = zero force")
    with result_col:
        if current_analysis is None:
            st.info("Analyze the truss to calculate forces and view the matrix.")
        else:
            status_label = {
                "stable": "Stable · unique solution",
                "unstable": "Unstable · mechanism detected",
                "indeterminate": "Stable but statically indeterminate",
                "inconsistent": "No equilibrium for these loads",
            }[current_analysis.status]
            if current_analysis.status == "stable":
                st.success(status_label)
            else:
                st.warning(status_label)
            st.write(current_analysis.message)
            metric1, metric2, metric3 = st.columns(3)
            metric1.metric("Rank", f"{current_analysis.rank} / {len(current_analysis.matrix)}")
            metric2.metric("Unknowns", len(current_analysis.unknown_labels))
            metric3.metric("det(A)", "Not square" if current_analysis.determinant is None else f"{current_analysis.determinant:.4g}")
            force_data = [
                {"Member": label, "Force (kN)": abs(value), "State": kind}
                for label, value, kind in current_analysis.forces if kind != "REACTION"
            ]
            sorted_force_rows = sorted(force_data, key=lambda row: row["Force (kN)"], reverse=True)
            st.markdown("**Member forces**")
            st.dataframe(pd.DataFrame(sorted_force_rows), hide_index=True, width="stretch")
            st.markdown("**Support reactions**")
            reaction_rows = [{"Reaction": label, "Value (kN)": value} for label, value, kind in current_analysis.forces if kind == "REACTION"]
            st.dataframe(pd.DataFrame(reaction_rows), hide_index=True, width="stretch")

    if current_analysis is not None:
        with st.expander("Joint equilibrium equations", expanded=True):
            for label, row, rhs in zip(current_analysis.equation_labels, current_analysis.matrix, current_analysis.rhs):
                st.code(f"{label}: {_format_equation(row, rhs, current_analysis.unknown_labels)}", language=None)
        with st.expander("Coefficient matrix A and right-hand side b"):
            matrix_frame = pd.DataFrame(current_analysis.matrix, index=current_analysis.equation_labels,
                                        columns=current_analysis.unknown_labels)
            matrix_frame["b"] = current_analysis.rhs
            st.dataframe(matrix_frame, width="stretch")
        with st.expander("Graph structure and force ranking"):
            graph = TrussGraph(current_joints, current_members)
            components = graph.connected_components()
            st.write(f"Connected components: {len(components)} · Isolated joints: {graph.has_isolated_joints() or 'None'}")
            force_lookup = {label: value for label, value, kind in current_analysis.forces if kind != "REACTION"}
            ordered_members = sort_members_by_force(current_members, force_lookup)
            st.write("Members sorted by absolute force (merge sort, O(M log M)):")
            st.write(" → ".join(member["label"] for member in ordered_members))
            st.caption(f"Null-space dimensions: self-stress = {current_analysis.force_nullity}; mechanism = {current_analysis.mechanism_nullity}.")
except (ValueError, KeyError, TypeError) as error:
    st.error(str(error))

st.divider()
st.caption("Learning model: planar, static truss with pin-connected, two-force bars. Results support study; they are not a full structural safety certification.")
