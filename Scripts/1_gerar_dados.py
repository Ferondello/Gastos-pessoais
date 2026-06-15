"""
PASSO 1 — Gerar dados ficticios de gastos pessoais
---------------------------------------------------
Este script cria um arquivo CSV simulando um extrato bancario de 1 ano.

Como rodar:  python 1_gerar_dados.py
Resultado:   extrato_bruto.csv
"""

import random
from datetime import datetime, timedelta
import csv

random.seed(42)  # garante que os dados gerados sao sempre os mesmos

# Estabelecimentos por tipo de gasto (como apareceriam num extrato real)
ESTABELECIMENTOS = {
    "iFood":            (20, 90),
    "Uber":             (8, 45),
    "99 App":           (7, 40),
    "Posto Shell":      (100, 300),
    "Supermercado Pao de Acucar": (50, 400),
    "Carrefour":        (40, 350),
    "Drogaria Sao Paulo": (15, 120),
    "Netflix":          (39.90, 39.90),
    "Spotify":          (21.90, 21.90),
    "Amazon Prime":     (14.90, 14.90),
    "Academia SmartFit": (109.90, 109.90),
    "Restaurante Outback": (80, 250),
    "Padaria do Bairro": (10, 50),
    "Magazine Luiza":   (50, 1500),
    "Amazon":           (30, 800),
    "Conta de Luz CPFL": (90, 250),
    "Conta de Agua Sabesp": (40, 120),
    "Internet Vivo":    (99.90, 99.90),
    "Aluguel":          (1500, 1500),
    "Farmacia Drogasil": (20, 200),
    "Cinema Cinemark":  (30, 80),
    "Posto Ipiranga":   (100, 280),
    "Uber Eats":        (25, 70),
}

# Quanto cada estabelecimento costuma aparecer (peso = frequencia)
PESOS = {
    "iFood": 8, "Uber": 6, "99 App": 4, "Posto Shell": 3,
    "Supermercado Pao de Acucar": 5, "Carrefour": 4, "Drogaria Sao Paulo": 3,
    "Netflix": 1, "Spotify": 1, "Amazon Prime": 1, "Academia SmartFit": 1,
    "Restaurante Outback": 2, "Padaria do Bairro": 6, "Magazine Luiza": 1,
    "Amazon": 3, "Conta de Luz CPFL": 1, "Conta de Agua Sabesp": 1,
    "Internet Vivo": 1, "Aluguel": 1, "Farmacia Drogasil": 3,
    "Cinema Cinemark": 2, "Posto Ipiranga": 2, "Uber Eats": 3,
}

def gerar_transacoes(qtd=800):
    estabs = list(ESTABELECIMENTOS.keys())
    pesos = [PESOS[e] for e in estabs]
    hoje = datetime.now()
    inicio = hoje - timedelta(days=365)
    linhas = []

    # Garante que contas fixas (aluguel, assinaturas) aparecem 1x por mes
    fixos = ["Aluguel", "Netflix", "Spotify", "Internet Vivo",
             "Academia SmartFit", "Conta de Luz CPFL", "Conta de Agua Sabesp"]
    for mes in range(12):
        data_base = inicio + timedelta(days=30 * mes)
        for nome in fixos:
            vmin, vmax = ESTABELECIMENTOS[nome]
            valor = round(random.uniform(vmin, vmax), 2)
            dia = data_base + timedelta(days=random.randint(0, 9))
            linhas.append([dia.strftime("%d/%m/%Y"), nome, f"-{valor:.2f}"])

    # Preenche o restante com gastos variaveis aleatorios
    restante = qtd - len(linhas)
    for _ in range(restante):
        nome = random.choices(estabs, weights=pesos, k=1)[0]
        vmin, vmax = ESTABELECIMENTOS[nome]
        valor = round(random.uniform(vmin, vmax), 2)
        dia = inicio + timedelta(days=random.randint(0, 364))
        linhas.append([dia.strftime("%d/%m/%Y"), nome, f"-{valor:.2f}"])

    # Adiciona alguns salarios (entradas positivas)
    for mes in range(12):
        data_base = inicio + timedelta(days=30 * mes + 5)
        linhas.append([data_base.strftime("%d/%m/%Y"), "Salario - Empresa XYZ", "4500.00"])

    random.shuffle(linhas)
    return linhas

def salvar_csv(linhas, arquivo="extrato_bruto.csv"):
    with open(arquivo, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["data", "descricao", "valor"])  # cabecalho
        writer.writerows(linhas)
    print(f"Arquivo '{arquivo}' criado com {len(linhas)} transacoes.")

if __name__ == "__main__":
    transacoes = gerar_transacoes(800)
    salvar_csv(transacoes)
