from anuncio_certo.golpes import detectar_sinais, nivel_de_risco, preco_suspeito


def codigos(texto):
    return {s.codigo for s in detectar_sinais(texto)}


def test_detecta_pagamento_antecipado_e_pix():
    resultado = codigos("Faça o Pix antecipado para reservar")
    assert "pagamento_antecipado" in resultado
    assert "pix" in resultado


def test_detecta_contato_por_telefone():
    assert "contato_fora" in codigos("Me liga (61) 99876-5432")


def test_anuncio_normal_nao_tem_sinais():
    texto = "Sofá de 3 lugares, seminovo, retirada no local. Pode vir ver antes."
    assert detectar_sinais(texto) == []


def test_preco_muito_abaixo_da_referencia():
    sinal = preco_suspeito(2500, 6500)
    assert sinal is not None
    assert sinal.codigo == "preco_muito_baixo"


def test_preco_normal_nao_e_suspeito():
    assert preco_suspeito(6000, 6500) is None
    assert preco_suspeito(6000, None) is None


def test_nivel_de_risco():
    assert nivel_de_risco([]) == "baixo"
    sinais = detectar_sinais("pix antecipado, urgente, chama no whats")
    assert nivel_de_risco(sinais) == "alto"


def test_aceitar_pix_sozinho_nao_e_risco_alto():
    sinais = detectar_sinais("Sofá seminovo. Aceito Pix ou dinheiro na retirada.")
    assert nivel_de_risco(sinais) == "baixo"
