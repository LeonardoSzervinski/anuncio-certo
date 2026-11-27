"""Testa a parte de IA sem chamar a API de verdade (usando um cliente falso)."""

import json

from anuncio_certo.ia import AnaliseIA, analisar_com_ia, formatar_reais, montar_prompt

RESPOSTA_FALSA = {
    "categoria": "eletrônico",
    "marca_modelo": "iPhone 15 Pro Max",
    "estado": "novo",
    "caracteristicas": ["na caixa"],
    "informacoes_faltando": ["capacidade de armazenamento", "nota fiscal"],
    "titulo_sugerido": "iPhone 15 Pro Max novo na caixa",
    "descricao_sugerida": "iPhone 15 Pro Max novo, lacrado na caixa.",
    "alerta_golpe": "Pede Pix antecipado e preço muito abaixo do mercado.",
}


class RespostaFalsa:
    text = json.dumps(RESPOSTA_FALSA)


class ModelsFalso:
    def __init__(self):
        self.ultima_chamada = None

    def generate_content(self, **kwargs):
        self.ultima_chamada = kwargs
        return RespostaFalsa()


class ClienteFalso:
    def __init__(self):
        self.models = ModelsFalso()


def test_analisar_com_ia_devolve_dados_estruturados():
    cliente = ClienteFalso()
    analise = analisar_com_ia("IPHONE BARATO", "novo na caixa, pix antecipado", 2500, cliente=cliente)

    assert isinstance(analise, AnaliseIA)
    assert analise.categoria == "eletrônico"
    assert analise.alerta_golpe is not None
    # confere que pedimos JSON no formato do nosso modelo
    config = cliente.models.ultima_chamada["config"]
    assert config["response_mime_type"] == "application/json"
    assert config["response_schema"] is AnaliseIA


def test_prompt_inclui_dados_do_anuncio():
    prompt = montar_prompt("Bicicleta Caloi", "aro 29", 1500.5)
    assert "Bicicleta Caloi" in prompt
    assert "R$ 1.500,50" in prompt
    assert "Nunca invente" in prompt
    assert "maiúsculas normais" in prompt
    assert "não inclua telefone" in prompt


def test_formatar_reais():
    assert formatar_reais(7200) == "R$ 7.200,00"


class ModelsQueSoAceitaUm:
    """Simula o Google recusando o primeiro modelo da lista."""

    def __init__(self, aceito):
        self.aceito = aceito
        self.tentativas = []

    def generate_content(self, **kwargs):
        self.tentativas.append(kwargs["model"])
        if kwargs["model"] != self.aceito:
            raise RuntimeError("404 NOT_FOUND: model not found")
        return RespostaFalsa()


def test_tenta_o_proximo_modelo_quando_um_nao_existe(monkeypatch):
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    cliente = ClienteFalso()
    cliente.models = ModelsQueSoAceitaUm("gemini-3.5-flash-lite")

    analise = analisar_com_ia("Bicicleta", "aro 29", 1500, cliente=cliente)

    assert analise.categoria == "eletrônico"
    assert cliente.models.tentativas == ["gemini-3.5-flash", "gemini-3.5-flash-lite"]


def test_erro_que_nao_e_404_aparece_na_hora(monkeypatch):
    class ModelsSemPermissao:
        def generate_content(self, **kwargs):
            raise RuntimeError("403 PERMISSION_DENIED")

    cliente = ClienteFalso()
    cliente.models = ModelsSemPermissao()
    try:
        analisar_com_ia("Bicicleta", "aro 29", 1500, cliente=cliente)
    except RuntimeError as erro:
        assert "PERMISSION_DENIED" in str(erro)
    else:
        raise AssertionError("deveria ter falhado")
