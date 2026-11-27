from anuncio_certo.qualidade import avaliar


def test_anuncio_completo_tem_nota_alta():
    descricao = (
        "Bicicleta Caloi aro 29, quadro M, comprada em 2023, seminova, com pequenas "
        "marcas de uso. Câmbio de 12 velocidades, freio a disco hidráulico, revisada "
        "em outubro. Acompanha nota fiscal. Vendo porque mudei de cidade. Entrega em "
        "mãos em local público e você pode testar antes de fechar negócio comigo."
    )
    resultado = avaliar("Bicicleta Caloi Elite aro 29 tamanho M", descricao, 7200)
    assert resultado.nota == 100
    assert resultado.dicas == []


def test_anuncio_ruim_tem_nota_baixa_e_dicas():
    resultado = avaliar("APTO", "Apartamento bom, perto de tudo.", None)
    assert resultado.nota < 40
    assert any("preço" in d for d in resultado.dicas)
    assert any("maiúsculas" in d for d in resultado.dicas)
