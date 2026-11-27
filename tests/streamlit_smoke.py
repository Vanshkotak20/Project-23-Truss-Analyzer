"""Lightweight app-level check using Streamlit's in-process test runner."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest


def click(app, label):
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception, [str(error.value) for error in app.exception]


app = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=30).run()
assert not app.exception, [str(error.value) for error in app.exception]

click(app, "Analyze truss")
assert app.session_state["last_analysis"].status == "stable"

app.selectbox[0].select("King post truss").run()
click(app, "Load example")
click(app, "Analyze truss")
assert app.session_state["last_analysis"].status == "stable"

app.selectbox[0].select("Unstable square frame").run()
click(app, "Load example")
click(app, "Analyze truss")
assert app.session_state["last_analysis"].status in {"unstable", "inconsistent"}
assert app.session_state["last_analysis"].determinant == 0.0

print("Streamlit smoke check passed: initial, king post, and singular examples.")
