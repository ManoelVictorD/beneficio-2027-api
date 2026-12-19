"""CLI, demo estática, snapshot e identidade."""

import json
from pathlib import Path

from beneficio_2027_api.cli import main
from beneficio_2027_api.core.valores import listar_valores

RAIZ = Path(__file__).resolve().parent.parent


def test_cli_valores(capsys):
    assert main(["valores"]) == 0
    saida = capsys.readouterr().out
    assert "R$ 1.743,00" in saida
    assert "174300 centavos" in saida


def test_cli_valores_json(capsys):
    assert main(["valores", "--json"]) == 0
    corpo = json.loads(capsys.readouterr().out)
    assert corpo["ano"] == 2027


def test_cli_calendario_mes_e_ano(capsys):
    assert main(["calendario", "--final", "1", "--ano", "2027", "--mes", "1"]) == 0
    assert "25/01/2027" in capsys.readouterr().out
    assert main(["calendario", "--final", "0", "--ano", "2027"]) == 0
    assert capsys.readouterr().out.count("competência") == 12


def test_cli_fontes_e_metodologia(capsys):
    assert main(["fontes"]) == 0
    assert "IBGE" in capsys.readouterr().out
    assert main(["metodologia"]) == 0
    assert "centavos" in capsys.readouterr().out


def test_cli_erro_codigo_2(capsys):
    assert main(["calendario", "--final", "10", "--mes", "1"]) == 2
    assert "Erro" in capsys.readouterr().err
    assert main(["valores", "--ano", "2026"]) == 2


def test_cli_sem_comando_mostra_ajuda(capsys):
    assert main([]) == 0
    assert "valores" in capsys.readouterr().out


def test_snapshot_valores():
    esperado = json.loads(
        (RAIZ / "tests" / "snapshots" / "valores.json").read_text(encoding="utf-8")
    )
    assert listar_valores(2027) == esperado


def test_demo_sem_html_injetado_nem_console_nem_externo():
    html = (RAIZ / "demo" / "index.html").read_text(encoding="utf-8")
    js = (RAIZ / "demo" / "app.js").read_text(encoding="utf-8")
    assert "innerHTML" not in js
    assert "console." not in js
    assert "http://" not in html and "http://" not in js
    assert 'src="http' not in html and 'href="http' not in html
    assert "Content-Security-Policy" in html
    assert "frame-ancestors" not in html


def test_demo_identidade_calendario_de_parede():
    css = (RAIZ / "demo" / "styles.css").read_text(encoding="utf-8").lower()
    for cor in ("#fdf6ec", "#14456e", "#d96c1e", "#27795b"):
        assert cor in css
    # Nunca a paleta Armadaine.
    for cor in ("#0a1628", "#00d4b8", "#ffb020"):
        assert cor not in css
    html = (RAIZ / "demo" / "index.html").read_text(encoding="utf-8")
    assert "calendário" in html.lower()
    assert "R$ 1.743,00" in html


def test_demo_estados_e_ui_limitada():
    html = (RAIZ / "demo" / "index.html").read_text(encoding="utf-8")
    for estado in ("carregando", "vazio"):
        assert f'data-estado="{estado}"' in html
    assert 'role="alert"' in html
    assert 'aria-busy="true"' in html
    for arquivo in ("index.html", "app.js", "styles.css"):
        linhas = (RAIZ / "demo" / arquivo).read_text(encoding="utf-8").splitlines()
        assert len(linhas) <= 800, arquivo


def test_demo_espelha_valores_do_nucleo():
    js = (RAIZ / "demo" / "app.js").read_text(encoding="utf-8")
    for valor in listar_valores()["valores"]:
        assert str(valor["valor_centavos"]) in js, valor["id"]


def test_sem_residuo_do_modelo_nem_travessao():
    proibidos = ["anac", "passageiro", "embarque", "split-flap", "073b4c", "\u2014"]
    for caminho in RAIZ.rglob("*"):
        sufixos = {".py", ".js", ".html", ".css", ".md", ".json", ".yml", ".toml", ".txt"}
        if caminho.is_file() and caminho.suffix in sufixos:
            if "visual-baselines" in str(caminho) or "package-lock" in caminho.name:
                continue
            if caminho.name == "test_cli_demo.py":
                continue
            texto = caminho.read_text(encoding="utf-8", errors="ignore").lower()
            for termo in proibidos:
                assert termo not in texto, f"{termo} em {caminho.relative_to(RAIZ)}"


def test_cli_calendario_json(capsys):
    assert main(["calendario", "--final", "1", "--mes", "1", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["data_pagamento"] == "2027-01-25"
    assert main(["calendario", "--final", "1", "--json"]) == 0
    assert len(json.loads(capsys.readouterr().out)["meses"]) == 12


def test_cli_servidor_mock(monkeypatch):
    import uvicorn

    chamadas = []
    monkeypatch.setattr(uvicorn, "run", lambda *a, **k: chamadas.append((a, k)))
    assert main(["servidor", "--porta", "8123"]) == 0
    assert chamadas and chamadas[0][1]["port"] == 8123


def test_modulo_main(monkeypatch):
    import runpy
    import sys

    monkeypatch.setattr(sys, "argv", ["beneficio-2027-api", "valores"])
    try:
        runpy.run_module("beneficio_2027_api", run_name="__main__")
    except SystemExit as exc:
        assert exc.code == 0


def test_workflows_yaml_valido():
    import yaml

    arquivos = sorted((RAIZ / ".github" / "workflows").glob("*.yml"))
    assert arquivos
    for arquivo in arquivos:
        yaml.safe_load(arquivo.read_text(encoding="utf-8"))
