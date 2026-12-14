"""A Grande Aposta 2025 e 2026: todos os ativos e carteiras das apresentações, com preços diários.

Baixa de fonte pública e grava:
  dados/dados.json         catálogo, carteiras e séries diárias (dias úteis) que a página lê
  dados/ativos.csv         retorno de cada ativo no período padrão de cada edição
  dados/carteiras.csv      composição das carteiras, como no slide e como calculada
  dados/precos-diarios.csv preços diários (ajustados por proventos) de todos os ativos e índices

Fontes: Yahoo Finance (ações, ETFs, cripto e índices), Banco Central (CDI, série SGS 12, e dólar PTAX de venda),
FRED (teto da meta de juros do Fed), B3 COTAHIST (QLBR11 antes de 22/06/2026) e Stock Analysis (CWAN em 2025; a ação saiu da bolsa em 2026).

Uso: python3 scripts/gerar.py [--cache]   (--cache reaproveita bruto/)
"""
import csv
import datetime as dt
import json
import sys
import time
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parent.parent
BRUTO = RAIZ / "bruto"
DADOS = RAIZ / "dados"
CACHE = "--cache" in sys.argv
UA = {"User-Agent": "Mozilla/5.0"}

INICIO_SERIE = dt.date(2025, 1, 2)
HOJE = dt.date.today()

# --------------------------------------------------------------------------- catálogo
# id, nome, mercado, classe, tema, moeda, símbolo no Yahoo, como aparece no slide
A = []


def ativo(id_, nome, mercado, classe, tema, moeda, yahoo, slide=None, nota=None, saiu=False):
    A.append(dict(id=id_, nome=nome, mercado=mercado, classe=classe, tema=tema, moeda=moeda,
                  yahoo=yahoo, slide=slide or id_, nota=nota, saiu=saiu))


# Brasil, ações
ativo("WEGE3", "WEG", "Brasil", "Ações", "Bens de capital", "BRL", "WEGE3.SA")
ativo("EMBJ3", "Embraer", "Brasil", "Ações", "Aviação e defesa", "BRL", "EMBJ3.SA", "EMBR3 (2025) / EmbJ3 (2026)",
      "A Embraer trocou o código EMBR3 por EMBJ3 em 2025; a série é a mesma ação.")
ativo("BBAS3", "Banco do Brasil", "Brasil", "Ações", "Bancos", "BRL", "BBAS3.SA")
ativo("PETR4", "Petrobras", "Brasil", "Ações", "Petróleo", "BRL", "PETR4.SA")
ativo("BPAC11", "BTG Pactual", "Brasil", "Ações", "Bancos", "BRL", "BPAC11.SA", "Bpac11")
ativo("COCE5", "Coelce (Enel Ceará)", "Brasil", "Ações", "Energia elétrica", "BRL", "COCE5.SA", "Coce5")
ativo("OBTC3", "OranjeBTC", "Brasil", "Ações", "Tesouraria em bitcoin", "BRL", "OBTC3.SA", "Obtc3")
ativo("SBSP3", "Sabesp", "Brasil", "Ações", "Saneamento", "BRL", "SBSP3.SA", "Sbsp3")
ativo("TGMA3", "Tegma", "Brasil", "Ações", "Logística", "BRL", "TGMA3.SA", "Tgma3")
# Brasil, ETFs
ativo("DIVD11", "It Now IDIV (dividendos)", "Brasil", "ETF de ações", "Dividendos", "BRL", "DIVD11.SA", "Divd11")
ativo("SMAL11", "iShares Small Cap", "Brasil", "ETF de ações", "Small caps", "BRL", "SMAL11.SA", "Smal11")
ativo("BOVA11", "iShares Ibovespa", "Brasil", "ETF de ações", "Ibovespa", "BRL", "BOVA11.SA", "Bova11")
ativo("WRLD11", "Investo ações globais (FTSE Global)", "Brasil", "ETF de ações", "Ações globais", "BRL", "WRLD11.SA", "Wrdl11")
ativo("NUCL11", "Investo urânio e energia nuclear", "Brasil", "ETF de ações", "Nuclear e urânio", "BRL", "NUCL11.SA", "Nucl11")
ativo("QLBR11", "Rio Bravo Investo qualidade Brasil", "Brasil", "ETF de ações", "Qualidade", "BRL", "QLBR11.SA", "Qlbr11",
      "O Yahoo só tem o QLBR11 a partir de 22/06/2026; antes disso, fechamentos do arquivo COTAHIST da B3.")
ativo("SCVB11", "Investo small cap value", "Brasil", "ETF de ações", "Small caps", "BRL", "SCVB11.SA", "SCVB11")
ativo("GLDX11", "Investo ouro (Solactive Gold Spot)", "Brasil", "Ouro e commodities", "Ouro", "BRL", "GLDX11.SA", "GLDX11")
ativo("LFTB11", "Investo Tesouro Selic (LFT)", "Brasil", "Renda fixa", "Tesouro Selic", "BRL", "LFTB11.SA", "Lftb11")
ativo("NTNS11", "Investo Tesouro IPCA+ 0 a 4 anos", "Brasil", "Renda fixa", "Tesouro IPCA+", "BRL", "NTNS11.SA", "Ntns11")
ativo("HODL11", "Investo bitcoin", "Brasil", "Cripto via ETF", "Bitcoin", "BRL", "HODL11.SA", "Hodl11 / Hold11")
# EUA, ações
ativo("MRX", "Marex", "EUA", "Ações", "Finanças", "USD", "MRX", "MRX – Marex")
ativo("ENVA", "Enova International", "EUA", "Ações", "Finanças", "USD", "ENVA")
ativo("HMY", "Harmony Gold", "EUA", "Ações", "Mineração", "USD", "HMY")
ativo("CRS", "Carpenter Technology", "EUA", "Ações", "Mineração", "USD", "CRS", None,
      "Está em Mineração como no slide; a Carpenter faz ligas metálicas especiais.")
ativo("HL", "Hecla Mining", "EUA", "Ações", "Mineração", "USD", "HL")
ativo("CWAN", "Clearwater Analytics", "EUA", "Ações", "Softwares", "USD", "CWAN", None,
      "Fechou o capital em junho de 2026 (US$ 24,55 por ação). Preços de 2025 da Stock Analysis; sem preços aqui depois de 2025.",
      saiu=True)
ativo("FTNT", "Fortinet", "EUA", "Ações", "Softwares", "USD", "FTNT")
ativo("GDDY", "GoDaddy", "EUA", "Ações", "Softwares", "USD", "GDDY")
ativo("PLTR", "Palantir", "EUA", "Ações", "Softwares", "USD", "PLTR")
ativo("ANET", "Arista Networks", "EUA", "Ações", "Softwares", "USD", "ANET")
ativo("MU", "Micron", "EUA", "Ações", "Softwares", "USD", "MU")
ativo("APH", "Amphenol", "EUA", "Ações", "Softwares", "USD", "APH")
ativo("VIST", "Vista Energy", "EUA", "Ações", "Energia", "USD", "VIST", "Vist (eletricidade, Argentina)",
      "O slide põe em eletricidade; a Vista Energy é de petróleo e gás (Vaca Muerta, Argentina).")
ativo("PSIX", "Power Solutions International", "EUA", "Ações", "Energia", "USD", "PSIX")
ativo("GEV", "GE Vernova", "EUA", "Ações", "Energia", "USD", "GEV")
ativo("ENLT", "Enlight Renewable Energy", "EUA", "Ações", "Energia", "USD", "ENLT")
ativo("OKLO", "Oklo", "EUA", "Ações", "Energia", "USD", "OKLO")
ativo("ELMD", "Electromed", "EUA", "Ações", "Medicina e farmacêutica", "USD", "ELMD")
ativo("PRCT", "PROCEPT BioRobotics", "EUA", "Ações", "Medicina e farmacêutica", "USD", "PRCT")
ativo("ARQT", "Arcutis Biotherapeutics", "EUA", "Ações", "Medicina e farmacêutica", "USD", "ARQT")
ativo("ZYME", "Zymeworks", "EUA", "Ações", "Medicina e farmacêutica", "USD", "ZYME")
ativo("CAT", "Caterpillar", "EUA", "Ações", "Construção", "USD", "CAT")
ativo("GVA", "Granite Construction", "EUA", "Ações", "Construção", "USD", "GVA")
ativo("FIX", "Comfort Systems USA", "EUA", "Ações", "Construção", "USD", "FIX")
ativo("VCEL", "Vericel", "EUA", "Ações", "Biotecnologia", "USD", "VCEL")
ativo("ADMA", "ADMA Biologics", "EUA", "Ações", "Biotecnologia", "USD", "ADMA")
ativo("HWM", "Howmet Aerospace", "EUA", "Ações", "Defesa aeroespacial", "USD", "HWM")
# EUA, ETFs
ativo("AIQ", "Global X IA e tecnologia", "EUA", "ETF de ações", "Inteligência artificial", "USD", "AIQ")
ativo("QTUM", "Defiance computação quântica", "EUA", "ETF de ações", "Computação quântica", "USD", "QTUM", "Qtum")
ativo("SMH", "VanEck semicondutores", "EUA", "ETF de ações", "Semicondutores", "USD", "SMH")
ativo("VYM", "Vanguard High Dividend Yield", "EUA", "ETF de ações", "Dividendos", "USD", "VYM")
ativo("URA", "Global X urânio", "EUA", "ETF de ações", "Nuclear e urânio", "USD", "URA")
ativo("NLR", "VanEck urânio e nuclear", "EUA", "ETF de ações", "Nuclear e urânio", "USD", "NLR")
ativo("VTI", "Vanguard mercado total americano", "EUA", "ETF de ações", "Mercado amplo", "USD", "VTI")
ativo("QQQM", "Invesco Nasdaq 100", "EUA", "ETF de ações", "Nasdaq", "USD", "QQQM")
ativo("VIG", "Vanguard Dividend Appreciation", "EUA", "ETF de ações", "Dividendos", "USD", "VIG")
ativo("VXUS", "Vanguard ações internacionais", "EUA", "ETF de ações", "Ações globais", "USD", "VXUS")
ativo("SCHD", "Schwab dividendos", "EUA", "ETF de ações", "Dividendos", "USD", "SCHD")
ativo("VYMI", "Vanguard dividendos internacionais", "EUA", "ETF de ações", "Dividendos", "USD", "VYMI")
ativo("VNQ", "Vanguard imobiliário (REITs)", "EUA", "ETF de ações", "Imobiliário", "USD", "VNQ")
ativo("GLD", "SPDR ouro", "EUA", "Ouro e commodities", "Ouro", "USD", "GLD")
ativo("BOXX", "Alpha Architect T-bills 1 a 3 meses", "EUA", "Renda fixa", "Treasuries curtos", "USD", "BOXX", "Boxx")
ativo("BND", "Vanguard títulos totais", "EUA", "Renda fixa", "Títulos", "USD", "BND")
ativo("VTIP", "Vanguard TIPS curtos", "EUA", "Renda fixa", "Títulos com inflação", "USD", "VTIP")
ativo("BITO", "ProShares futuros de bitcoin", "EUA", "Cripto via ETF", "Bitcoin", "USD", "BITO", "Bito")
# Cripto
ativo("BTC", "Bitcoin", "Cripto", "Cripto", "Bitcoin", "USD", "BTC-USD", "Btc")
ativo("SOL", "Solana", "Cripto", "Cripto", "Camada 1", "USD", "SOL-USD", "Solana")
ativo("INJ", "Injective", "Cripto", "Cripto", "DeFi", "USD", "INJ-USD", "Injective")
ativo("PENDLE", "Pendle", "Cripto", "Cripto", "DeFi", "USD", "PENDLE-USD", "Pendle")
ativo("FET", "Fetch.ai (ASI)", "Cripto", "Cripto", "Inteligência artificial", "USD", "FET-USD", "Fet")
ativo("NEAR", "Near", "Cripto", "Cripto", "Camada 1", "USD", "NEAR-USD", "Near")
ativo("XRP", "XRP", "Cripto", "Cripto", "Pagamentos", "USD", "XRP-USD", "XRP", "Escolhida como \"apenas UMA cripto\" nas duas edições.")

INDICES = [
    dict(id="CDI", nome="CDI", moeda="BRL"),
    dict(id="IBOV", nome="Ibovespa", moeda="BRL", yahoo="^BVSP"),
    dict(id="SPX", nome="S&P 500", moeda="USD", yahoo="^GSPC", yahoo_tr="^SP500TR"),
    dict(id="NDX", nome="Nasdaq 100", moeda="USD", yahoo="^NDX", fator_div="QQQ"),
    dict(id="USDBRL", nome="Dólar (R$ por US$, PTAX)", moeda="BRL"),
]


def setor(peso, *ids):
    return [(i, peso / len(ids), f"{peso:g}% do setor, dividido igualmente") for i in ids]


def carteira(id_, edicao, nome, slide, pagina, moeda, itens, nota=None, grupos=None):
    return dict(id=id_, edicao=edicao, nome=nome, slide=slide, pagina=pagina, moeda=moeda, nota=nota,
                itens=[dict(ativo=a, peso=round(p, 6), origem=o) for a, p, o in itens], grupos=grupos)


def simples(lista):
    return [(a, p, f"{p:g}%") for a, p in lista]


CARTEIRAS = [
    carteira("25-eua", 2025, "Ações EUA", "EUA: as principais empresas que irei observar", 15, "USD",
             setor(10, "MRX", "ENVA") + setor(10, "HMY", "CRS") + setor(30, "CWAN", "FTNT", "GDDY", "PLTR", "ANET")
             + setor(10, "VIST", "PSIX", "GEV") + setor(10, "ELMD", "PRCT") + setor(20, "CAT", "GVA")
             + setor(10, "VCEL", "ADMA"),
             "Pesos por setor, como no slide; dentro de cada setor, peso igual entre as empresas.",
             [["Finanças", 10], ["Mineração", 10], ["Softwares", 30], ["Energia", 10], ["Medicina e farmacêutica", 10],
              ["Construção", 20], ["Biotecnologia", 10]]),
    carteira("25-br", 2025, "Ações Brasil", "No caso do Brasil formar um fundo: Carteira", 18, "BRL",
             simples([("WEGE3", 40), ("EMBJ3", 20), ("BBAS3", 10), ("PETR4", 10)]),
             "Os pesos do slide somam 80%. A conta redistribui na proporção (WEGE3 50%, EMBJ3 25%, BBAS3 12,5%, PETR4 12,5%); dá para trocar e deixar os 20% no CDI."),
    carteira("25-br-etf", 2025, "ETFs Brasil", "No caso do Brasil formar um fundo: mais objetivo talvez ETFs", 18, "BRL",
             simples([("DIVD11", 50), ("SMAL11", 30), ("BOVA11", 20)])),
    carteira("25-etf-eua", 2025, "ETFs EUA", "ETFs", 21, "USD",
             simples([("AIQ", 30), ("QTUM", 5), ("GLD", 10), ("SMH", 10), ("VYM", 20), ("BITO", 20), ("URA", 5)])),
    carteira("25-cripto", 2025, "Cripto", "A carteira (criptos)", 20, "USD",
             simples([("BTC", 10), ("SOL", 10), ("INJ", 10), ("PENDLE", 20), ("FET", 20), ("NEAR", 10), ("XRP", 20)]),
             "Se fosse obrigado a escolher apenas UMA cripto: XRP."),
    carteira("26-eua", 2026, "Ações EUA", "EUA: as principais empresas que irei observar", 20, "USD",
             setor(10, "ENVA") + setor(10, "HL", "HMY") + setor(30, "MU", "PLTR", "APH")
             + setor(10, "ENLT", "OKLO", "PSIX", "GEV") + setor(10, "ARQT", "ZYME") + setor(20, "GVA", "FIX")
             + setor(10, "HWM"),
             "O slide não dá peso a Mineração (HL, HMY) e Defesa aeroespacial (HWM); os setores com peso somam 80%, e a conta dá 10% a cada um para fechar 100%. O slide pede cautela no início do ano e entradas no fim de abril: mude a data de início para testar.",
             [["Finanças", 10], ["Mineração", None], ["Softwares", 30], ["Energia", 10], ["Medicina e farmacêutica", 10],
              ["Construção", 20], ["Defesa aeroespacial", None]]),
    carteira("26-etf-menos", 2026, "ETFs EUA: menos emoções", "ETFs: Menos emoções", 21, "USD",
             simples([("VTI", 30), ("QQQM", 10), ("VIG", 10), ("VXUS", 10), ("BOXX", 10), ("AIQ", 10), ("NLR", 10)]),
             "Os pesos do slide somam 90%; a conta redistribui na proporção."),
    carteira("26-etf-div", 2026, "ETFs EUA: dividendos", "ETFs: Carteira de dividendos", 22, "USD",
             simples([("SCHD", 20), ("VNQ", 20), ("BND", 20), ("VTIP", 20), ("VTI", 10), ("VYMI", 10)]),
             "Dividend yield citado no slide: SCHD 4,5%, VNQ 4%, BND 3,5%, VTIP 4%, VYMI 3,72% ao ano."),
    carteira("26-br", 2026, "Ações Brasil", "No caso do Brasil seguir a tendência de alta: Carteira", 25, "BRL",
             [("WEGE3", 20, "WEGE3 e EmbJ3: 40% juntos"), ("EMBJ3", 20, "WEGE3 e EmbJ3: 40% juntos")]
             + simples([("BPAC11", 10), ("COCE5", 10), ("OBTC3", 10), ("SBSP3", 10), ("TGMA3", 20)]),
             "WEGE3 e EMBJ3 dividem 40% (20% cada), para \"dolarizar parte da carteira\"."),
    carteira("26-br-agressiva", 2026, "ETFs Brasil: agressiva", "ETFs: Carteira agressiva", 27, "BRL",
             simples([("WRLD11", 10), ("NUCL11", 10), ("QLBR11", 10), ("SCVB11", 10), ("DIVD11", 10), ("GLDX11", 5),
                      ("LFTB11", 10), ("NTNS11", 20), ("HODL11", 15)])),
    carteira("26-br-conservadora", 2026, "ETFs Brasil: conservadora", "ETFs: Carteira conservadora", 28, "BRL",
             simples([("WRLD11", 10), ("QLBR11", 10), ("GLDX11", 20), ("LFTB11", 25), ("NTNS11", 25), ("HODL11", 10)])),
    carteira("26-cripto", 2026, "Cripto", "A carteira (criptos)", 29, "USD",
             simples([("BTC", 10), ("SOL", 10), ("INJ", 10), ("PENDLE", 20), ("FET", 20), ("NEAR", 10), ("XRP", 20)]),
             "A mesma carteira de 2025. Se fosse obrigado a escolher apenas UMA cripto: XRP."),
]

EDICOES = [
    dict(ano=2025, inicio="2025-01-20", fim="2025-12-31", rotulo="20/01/2025 a 31/12/2025"),
    dict(ano=2026, inicio="2026-01-20", fim=None, rotulo=None),
]

# Datas e níveis citados nos slides (para marcar nos gráficos)
CALLS = [
    dict(edicao=2025, indice="SPX", pagina=13, tipo="data", de="2025-04-07", ate="2025-04-07",
         texto="07/04: possível inversão forte de movimento prévio; topo ou fundo próximos desse período (ciclo de 64 dias)."),
    dict(edicao=2025, indice="SPX", pagina=13, tipo="faixa", de="2025-06-01", ate="2025-06-30",
         texto="Junho de 2025: mês potencialmente forte. A partir de 01/06, atento a compras."),
    dict(edicao=2025, indice="SPX", pagina=13, tipo="data", de="2025-06-24", ate="2025-06-24", texto="24/06: data importante."),
    dict(edicao=2025, indice="SPX", pagina=13, tipo="data", de="2025-07-04", ate="2025-07-04", texto="04/07: data importante."),
    dict(edicao=2025, indice="SPX", pagina=13, tipo="faixa", de="2025-08-01", ate="2025-08-31",
         texto="Agosto: cautela. Historicamente é um mês negativo na bolsa americana."),
    dict(edicao=2025, indice="SPX", pagina=13, tipo="data", de="2025-09-05", ate="2025-09-05",
         texto="05/09: outro ponto de inflexão no tempo para o mercado americano."),
    dict(edicao=2025, indice="SPX", pagina=14, tipo="faixa", de="2025-01-02", ate="2025-04-15",
         texto="Correções e volatilidade esperadas nos primeiros 3 meses, até meados de abril."),
    dict(edicao=2025, indice="SPX", pagina=10, tipo="faixa", de="2025-01-02", ate="2025-02-28",
         texto="Realização de lucros projetada para janeiro e fevereiro de 2025."),
    dict(edicao=2026, indice="SPX", pagina=12, tipo="faixa", de="2026-01-02", ate="2026-03-31",
         texto="Realização de lucros no primeiro trimestre de 2026 seria o esperado."),
    dict(edicao=2026, indice="SPX", pagina=18, tipo="faixa", de="2026-04-13", ate="2026-04-19",
         texto="13/04 a 19/04: importante semana de reversão."),
    dict(edicao=2026, indice="SPX", pagina=13, tipo="faixa", de="2026-05-01", ate="2026-06-30",
         texto="Midterms: cautela nos meses de maio e junho."),
    dict(edicao=2026, indice="SPX", pagina=18, tipo="faixa", de="2026-05-26", ate="2026-05-28",
         texto="26/05 a 28/05: o ciclo indica um possível topo."),
    dict(edicao=2026, indice="SPX", pagina=18, tipo="data", de="2026-07-10", ate="2026-07-10",
         texto="10/07: ciclo indicaria fundo e aceleração."),
    dict(edicao=2026, indice="SPX", pagina=18, tipo="data", de="2026-12-02", ate="2026-12-02",
         texto="02/12: fundo e aceleração."),
    dict(edicao=2026, indice="IBOV", pagina=26, tipo="data", de="2026-02-19", ate="2026-02-19",
         texto="19/02/2026: possível ponto de inversão forte de mercado pelos ciclos."),
    dict(edicao=2026, indice="IBOV", pagina=26, tipo="data", de="2026-06-25", ate="2026-06-25",
         texto="25/06/2026: inversão do movimento prévio. Grande chance de reversão."),
    dict(edicao=2026, indice="IBOV", pagina=26, tipo="nivel", nivel=146075, nivel_de=146050, nivel_ate=146100,
         texto="Se o primeiro movimento do ano for de queda, fundo do ano entre 146.050 e 146.100 pontos."),
    dict(edicao=2026, indice="IBOV", pagina=26, tipo="nivel", nivel=168900, texto="Topo projetado em 168.900 pontos."),
]

TESES = [
    dict(edicao=2025, pagina=4, texto="Historicamente, anos que terminam em 5 são anos de consistente e forte alta na renda variável americana.", medida="SPX"),
    dict(edicao=2025, pagina=10, texto="Com os indicadores de fundamentos tão altos (P/L de 38, quase 50% acima da média), esperamos um retorno no mercado americano fraco para o ano de 2025.", medida="SPX"),
    dict(edicao=2025, pagina=12, texto="Estamos mais próximos do final de uma festa no mercado americano do que do início dela. Ao meu ver, não será em 2025 esse topo ou o início do bear market principal americano.", medida="SPX"),
    dict(edicao=2025, pagina=14, texto="O ciclo para os EUA é de alta em 2025, especialmente acelerando a partir de junho. Correções e volatilidade nos primeiros 3 meses, até meados de abril.", medida="SPX"),
    dict(edicao=2025, pagina=17, texto="Com o nível da bolsa tão baixo e o dólar tão alto, nossa bolsa, em dólares, está ficando atraente: oportunidade de comprar boas empresas depreciadas.", medida="IBOV", moeda="USD"),
    dict(edicao=2025, pagina=19, texto="Criptos: não há sinais de topo maior em BTC. A partir de junho, aumento do M2 global para o universo cripto atingir um market cap em torno de US$ 9 trilhões.", medida="BTC"),
    dict(edicao=2026, pagina=4, texto="Historicamente, anos que terminam em 6 são anos de alta moderada, com retorno positivo na maioria dos anos.", medida="SPX"),
    dict(edicao=2026, pagina=10, texto="As taxas de juros mais provavelmente permanecerão nos níveis atuais até abril ou maio. Isso retém um pouco a possível alta da bolsa.", medida="SPX", juros=True),
    dict(edicao=2026, pagina=17, texto="Sigo comprador em tecnologia, healthcare, consumo discricionário e energia. A eleição de midterm deve trazer volatilidade maior ao mercado.", medida="SPX"),
    dict(edicao=2026, pagina=19, texto="Ciclo de alta volatilidade, mercado lateral, com correções intensas e recuperações rápidas; recuperação e aceleração a partir de dezembro de 2026.", medida="SPX"),
    dict(edicao=2026, pagina=23, texto="Em um ano eleitoral, temos uma bolsa que costuma operar em alta, pelos fortes incentivos do governo para economia e empregos.", medida="IBOV"),
]


# --------------------------------------------------------------------------- download
def baixar(nome, url):
    destino = BRUTO / nome
    if CACHE and destino.exists():
        return destino.read_bytes()
    for tentativa in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                corpo = r.read()
            destino.write_bytes(corpo)
            return corpo
        except Exception as e:  # noqa: BLE001
            print(f"  {nome}: {e}; nova tentativa", file=sys.stderr)
            time.sleep(2 * (tentativa + 1))
    raise SystemExit(f"falhou: {url}")


def yahoo(simbolo):
    """{data: (fechamento, fechamento ajustado)} no fuso da bolsa."""
    p1 = int(dt.datetime(2024, 12, 15).timestamp())
    p2 = int((dt.datetime.now() + dt.timedelta(days=2)).timestamp())
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(simbolo)}"
           f"?period1={p1}&period2={p2}&interval=1d&events=div,splits")
    r = json.loads(baixar(f"yahoo_{simbolo.replace('^', '_').replace('=', '_')}.json", url))["chart"]["result"][0]
    fuso = ZoneInfo(r["meta"].get("exchangeTimezoneName") or "UTC")  # fuso de cada data (horário de verão incluído)
    q = r["indicators"]["quote"][0]["close"]
    adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose") or q
    out = {}
    for t, c, a in zip(r["timestamp"], q, adj):
        if c is None:
            continue
        d = dt.datetime.fromtimestamp(t, fuso).date()
        out[d] = (c, a if a is not None else c)
    return out


def cdi():
    url = ("https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados?formato=json"
           f"&dataInicial=01/12/2024&dataFinal={HOJE.strftime('%d/%m/%Y')}")
    return {dt.datetime.strptime(x["data"], "%d/%m/%Y").date(): float(x["valor"]) for x in json.loads(baixar("cdi.json", url))}


def ptax():
    """Dólar PTAX de venda (Banco Central, API Olinda): {data: cotação}."""
    url = ("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarPeriodo("
           "dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)?@dataInicial='12-01-2024'"
           f"&@dataFinalCotacao='{HOJE.strftime('%m-%d-%Y')}'&$format=json&$select=cotacaoVenda,dataHoraCotacao")
    v = json.loads(baixar("ptax.json", url))["value"]
    return {dt.date.fromisoformat(x["dataHoraCotacao"][:10]): float(x["cotacaoVenda"]) for x in v}


def juros_fed():
    """Teto da meta de juros do Fed (FRED DFEDTARU): lista de (data, taxa) quando muda."""
    try:
        txt = baixar("fed.csv", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFEDTARU&cosd=2024-12-01").decode()
    except SystemExit:  # o FRED recusa alguns clientes; usa a cópia guardada em bruto/
        print("  fed.csv: usando a cópia em bruto/", file=sys.stderr)
        txt = (BRUTO / "fed.csv").read_text()
    out, ult = [], None
    for linha in txt.strip().splitlines()[1:]:
        d, v = linha.split(",")
        if v in ("", "."):
            continue
        if float(v) != ult:
            out.append((d, float(v)))
            ult = float(v)
    return out


def csv_local(nome, filtro=None):
    out = {}
    with open(BRUTO / nome) as f:
        for row in csv.DictReader(f):
            if filtro and row.get("ticker") != filtro:
                continue
            out[dt.date.fromisoformat(row["data"])] = float(row["fechamento"])
    return out


# --------------------------------------------------------------------------- séries
def dias_uteis(a, b):
    d = a
    while d <= b:
        if d.weekday() < 5:
            yield d
        d += dt.timedelta(days=1)


def alinhar(serie, datas):
    """Último valor conhecido em cada data (None antes do primeiro)."""
    chaves = sorted(serie)
    out, i, ult = [], 0, None
    for d in datas:
        while i < len(chaves) and chaves[i] <= d:
            ult = serie[chaves[i]]
            i += 1
        out.append(ult)
    return out


def r5(x):
    return None if x is None else float(f"{x:.6g}")


def main():
    BRUTO.mkdir(exist_ok=True)
    DADOS.mkdir(exist_ok=True)
    precos, ultimo = {}, {}
    for a in A:
        print("  ", a["id"], file=sys.stderr)
        if a["id"] == "CWAN":
            s = {d: (c, c) for d, c in csv_local("cwan_2025.csv").items()}
        else:
            s = yahoo(a["yahoo"])
        if a["id"] == "QLBR11":
            b3 = csv_local("cotahist_2026_sel.csv", "QLBR11")
            primeiro_yahoo = min(s)
            for d, c in b3.items():
                if d < primeiro_yahoo:
                    s[d] = (c, c)
            # conferência na emenda
            comum = [d for d in b3 if d >= primeiro_yahoo][:3]
            print("    QLBR11 B3 x Yahoo:", [(str(d), b3[d], round(s[d][0], 2)) for d in comum], file=sys.stderr)
        precos[a["id"]] = s
        ultimo[a["id"]] = max(s)
    for ind in INDICES:
        if ind["id"] == "CDI":
            continue
        if ind["id"] == "USDBRL":
            precos["USDBRL"] = {d: (c, c) for d, c in ptax().items()}
            continue
        precos[ind["id"]] = yahoo(ind["yahoo"])
        if ind.get("yahoo_tr"):
            tr = yahoo(ind["yahoo_tr"])
            precos[ind["id"]] = {d: (c, tr.get(d, (None, None))[0]) for d, (c, _) in precos[ind["id"]].items()}
        if ind.get("fator_div"):  # com proventos: preço do índice × fator de dividendos do ETF que o replica
            etf = yahoo(ind["fator_div"])
            precos[ind["id"]] = {d: (c, c * etf[d][1] / etf[d][0] if d in etf else None) for d, (c, _) in precos[ind["id"]].items()}
    taxas = cdi()

    # Última data: o último pregão da B3 e de Nova York que já tenha fechado nos dois mercados
    fim_b3 = max(precos["IBOV"])
    fim_ny = max(precos["SPX"])
    fim = min(fim_b3, fim_ny)  # o CDI do dia d usa as taxas até d-1
    datas = list(dias_uteis(INICIO_SERIE, fim))

    # CDI acumulado: a taxa do dia d rende de d até o próximo dia útil com taxa
    cdi_idx, v = [], 1.0
    dias_cdi = sorted(taxas)
    j = 0
    for d in datas:
        while j < len(dias_cdi) and dias_cdi[j] < d:
            v *= 1 + taxas[dias_cdi[j]] / 100
            j += 1
        cdi_idx.append(v)

    series = {}
    for k, s in precos.items():
        p = alinhar({d: x[0] for d, x in s.items()}, datas)
        t = alinhar({d: x[1] for d, x in s.items() if x[1] is not None}, datas)
        series[k] = dict(p=[r5(x) for x in p], t=[r5(x) for x in t])
    series["CDI"] = dict(p=[r5(x) for x in cdi_idx], t=[r5(x) for x in cdi_idx])
    # Ativo que saiu da bolsa (CWAN): sem preço depois do último pregão, em vez de repetir o último
    for a in A:
        if a.get("saiu"):
            for m in ("p", "t"):
                series[a["id"]][m] = [None if d > ultimo[a["id"]] else v for d, v in zip(datas, series[a["id"]][m])]

    edicoes = []
    for e in EDICOES:
        e = dict(e)
        e["fim"] = e["fim"] or fim.isoformat()
        e["rotulo"] = e["rotulo"] or f"{dt.date.fromisoformat(e['inicio']):%d/%m/%Y} a {fim:%d/%m/%Y} (último pregão disponível)"
        edicoes.append(e)
        e["ativos"] = sorted({i["ativo"] for c in CARTEIRAS if c["edicao"] == e["ano"] for i in c["itens"]})

    for a in A:
        a["ultimo_preco"] = ultimo[a["id"]].isoformat()

    saida = dict(
        gerado=dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        fim=fim.isoformat(),
        datas=[d.isoformat() for d in datas],
        ativos=A, indices=INDICES, carteiras=CARTEIRAS, edicoes=edicoes, calls=CALLS, teses=TESES, fed=juros_fed(),
        series=series,
    )
    (DADOS / "dados.json").write_text(json.dumps(saida, ensure_ascii=False, separators=(",", ":")))

    # CSVs
    idx = {d: i for i, d in enumerate(saida["datas"])}

    def valor_em(k, d, modo="t"):
        i = max(j for j, x in enumerate(saida["datas"]) if x <= d)
        return series[k][modo][i]

    with open(DADOS / "ativos.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["edicao", "ativo", "nome", "mercado", "classe", "tema", "moeda", "como no slide", "inicio", "fim",
                    "preco inicio", "preco fim", "retorno so preco %", "retorno com proventos %", "carteiras"])
        for e in edicoes:
            for aid in e["ativos"]:
                a = next(x for x in A if x["id"] == aid)
                p0, p1 = valor_em(aid, e["inicio"], "p"), valor_em(aid, e["fim"], "p")
                t0, t1 = valor_em(aid, e["inicio"]), valor_em(aid, e["fim"])
                carts = "; ".join(c["nome"] for c in CARTEIRAS if c["edicao"] == e["ano"] and any(i["ativo"] == aid for i in c["itens"]))
                w.writerow([e["ano"], aid, a["nome"], a["mercado"], a["classe"], a["tema"], a["moeda"], a["slide"],
                            e["inicio"], e["fim"], p0, p1,
                            round((p1 / p0 - 1) * 100, 2) if p0 and p1 else "",
                            round((t1 / t0 - 1) * 100, 2) if t0 and t1 else "", carts])
    with open(DADOS / "carteiras.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["edicao", "carteira", "titulo do slide", "pagina do pdf", "ativo", "peso usado %", "como no slide"])
        for c in CARTEIRAS:
            for i in c["itens"]:
                w.writerow([c["edicao"], c["nome"], c["slide"], c["pagina"], i["ativo"], round(i["peso"], 4), i["origem"]])
    with open(DADOS / "precos-diarios.csv", "w", newline="") as f:
        w = csv.writer(f)
        chaves = list(series)
        w.writerow(["data"] + chaves)
        for i, d in enumerate(saida["datas"]):
            w.writerow([d] + [series[k]["t"][i] for k in chaves])
    print("fim:", fim, "datas:", len(datas), "tamanho:", (DADOS / "dados.json").stat().st_size, file=sys.stderr)


if __name__ == "__main__":
    main()
