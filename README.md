# 🏷️ Anúncio Certo

Ferramenta que analisa anúncios de classificados (no estilo OLX, Zap e VivaReal) e ajuda o vendedor a anunciar melhor e o comprador a evitar golpes.

**[▶ Testar online](https://anuncio-certo-4lanq6abjhrvwjpmqkh4nn.streamlit.app)**

[![testes](https://github.com/LeonardoSzervinski/anuncio-certo/actions/workflows/testes.yml/badge.svg)](https://github.com/LeonardoSzervinski/anuncio-certo/actions/workflows/testes.yml)

## O problema

Anúncios incompletos recebem menos contatos, e anúncios falsos geram prejuízo e desconfiança na plataforma. Quem vende muitas vezes não sabe o que escrever; quem compra nem sempre percebe os sinais de golpe.

## O que o app faz

1. **Nota de qualidade (0 a 100)** com dicas práticas: título, detalhes, preço, estado de conservação.
2. **Risco de golpe (baixo, médio, alto)**: pagamento antecipado, contato fora da plataforma, urgência, links externos, preço muito abaixo da referência.
3. **Análise com IA (Google Gemini)**: identifica categoria, marca/modelo e características, lista o que falta e reescreve título e descrição **sem inventar informações**.

## Decisões técnicas

- **Regras + IA, não só IA.** As regras de qualidade e de golpe são determinísticas: rápidas, grátis, testáveis e sempre dão o mesmo resultado. A IA entra onde regra não resolve: entender texto livre e reescrever.
- **Se a IA falhar, o app continua útil.** A análise por regras aparece mesmo sem resposta da API.
- **Resposta estruturada.** O Gemini devolve JSON validado por um modelo Pydantic (`AnaliseIA`), em vez de texto solto. Isso evita ter que "adivinhar" a resposta e facilita usar os dados em outros sistemas.
- **Prompt com limites.** O prompt proíbe inventar características (um risco comum de modelos de linguagem) e não deixa a sugestão incluir telefone, links ou pagamento antecipado.
- **Modelo com alternativa.** Se um modelo do Gemini não estiver disponível, o app tenta o próximo da lista automaticamente.
- **Testes sem gastar API.** A parte de IA é testada com um cliente falso, então os testes rodam no GitHub Actions a cada push.

## Tecnologias

Python 3.12 · Streamlit · Google Gemini API (`google-genai`) · Pydantic · pytest · GitHub Actions

## Como rodar

```bash
git clone https://github.com/LeonardoSzervinski/anuncio-certo.git
cd anuncio-certo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # coloque sua chave grátis do Google AI Studio (aistudio.google.com/apikey)
streamlit run app.py
```

Testes:

```bash
pytest -q
```

## Estrutura

```
anuncio_certo/
  golpes.py      # regras de sinais de golpe e nível de risco
  qualidade.py   # nota de qualidade e dicas
  ia.py          # chamada ao Gemini com resposta em JSON
app.py           # interface web
exemplos/        # anúncios de exemplo
tests/           # testes automatizados
```

## Próximos passos

- Analisar também as **fotos** do anúncio (o Gemini aceita imagens).
- Buscar o preço de referência automaticamente, a partir de anúncios parecidos.
- Medir se as sugestões aumentam contatos (teste A/B).

---

Feito por [Leonardo Olivieri Szervinski](https://leonardosz.com) · [LinkedIn](https://linkedin.com/in/leonardo-szervinski-84a760243)
