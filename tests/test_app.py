"""Testa a tela de ponta a ponta com o simulador do próprio Streamlit (sem abrir navegador)."""

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402


def abrir_app(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)  # sem chave: testa o caminho sem IA
    app = AppTest.from_file("../app.py", default_timeout=30)
    app.run()
    return app


def test_tela_abre_sem_erros(monkeypatch):
    app = abrir_app(monkeypatch)
    assert not app.exception
    assert app.title[0].value == "🏷️ Anúncio Certo"


def test_analisa_exemplo_de_golpe(monkeypatch):
    app = abrir_app(monkeypatch)
    app.selectbox[0].select("iPhone com cara de golpe").run()
    app.button[0].click().run()

    assert not app.exception
    metricas = {m.label: m.value for m in app.metric}
    assert metricas["Risco de golpe"] == "ALTO"
    # Sem chave da IA, o app avisa e mantém a análise por regras
    assert app.error and "continua válida" in app.error[0].value
