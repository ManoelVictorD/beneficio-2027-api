"""Regressao AUD-02 21/12/2026: coluna DOM 315-351px em 320px."""

from pathlib import Path

CSS = (Path(__file__).resolve().parents[1] / "demo/styles.css").read_text(encoding="utf-8")


def test_grade_do_calendario_encolhe():
    assert "grid-template-columns: repeat(7, minmax(0, 1fr))" in CSS
    assert ".grade .cabeca, .grade .dia { min-width: 0; }" in CSS
