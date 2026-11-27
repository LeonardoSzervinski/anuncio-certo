"""Análise do anúncio com IA (Google Gemini, plano gratuito).

A IA faz o que as regras não conseguem: entender o texto, extrair os dados
em formato estruturado (JSON) e reescrever o anúncio de um jeito melhor.
"""

import os

from pydantic import BaseModel, Field

# Modelos tentados em ordem: se o Google não oferecer um deles, o app tenta o próximo.
MODELOS = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-2.5-flash"]


class AnaliseIA(BaseModel):
    categoria: str = Field(description="Categoria do item: imóvel, veículo, eletrônico, móvel, moda ou outro")
    marca_modelo: str | None = Field(description="Marca e modelo, se o anúncio disser")
    estado: str | None = Field(description="Estado de conservação: novo, seminovo, usado ou não informado")
    caracteristicas: list[str] = Field(description="Características objetivas citadas no anúncio")
    informacoes_faltando: list[str] = Field(description="Informações importantes que o comprador vai querer saber e faltam")
    titulo_sugerido: str = Field(description="Título melhorado, até 70 caracteres, com maiúsculas normais (ex.: iPhone 15 Pro Max novo na caixa), nunca todo em maiúsculas ou todo em minúsculas")
    descricao_sugerida: str = Field(description="Descrição reescrita, clara e honesta, sem inventar informações")
    alerta_golpe: str | None = Field(description="Se houver indícios de golpe, explique em uma frase. Senão, null")


INSTRUCOES = """Você é um especialista em anúncios de classificados no Brasil (como OLX, Zap e VivaReal).
Analise o anúncio abaixo e responda no formato pedido.
Regras importantes:
- Nunca invente características que não estão no anúncio.
- Na descrição sugerida, use só as informações dadas; para o que falta, não preencha.
- Na descrição sugerida, não inclua telefone, WhatsApp, links nem pedido de pagamento antecipado: a conversa deve ficar dentro da plataforma.
- Escreva em português do Brasil, com maiúsculas normais: nomes de marcas e modelos como a marca escreve (iPhone, Caloi, Samsung Galaxy).

TÍTULO: {titulo}
PREÇO: {preco}
DESCRIÇÃO:
{descricao}
"""


def formatar_reais(valor: float) -> str:
    """1500.5 -> 'R$ 1.500,50' (formato brasileiro)."""
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def montar_prompt(titulo: str, descricao: str, preco: float | None) -> str:
    preco_texto = formatar_reais(preco) if preco else "não informado"
    return INSTRUCOES.format(titulo=titulo, preco=preco_texto, descricao=descricao)


def analisar_com_ia(titulo: str, descricao: str, preco: float | None, cliente=None) -> AnaliseIA:
    """Envia o anúncio para o Gemini e devolve a análise estruturada.

    O parâmetro `cliente` permite trocar o cliente real por um falso nos testes.
    """
    if cliente is None:
        from google import genai  # importado aqui para os testes rodarem sem a biblioteca

        chave = os.getenv("GEMINI_API_KEY")
        if not chave:
            raise RuntimeError("Defina a variável GEMINI_API_KEY (veja o .env.example).")
        # timeout de 60 s (em milissegundos): se o Google demorar demais, o app avisa em vez de travar
        cliente = genai.Client(api_key=chave, http_options={"timeout": 60_000})

    # GEMINI_MODEL (opcional) entra na frente da lista
    escolhido = os.getenv("GEMINI_MODEL")
    modelos = ([escolhido] if escolhido else []) + [m for m in MODELOS if m != escolhido]

    ultimo_erro = None
    for modelo in modelos:
        try:
            resposta = cliente.models.generate_content(
                model=modelo,
                contents=montar_prompt(titulo, descricao, preco),
                config={
                    "response_mime_type": "application/json",
                    "response_schema": AnaliseIA,
                    "temperature": 0.3,
                },
            )
        except Exception as erro:
            if "NOT_FOUND" not in str(erro) and "404" not in str(erro):
                raise  # outro problema (chave, limite de uso...): não adianta trocar de modelo
            ultimo_erro = erro
            continue
        return AnaliseIA.model_validate_json(resposta.text)

    raise RuntimeError(f"Nenhum modelo do Gemini disponível ({ultimo_erro})")
