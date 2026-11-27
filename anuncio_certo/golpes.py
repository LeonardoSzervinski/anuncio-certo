"""Detecção de sinais de golpe em anúncios, usando regras simples.

Essas regras rodam sem IA: são rápidas, não custam nada e dão sempre o
mesmo resultado para o mesmo texto. A IA entra depois, como segunda opinião.
"""

import re
from dataclasses import dataclass


@dataclass
class SinalDeGolpe:
    codigo: str
    descricao: str
    gravidade: int  # 1 = atenção, 2 = suspeito, 3 = grave


# Cada regra: (código, descrição, gravidade, padrão regex)
REGRAS = [
    (
        "pagamento_antecipado",
        "Pede pagamento, sinal ou depósito antes de ver o produto",
        3,
        r"\b(sinal|adiantad[oa]|antecipad[oa]|dep[oó]sito antes|pag(ar|amento) antes|reserva mediante)\b",
    ),
    (
        "pix",
        "Menciona Pix: só pague depois de ver o produto",
        1,
        r"\bpix\b",
    ),
    (
        "contato_fora",
        "Tenta levar a conversa para fora da plataforma",
        2,
        r"\b(whats(app)?|zap|telegram|me chama no|chama no privado)\b|\(?\d{2}\)?\s?9\d{4}-?\d{4}",
    ),
    (
        "urgencia",
        "Cria urgência para a pessoa decidir sem pensar",
        1,
        r"\b(urgente|s[oó] hoje|[uú]ltima unidade|primeiro que chegar|preciso vender r[aá]pido)\b",
    ),
    (
        "link_externo",
        "Contém link externo ou encurtado",
        2,
        r"(https?://|bit\.ly|tinyurl|wa\.me)",
    ),
    (
        "envio_sem_ver",
        "Quer enviar sem a pessoa ver o produto pessoalmente",
        1,
        r"\b(envio pelos correios|mando pelos correios|n[aã]o fa[cç]o entrega em m[aã]os|s[oó] envio)\b",
    ),
]


def detectar_sinais(texto: str) -> list[SinalDeGolpe]:
    """Retorna a lista de sinais de golpe encontrados no texto do anúncio."""
    texto_minusculo = texto.lower()
    encontrados = []
    for codigo, descricao, gravidade, padrao in REGRAS:
        if re.search(padrao, texto_minusculo):
            encontrados.append(SinalDeGolpe(codigo, descricao, gravidade))
    return encontrados


def preco_suspeito(preco_anunciado: float | None, preco_referencia: float | None) -> SinalDeGolpe | None:
    """Marca o anúncio se o preço estiver muito abaixo da referência (menos de 60%)."""
    if not preco_anunciado or not preco_referencia:
        return None
    if preco_anunciado < 0.6 * preco_referencia:
        return SinalDeGolpe(
            "preco_muito_baixo",
            f"Preço {preco_anunciado / preco_referencia:.0%} da referência informada",
            3,
        )
    return None


def nivel_de_risco(sinais: list[SinalDeGolpe]) -> str:
    """Resume os sinais em um nível: baixo, médio ou alto."""
    pontos = sum(s.gravidade for s in sinais)
    if pontos >= 5:
        return "alto"
    if pontos >= 2:
        return "médio"
    return "baixo"
