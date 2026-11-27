"""Nota de qualidade do anúncio (0 a 100), com regras simples e explicáveis.

A ideia: anúncio completo vende mais. Cada critério vale pontos, e cada
ponto perdido vira uma dica para o vendedor.
"""

import re
from dataclasses import dataclass, field


@dataclass
class Avaliacao:
    nota: int
    dicas: list[str] = field(default_factory=list)


def avaliar(titulo: str, descricao: str, preco: float | None) -> Avaliacao:
    nota = 0
    dicas = []

    # Título: entre 20 e 70 caracteres costuma ser claro sem ser poluído
    tamanho_titulo = len(titulo.strip())
    if 20 <= tamanho_titulo <= 70:
        nota += 20
    elif tamanho_titulo < 20:
        dicas.append("Título curto: inclua marca, modelo e um diferencial.")
    else:
        dicas.append("Título longo: deixe só o essencial (até 70 caracteres).")

    # Título em CAIXA ALTA passa impressão de spam
    if titulo.isupper() and tamanho_titulo > 3:
        dicas.append("Evite o título todo em letras maiúsculas.")
    else:
        nota += 10

    # Descrição: precisa ter conteúdo
    palavras = len(descricao.split())
    if palavras >= 40:
        nota += 30
    elif palavras >= 15:
        nota += 15
        dicas.append("Descrição pode ter mais detalhes: estado, tempo de uso, motivo da venda.")
    else:
        dicas.append("Descrição muito curta: quem compra precisa de detalhes para decidir.")

    # Preço informado
    if preco and preco > 0:
        nota += 20
    else:
        dicas.append("Informe o preço: anúncios sem preço recebem menos contatos.")

    # Números na descrição (ano, tamanho, km, GB...) indicam informação concreta
    if re.search(r"\d", descricao):
        nota += 10
    else:
        dicas.append("Inclua dados concretos (ano, tamanho, quilometragem, capacidade).")

    # Estado de conservação mencionado
    if re.search(r"\b(novo|usado|seminovo|conservad[oa]|na caixa|garantia|marcas de uso)\b", descricao.lower()):
        nota += 10
    else:
        dicas.append("Diga o estado de conservação (novo, seminovo, marcas de uso).")

    return Avaliacao(nota=min(nota, 100), dicas=dicas)
