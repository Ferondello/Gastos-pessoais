"""
PASSO 3 — Dashboard de Financas Pessoais
-----------------------------------------
Le o CSV ja processado (gastos_processados.csv) e gera um dashboard
HTML interativo e auto-contido (um unico arquivo que abre no navegador,
sem precisar de servidor).

O dashboard usa fundamentos de analise de dados:
  - KPIs (indicadores-chave): receitas, gastos, saldo, taxa de poupanca
  - Analise temporal:  fluxo de caixa mensal e saldo acumulado
  - Analise de composicao: gastos por categoria (parte do todo)
  - Analise de evolucao: como cada categoria muda mes a mes
  - Analise de concentracao: top transacoes e estabelecimentos
  - Analise de distribuicao: histograma e padrao por dia da semana
  - Analise de recorrencia: gastos fixos x variaveis / assinaturas
  - Mapa de calor categoria x mes

Como rodar:  python 3_dashboard.py
Resultado:   dashboard.html  (abre automaticamente no navegador)
"""

import os
import webbrowser

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.io import to_html

# -------------------------------------------------------------------
# CONFIGURACAO VISUAL
# -------------------------------------------------------------------
COR_RECEITA = "#00c896"   # verde
COR_GASTO = "#ff5c64"     # vermelho
COR_SALDO = "#4d96ff"     # azul
COR_FUNDO = "rgba(0,0,0,0)"  # transparente (herda o fundo do card)
COR_TEXTO = "#c9d1d9"

# Paleta para categorias (qualitativa, alto contraste)
PALETA = [
    "#4d96ff", "#00c896", "#ffd166", "#ff9f40", "#ff5c64",
    "#9b6bff", "#16c7d6", "#f061a8", "#a3e635", "#fbbf24",
]

# Layout padrao aplicado a todos os graficos (tema escuro, transparente)
LAYOUT_BASE = dict(
    template="plotly_dark",
    paper_bgcolor=COR_FUNDO,
    plot_bgcolor=COR_FUNDO,
    font=dict(family="Segoe UI, Arial, sans-serif", color=COR_TEXTO, size=13),
    margin=dict(l=40, r=20, t=50, b=40),
    hoverlabel=dict(font_size=13),
)

CONFIG_PLOTLY = {"displayModeBar": False, "responsive": True}


def brl(valor: float) -> str:
    """Formata um numero como moeda brasileira: 1234.5 -> 'R$ 1.234,50'."""
    s = f"{valor:,.2f}"                      # 1,234.50  (padrao US)
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")  # -> 1.234,50
    return f"R$ {s}"


# ===================================================================
# 1. CARREGAR E PREPARAR OS DADOS
# ===================================================================
def carregar(caminho: str) -> pd.DataFrame:
    df = pd.read_csv(caminho)
    df["data"] = pd.to_datetime(df["data"])
    df["dia_semana"] = df["data"].dt.day_name()
    df["dia"] = df["data"].dt.day
    return df.sort_values("data").reset_index(drop=True)


# ===================================================================
# 2. CALCULAR OS INDICADORES (KPIs)
# ===================================================================
def calcular_kpis(df: pd.DataFrame) -> dict:
    gastos = df[df["tipo"] == "Gasto"]
    receitas = df[df["tipo"] == "Receita"]

    total_gastos = gastos["valor_abs"].sum()
    total_receitas = receitas["valor_abs"].sum()
    saldo = total_receitas - total_gastos
    taxa_poupanca = (saldo / total_receitas * 100) if total_receitas else 0

    n_meses = df["ano_mes"].nunique()
    gasto_medio_mes = total_gastos / n_meses if n_meses else 0
    receita_media_mes = total_receitas / n_meses if n_meses else 0

    # Categoria onde mais se gasta
    por_cat = gastos.groupby("categoria")["valor_abs"].sum()
    maior_cat = por_cat.idxmax()
    maior_cat_valor = por_cat.max()

    return {
        "total_receitas": total_receitas,
        "total_gastos": total_gastos,
        "saldo": saldo,
        "taxa_poupanca": taxa_poupanca,
        "gasto_medio_mes": gasto_medio_mes,
        "receita_media_mes": receita_media_mes,
        "ticket_medio": gastos["valor_abs"].mean(),
        "n_transacoes": len(gastos),
        "maior_gasto": gastos["valor_abs"].max(),
        "n_meses": n_meses,
        "periodo": f"{df['data'].min():%d/%m/%Y} a {df['data'].max():%d/%m/%Y}",
        "maior_cat": maior_cat,
        "maior_cat_valor": maior_cat_valor,
    }


# ===================================================================
# 3. GRAFICOS
# ===================================================================
def g_fluxo_mensal(df: pd.DataFrame) -> go.Figure:
    """Receitas x Gastos por mes (barras) + Saldo (linha). Analise temporal."""
    g = df[df["tipo"] == "Gasto"].groupby("ano_mes")["valor_abs"].sum()
    r = df[df["tipo"] == "Receita"].groupby("ano_mes")["valor_abs"].sum()
    meses = sorted(df["ano_mes"].unique())
    g = g.reindex(meses, fill_value=0)
    r = r.reindex(meses, fill_value=0)
    saldo = r - g

    fig = go.Figure()
    fig.add_bar(x=meses, y=r, name="Receitas", marker_color=COR_RECEITA)
    fig.add_bar(x=meses, y=g, name="Gastos", marker_color=COR_GASTO)
    fig.add_scatter(x=meses, y=saldo, name="Saldo", mode="lines+markers",
                    line=dict(color=COR_SALDO, width=3), marker=dict(size=7))
    fig.update_layout(**LAYOUT_BASE, barmode="group",
                      title="Fluxo de Caixa Mensal",
                      legend=dict(orientation="h", y=-0.18, x=0))
    fig.update_layout(margin=dict(l=40, r=20, t=50, b=70))
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)", tickprefix="R$ ")
    return fig


def g_saldo_acumulado(df: pd.DataFrame) -> go.Figure:
    """Saldo acumulado (patrimonio) ao longo do tempo. Analise de tendencia."""
    diario = df.groupby("data")["valor"].sum().sort_index()
    acumulado = diario.cumsum()
    fig = go.Figure()
    fig.add_scatter(x=acumulado.index, y=acumulado.values, mode="lines",
                    line=dict(color=COR_SALDO, width=2.5),
                    fill="tozeroy", fillcolor="rgba(77,150,255,0.15)",
                    name="Saldo acumulado")
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.3)")
    fig.update_layout(**LAYOUT_BASE, title="Saldo Acumulado no Periodo")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)", tickprefix="R$ ")
    return fig


def g_categorias(df: pd.DataFrame) -> go.Figure:
    """Gastos por categoria (barras horizontais ordenadas). Analise de Pareto."""
    g = (df[df["tipo"] == "Gasto"].groupby("categoria")["valor_abs"].sum()
         .sort_values())
    total = g.sum()
    textos = [f"{brl(v)} ({v/total*100:.0f}%)" for v in g.values]
    fig = go.Figure(go.Bar(
        x=g.values, y=g.index, orientation="h",
        marker_color=COR_SALDO, text=textos, textposition="auto"))
    fig.update_layout(**LAYOUT_BASE, title="Gastos por Categoria")
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.08)", tickprefix="R$ ")
    return fig


def g_donut(df: pd.DataFrame) -> go.Figure:
    """Composicao percentual dos gastos (parte do todo)."""
    g = df[df["tipo"] == "Gasto"].groupby("categoria")["valor_abs"].sum()
    fig = go.Figure(go.Pie(
        labels=g.index, values=g.values, hole=0.55,
        marker=dict(colors=PALETA), textinfo="percent",
        hovertemplate="%{label}<br>%{value:,.2f}<br>%{percent}<extra></extra>"))
    fig.update_layout(**LAYOUT_BASE, title="Composicao dos Gastos",
                      legend=dict(orientation="v", y=0.5))
    return fig


def g_evolucao_categorias(df: pd.DataFrame) -> go.Figure:
    """Evolucao dos gastos por categoria mes a mes (area empilhada)."""
    g = df[df["tipo"] == "Gasto"]
    pivot = g.pivot_table(index="ano_mes", columns="categoria",
                          values="valor_abs", aggfunc="sum", fill_value=0)
    pivot = pivot.reindex(sorted(pivot.index))
    # ordena categorias pelo total (maior embaixo)
    ordem = pivot.sum().sort_values(ascending=False).index
    fig = go.Figure()
    for i, cat in enumerate(ordem):
        fig.add_scatter(x=pivot.index, y=pivot[cat], name=cat,
                        mode="lines", stackgroup="um",
                        line=dict(width=0.5, color=PALETA[i % len(PALETA)]))
    fig.update_layout(**LAYOUT_BASE, title="Evolucao dos Gastos por Categoria",
                      legend=dict(orientation="h", y=-0.2))
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)", tickprefix="R$ ")
    return fig


def g_heatmap(df: pd.DataFrame) -> go.Figure:
    """Mapa de calor categoria x mes. Mostra onde/quando se concentra o gasto."""
    g = df[df["tipo"] == "Gasto"]
    pivot = g.pivot_table(index="categoria", columns="ano_mes",
                          values="valor_abs", aggfunc="sum", fill_value=0)
    pivot = pivot.reindex(sorted(pivot.columns), axis=1)
    pivot = pivot.loc[pivot.sum(axis=1).sort_values().index]
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=pivot.columns, y=pivot.index,
        colorscale="Tealrose", colorbar=dict(title="R$"),
        hovertemplate="%{y} | %{x}<br>R$ %{z:,.2f}<extra></extra>"))
    fig.update_layout(**LAYOUT_BASE, title="Mapa de Calor: Categoria x Mes")
    return fig


def g_top_transacoes(df: pd.DataFrame) -> go.Figure:
    """As 12 maiores transacoes individuais. Analise de concentracao.

    Ignora o aluguel: por ser um gasto fixo e recorrente, ele dominaria o
    ranking e esconderia os gastos pontuais que realmente valem analisar.
    """
    gastos = df[df["tipo"] == "Gasto"]
    gastos = gastos[~gastos["descricao"].str.contains("aluguel", case=False, na=False)]
    top = gastos.nlargest(12, "valor_abs").iloc[::-1]
    rotulos = top["data"].dt.strftime("%d/%m") + " · " + top["descricao"]
    fig = go.Figure(go.Bar(
        x=top["valor_abs"], y=rotulos, orientation="h",
        marker_color=COR_GASTO,
        text=[brl(v) for v in top["valor_abs"]], textposition="auto"))
    fig.update_layout(**LAYOUT_BASE, title="Maiores Gastos Individuais (exceto aluguel)")
    fig.update_layout(margin=dict(l=220, r=20, t=50, b=40))
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.08)", tickprefix="R$ ")
    return fig


def g_estabelecimentos(df: pd.DataFrame) -> go.Figure:
    """Onde o dinheiro vai: top estabelecimentos por gasto total."""
    g = (df[df["tipo"] == "Gasto"].groupby("descricao")["valor_abs"]
         .sum().sort_values().tail(12))
    fig = go.Figure(go.Bar(
        x=g.values, y=g.index, orientation="h",
        marker_color="#9b6bff",
        text=[brl(v) for v in g.values], textposition="auto"))
    fig.update_layout(**LAYOUT_BASE, title="Top Estabelecimentos (gasto total)")
    fig.update_layout(margin=dict(l=180, r=20, t=50, b=40))
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.08)", tickprefix="R$ ")
    return fig


def g_dia_semana(df: pd.DataFrame) -> go.Figure:
    """Padrao de gasto por dia da semana. Analise comportamental."""
    ordem = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]
    nomes = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sab", "Dom"]
    g = (df[df["tipo"] == "Gasto"].groupby("dia_semana")["valor_abs"]
         .sum().reindex(ordem, fill_value=0))
    fig = go.Figure(go.Bar(x=nomes, y=g.values, marker_color="#16c7d6",
                           text=[brl(v) for v in g.values], textposition="outside"))
    fig.update_layout(**LAYOUT_BASE, title="Gasto por Dia da Semana")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)", tickprefix="R$ ")
    return fig


def g_distribuicao(df: pd.DataFrame) -> go.Figure:
    """Distribuicao do valor das transacoes (histograma). Analise estatistica."""
    g = df[df["tipo"] == "Gasto"]["valor_abs"]
    fig = go.Figure(go.Histogram(x=g, nbinsx=40, marker_color=COR_SALDO))
    media = g.mean()
    fig.add_vline(x=media, line_dash="dash", line_color=COR_GASTO,
                  annotation_text=f"Media {brl(media)}", annotation_position="top")
    fig.update_layout(**LAYOUT_BASE, title="Distribuicao do Valor das Transacoes",
                      bargap=0.05)
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.08)", tickprefix="R$ ")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)", title="Nº de transacoes")
    return fig


def g_fixo_variavel(df: pd.DataFrame) -> go.Figure:
    """Gastos fixos x variaveis por mes. Ajuda a entender o que da pra cortar."""
    FIXOS = {"Moradia", "Assinaturas"}
    g = df[df["tipo"] == "Gasto"].copy()
    g["grupo"] = g["categoria"].apply(lambda c: "Fixo" if c in FIXOS else "Variavel")
    pivot = g.pivot_table(index="ano_mes", columns="grupo",
                          values="valor_abs", aggfunc="sum", fill_value=0)
    pivot = pivot.reindex(sorted(pivot.index))
    fig = go.Figure()
    if "Fixo" in pivot:
        fig.add_bar(x=pivot.index, y=pivot["Fixo"], name="Fixo",
                    marker_color="#ff9f40")
    if "Variavel" in pivot:
        fig.add_bar(x=pivot.index, y=pivot["Variavel"], name="Variavel",
                    marker_color="#4d96ff")
    fig.update_layout(**LAYOUT_BASE, barmode="stack",
                      title="Gastos Fixos x Variaveis por Mes",
                      legend=dict(orientation="h", y=-0.18))
    fig.update_layout(margin=dict(l=40, r=20, t=50, b=70))
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)", tickprefix="R$ ")
    return fig


# ===================================================================
# 4. MONTAR O HTML
# ===================================================================
def card_kpi(titulo: str, valor: str, cor: str = COR_TEXTO, sub: str = "") -> str:
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    return f"""
    <div class="kpi">
        <div class="kpi-titulo">{titulo}</div>
        <div class="kpi-valor" style="color:{cor}">{valor}</div>
        {sub_html}
    </div>"""


def div_grafico(fig: go.Figure, primeiro: bool = False) -> str:
    """Converte uma figura em <div>. So o primeiro embute a plotly.js."""
    return to_html(fig, include_plotlyjs=("cdn" if primeiro else False),
                   full_html=False, config=CONFIG_PLOTLY)


def gerar_dashboard(df: pd.DataFrame, kpis: dict, saida: str):
    cor_saldo = COR_RECEITA if kpis["saldo"] >= 0 else COR_GASTO

    cards = "".join([
        card_kpi("Receitas Totais", brl(kpis["total_receitas"]), COR_RECEITA,
                 f"{brl(kpis['receita_media_mes'])}/mes"),
        card_kpi("Gastos Totais", brl(kpis["total_gastos"]), COR_GASTO,
                 f"{brl(kpis['gasto_medio_mes'])}/mes"),
        card_kpi("Saldo do Periodo", brl(kpis["saldo"]), cor_saldo,
                 f"em {kpis['n_meses']} meses"),
        card_kpi("Taxa de Poupanca", f"{kpis['taxa_poupanca']:.1f}%", cor_saldo,
                 "do que entrou, sobrou"),
        card_kpi("Ticket Medio", brl(kpis["ticket_medio"]), COR_SALDO,
                 f"{kpis['n_transacoes']} transacoes"),
        card_kpi("Maior Gasto", brl(kpis["maior_gasto"]), COR_GASTO,
                 "transacao unica"),
        card_kpi("Maior Categoria", kpis["maior_cat"], "#ff9f40",
                 brl(kpis["maior_cat_valor"])),
    ])

    # Ordem dos graficos no grid
    figs = [
        (g_fluxo_mensal(df), "full"),
        (g_saldo_acumulado(df), "full"),
        (g_categorias(df), "half"),
        (g_donut(df), "half"),
        (g_evolucao_categorias(df), "full"),
        (g_fixo_variavel(df), "half"),
        (g_heatmap(df), "half"),
        (g_top_transacoes(df), "half"),
        (g_estabelecimentos(df), "half"),
        (g_dia_semana(df), "half"),
        (g_distribuicao(df), "half"),
    ]

    blocos = []
    for i, (fig, tamanho) in enumerate(figs):
        html = div_grafico(fig, primeiro=(i == 0))
        blocos.append(f'<div class="painel {tamanho}">{html}</div>')
    graficos_html = "\n".join(blocos)

    pagina = f"""<!DOCTYPE html>
<html lang="pt-br">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dashboard de Financas Pessoais</title>
<style>
    * {{ box-sizing: border-box; }}
    body {{
        margin: 0; padding: 24px;
        background: #0d1017;
        color: {COR_TEXTO};
        font-family: 'Segoe UI', Arial, sans-serif;
    }}
    header {{ margin-bottom: 20px; }}
    header h1 {{ margin: 0; font-size: 26px; color: #fff; }}
    header p {{ margin: 4px 0 0; color: #8b949e; font-size: 14px; }}
    .kpis {{
        display: grid; gap: 14px; margin-bottom: 22px;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    }}
    .kpi {{
        background: linear-gradient(160deg, #1a1f2b, #161a22);
        border: 1px solid #232a36; border-radius: 14px; padding: 16px 18px;
    }}
    .kpi-titulo {{ font-size: 12px; text-transform: uppercase;
        letter-spacing: .5px; color: #8b949e; }}
    .kpi-valor {{ font-size: 24px; font-weight: 700; margin-top: 6px; }}
    .kpi-sub {{ font-size: 12px; color: #6e7681; margin-top: 4px; }}
    .grid {{
        display: grid; gap: 16px;
        grid-template-columns: repeat(2, 1fr);
    }}
    .painel {{
        background: linear-gradient(160deg, #161a22, #12151c);
        border: 1px solid #232a36; border-radius: 14px; padding: 8px;
    }}
    .painel.full {{ grid-column: span 2; }}
    @media (max-width: 900px) {{
        .grid {{ grid-template-columns: 1fr; }}
        .painel.full, .painel.half {{ grid-column: span 1; }}
    }}
    footer {{ margin-top: 22px; text-align: center; color: #4b515c;
        font-size: 12px; }}
</style>
</head>
<body>
    <header>
        <h1>💰 Dashboard de Financas Pessoais</h1>
        <p>Periodo: {kpis['periodo']} &nbsp;·&nbsp; {kpis['n_meses']} meses &nbsp;·&nbsp; {kpis['n_transacoes']} transacoes de gasto</p>
    </header>

    <section class="kpis">{cards}</section>

    <section class="grid">
        {graficos_html}
    </section>

    <footer>Gerado automaticamente a partir de gastos_processados.csv</footer>
</body>
</html>"""

    with open(saida, "w", encoding="utf-8") as f:
        f.write(pagina)


# ===================================================================
# PRINCIPAL
# ===================================================================
def main():
    aqui = os.path.dirname(os.path.abspath(__file__))
    raiz = os.path.dirname(aqui)
    entrada = os.path.join(raiz, "Dados", "gastos_processados.csv")
    saida = os.path.join(raiz, "dashboard.html")

    print(f"Lendo {entrada} ...")
    df = carregar(entrada)
    print(f"  {len(df)} transacoes carregadas.")

    kpis = calcular_kpis(df)
    print("Calculando indicadores e montando graficos ...")
    gerar_dashboard(df, kpis, saida)

    print(f"\nDashboard criado: {saida}")
    print(f"  Receitas: {brl(kpis['total_receitas'])}")
    print(f"  Gastos:   {brl(kpis['total_gastos'])}")
    print(f"  Saldo:    {brl(kpis['saldo'])}  (poupanca {kpis['taxa_poupanca']:.1f}%)")

    try:
        webbrowser.open("file://" + saida.replace("\\", "/"))
    except Exception:
        pass


if __name__ == "__main__":
    main()
