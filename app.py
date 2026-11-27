"""Tela do Anúncio Certo (Streamlit).

Rodar localmente:  streamlit run app.py
"""

import json
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from anuncio_certo.golpes import detectar_sinais, nivel_de_risco, preco_suspeito
from anuncio_certo.ia import analisar_com_ia
from anuncio_certo.qualidade import avaliar

PASTA = Path(__file__).parent

# Localmente a chave vem do arquivo .env; no Streamlit Cloud, dos "Secrets".
load_dotenv(PASTA / ".env")
for nome in ("GEMINI_API_KEY", "GEMINI_MODEL"):
    try:
        os.environ.setdefault(nome, st.secrets[nome])
    except Exception:
        pass  # esse segredo não foi configurado

st.set_page_config(page_title="Anúncio Certo", page_icon="🏷️", layout="centered")
st.title("🏷️ Anúncio Certo")
st.caption(
    "Cole um anúncio de classificados. O app dá uma nota de qualidade, "
    "aponta sinais de golpe e sugere uma versão melhor com IA."
)

exemplos = json.loads((PASTA / "exemplos" / "anuncios.json").read_text(encoding="utf-8"))
nomes = ["(escrever o meu)"] + [e["nome"] for e in exemplos]
escolhido = st.selectbox("Comece por um exemplo ou escreva o seu", nomes)
exemplo = next((e for e in exemplos if e["nome"] == escolhido), {})

titulo = st.text_input("Título", value=exemplo.get("titulo", ""))
descricao = st.text_area("Descrição", value=exemplo.get("descricao", ""), height=180)
col1, col2 = st.columns(2)
preco = col1.number_input("Preço (R$)", min_value=0.0, value=float(exemplo.get("preco", 0)), step=50.0)
referencia = col2.number_input(
    "Preço de referência (opcional)",
    min_value=0.0,
    value=float(exemplo.get("referencia", 0)),
    step=50.0,
    help="Quanto costuma custar um item parecido. Serve para detectar preço bom demais.",
)

if st.button("Analisar anúncio", type="primary", disabled=not (titulo.strip() and descricao.strip())):
    # 1) Regras: rápidas, grátis e sempre dão o mesmo resultado
    avaliacao = avaliar(titulo, descricao, preco)
    sinais = detectar_sinais(f"{titulo}\n{descricao}")
    sinal_preco = preco_suspeito(preco, referencia)
    if sinal_preco:
        sinais.append(sinal_preco)
    risco = nivel_de_risco(sinais)

    c1, c2 = st.columns(2)
    c1.metric("Qualidade do anúncio", f"{avaliacao.nota}/100")
    c2.metric("Risco de golpe", risco.upper())

    if sinais:
        st.subheader("⚠️ Sinais de golpe")
        for sinal in sinais:
            st.write(f"- {sinal.descricao}")

    if avaliacao.dicas:
        st.subheader("💡 Como melhorar")
        for dica in avaliacao.dicas:
            st.write(f"- {dica}")

    # 2) IA: entende o texto e reescreve o anúncio
    st.divider()
    st.subheader("🤖 Análise com IA")
    try:
        with st.spinner("Analisando com o Gemini..."):
            analise = analisar_com_ia(titulo, descricao, preco)
    except Exception as erro:  # sem IA, a análise por regras acima continua valendo
        st.error(f"Não foi possível usar a IA agora: {erro}\n\nA análise por regras acima continua válida.")
    else:
        st.write(f"**Categoria:** {analise.categoria}")
        if analise.marca_modelo:
            st.write(f"**Marca/modelo:** {analise.marca_modelo}")
        if analise.estado:
            st.write(f"**Estado:** {analise.estado}")
        if analise.caracteristicas:
            st.write("**Características encontradas:** " + ", ".join(analise.caracteristicas))
        if analise.informacoes_faltando:
            st.write("**O comprador vai perguntar:** " + ", ".join(analise.informacoes_faltando))
        if analise.alerta_golpe:
            st.warning(f"IA: {analise.alerta_golpe}")
        st.markdown("**Título sugerido**")
        st.code(analise.titulo_sugerido, language=None, wrap_lines=True)
        st.markdown("**Descrição sugerida**")
        st.code(analise.descricao_sugerida, language=None, wrap_lines=True)

st.divider()
st.caption("Feito por [Leonardo Olivieri Szervinski](https://leonardosz.com) · código no [GitHub](https://github.com/LeonardoSzervinski/anuncio-certo)")
