"""Optional UI integration test."""
from pathlib import Path

import pytest


def test_dashboard_workflow():
    module = pytest.importorskip('streamlit.testing.v1')
    app = module.AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run()
    assert not app.exception
    app.text_area[0].set_value('The fee is $20.')
    app.text_area[1].set_value('The fee is $30.')
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[0].value == '0%'
    assert any(metric.label == 'CONTRADICTED' and metric.value == '1' for metric in app.metric)
