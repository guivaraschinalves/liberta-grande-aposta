# liberta-grande-aposta

Central de consulta das apresentações A Grande Aposta 2025 e 2026: todos os ativos citados, as 12 carteiras sugeridas e as datas e níveis projetados, com o desempenho real de cada um contra CDI, Ibovespa e S&P 500.

- Página: https://guivaraschinalves.github.io/liberta-grande-aposta/
- Períodos padrão: edição 2025 de 20/01/2025 a 31/12/2025; edição 2026 de 20/01/2026 até o último pregão disponível (dá para mudar as datas na página)
- Na página: placar da edição, comparador (carteiras, ativos e índices das duas edições num gráfico só, em %, base 100 ou R$ 1.000, com imagem PNG pronta para card e CSV), carteiras com composição e contribuição de cada ativo, tabela de todos os ativos por mercado e classe, datas e níveis marcados sobre o S&P 500 e o Ibovespa, teses ao lado do número de mercado e "Monte a sua" (carteira própria, salva no navegador)
- Moeda: original (Brasil em R$, EUA e cripto em US$), tudo em R$ ou tudo em US$; retorno com proventos ou só preço
- Dados: [`dados/ativos.csv`](dados/ativos.csv), [`dados/carteiras.csv`](dados/carteiras.csv), [`dados/precos-diarios.csv`](dados/precos-diarios.csv) e [`dados/dados.json`](dados/dados.json)

`python3 scripts/gerar.py` baixa tudo de fonte pública (Yahoo Finance; Banco Central: SGS 12 para o CDI e PTAX de venda para o dólar; FRED para os juros do Fed) e refaz `dados/`. Três exceções ficam em `bruto/`: CWAN em 2025 (Stock Analysis; a ação saiu da bolsa), QLBR11 antes de 22/06/2026 (COTAHIST da B3) e uma cópia dos juros do Fed (`fed.csv`, usada quando o FRED recusa o download). As regras de cálculo (compra e segura, sem rebalancear; pesos que não somam 100% são redistribuídos, com opção de deixar a sobra no CDI ou no BOXX) estão em "Notas e fontes", no fim da página.
