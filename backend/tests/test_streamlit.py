"""The Streamlit data file must agree with the approved figures, and every page must run."""
import json
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[2] / "streamlit_app"


def test_dashboard_data_reconciles():
    cube = json.loads((APP / "data" / "dashboard.json").read_text(encoding="utf-8"))["cube"]
    night = [r for r in cube if r["segment"] == "night"]
    assert sum(r["orders"] for r in night) == 29343
    assert sum(r["cm0"] - r["store"] for r in night) == pytest.approx(-631513, abs=1)
    assert sum(r["orders"] for r in cube) == 173726


def test_every_streamlit_page_runs():
    testing = pytest.importorskip("streamlit.testing.v1")
    app = testing.AppTest.from_file(str(APP / "app.py"), default_timeout=60).run()
    for page in app.sidebar.radio[0].options:
        app.sidebar.radio[0].set_value(page.split(": ", 1)[-1]).run()
        for mode in (False, True):
            app.main.radio[0].set_value("Dark" if mode else "Light").run()
            assert not app.exception, page
        assert not app.exception, page


def test_intro_is_requested_once_per_session():
    testing = pytest.importorskip("streamlit.testing.v1")
    app = testing.AppTest.from_file(str(APP / "app.py"), default_timeout=60).run()
    assert app.session_state["intro_shown"] is True
    app.main.radio[0].set_value("Light").run()
    assert not app.exception and app.session_state["intro_shown"] is True
