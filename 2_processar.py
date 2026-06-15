"""
PASSO 2 — Limpar e categorizar os gastos
------------------------------------------
1. Ler o CSV bruto
2. Limpar os dados (datas, valores)
3. Categorizar cada gasto automaticamente (Alimentacao, Transporte, etc.)
4. Salvar um CSV limpo, pronto para o Power BI

Como rodar:  python 2_processar.py
Resultado:   gastos_processados.csv
"""

import pandas as pd

# -------------------------------------------------------------------
# REGRAS DE CATEGORIZACAO
# A chave e uma palavra que aparece na descricao; o valor e a categoria.
# Quando a descricao contem a palavra, o gasto recebe aquela categoria.
# -------------------------------------------------------------------
REGRAS = {
    "ifood": "Alimentacao",
    "uber eats": "Alimentacao",
    "restaurante": "Alimentacao",
    "padaria": "Alimentacao",
    "outback": "Alimentacao",
    "supermercado": "Mercado",
    "carrefour": "Mercado",
    "pao de acucar": "Mercado",
    "uber": "Transporte",
    "99 app": "Transporte",
    "posto": "Transporte",
    "ipiranga": "Transporte",
    "shell": "Transporte",
    "netflix": "Assinaturas",
    "spotify": "Assinaturas",
    "amazon prime": "Assinaturas",
    "internet": "Assinaturas",
    "drogaria": "Saude",
    "farmacia": "Saude",
    "drogasil": "Saude",
    "academia": "Saude",
    "smartfit": "Saude",
    "magazine": "Compras",
    "amazon": "Compras",
    "cinema": "Lazer",
    "cinemark": "Lazer",
    "aluguel": "Moradia",
    "conta de luz": "Moradia",
    "cpfl": "Moradia",
    "conta de agua": "Moradia",
    "sabesp": "Moradia",
    "salario": "Receita",
}

def categorizar(descricao: str) -> str:
    """Recebe a descricao e devolve a categoria correspondente."""
    desc = descricao.lower()
    for palavra, categoria in REGRAS.items():
        if palavra in desc:
            return categoria
    return "Outros"  # se nao encaixar em nenhuma regra

def processar(entrada="extrato_bruto.csv", saida="gastos_processados.csv"):
    # 1. Ler o arquivo
    df = pd.read_csv(entrada)
    print(f"Lidas {len(df)} linhas do arquivo bruto.")

    # 2. Limpar: converter a coluna data (texto -> data de verdade)
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")

    # 3. Converter valor para numero
    df["valor"] = df["valor"].astype(float)

    # 4. Criar a coluna de categoria aplicando nossa funcao
    df["categoria"] = df["descricao"].apply(categorizar)

    # 5. Separar gastos (negativos) de receitas (positivos)
    df["tipo"] = df["valor"].apply(lambda v: "Receita" if v > 0 else "Gasto")
    # valor_abs facilita somar gastos sem o sinal negativo
    df["valor_abs"] = df["valor"].abs()

    # 6. Criar colunas de ano e mes para facilitar a analise temporal
    df["ano_mes"] = df["data"].dt.to_period("M").astype(str)
    df["mes_nome"] = df["data"].dt.strftime("%Y-%m")

    # 7. Ordenar por data
    df = df.sort_values("data").reset_index(drop=True)

    # 8. Salvar o resultado
    df.to_csv(saida, index=False, encoding="utf-8")
    print(f"Arquivo '{saida}' criado com sucesso.")

    return df

def resumo(df):
    """Mostra um resumo rapido no terminal para conferir os dados."""
    gastos = df[df["tipo"] == "Gasto"]
    print("\n--- RESUMO ---")
    print(f"Total gasto no periodo: R$ {gastos['valor_abs'].sum():,.2f}")
    print(f"Total de receitas:      R$ {df[df['tipo']=='Receita']['valor_abs'].sum():,.2f}")
    print("\nGasto por categoria:")
    por_cat = gastos.groupby("categoria")["valor_abs"].sum().sort_values(ascending=False)
    for cat, total in por_cat.items():
        print(f"  {cat:<15} R$ {total:>10,.2f}")
    print(f"\nMedia de gasto por mes: R$ {gastos.groupby('ano_mes')['valor_abs'].sum().mean():,.2f}")

if __name__ == "__main__":
    df = processar()
    resumo(df)
