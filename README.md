# 💰 Dashboard de Finanças Pessoais

Projeto de análise de dados que pega um extrato bancário, **categoriza os
gastos automaticamente** com Python e gera um **dashboard interativo** —
um único arquivo HTML que abre no navegador, sem precisar de servidor nem
de ferramentas externas.

O fluxo completo é dividido em três passos simples (gerar → processar →
visualizar), pensados para serem fáceis de entender mesmo para quem está
começando em análise de dados.

## Objetivo

Responder, de forma visual, perguntas como:

- Para onde está indo o meu dinheiro?
- Quais categorias consomem mais do orçamento?
- Como os gastos variam ao longo dos meses?
- Quanto entra x quanto sai — sobra ou falta no fim do mês?
- Quais são os maiores gastos pontuais e os estabelecimentos recorrentes?
- Quanto do gasto é fixo (aluguel, assinaturas) e quanto é variável?

## Tecnologias

- **Python 3** — linguagem do projeto
- **pandas** — limpeza, categorização e agregação dos dados
- **Plotly** — gráficos interativos exportados para um HTML auto-contido

## Estrutura do projeto

```
Gastos pessoais/
├── Scripts/
│   ├── 1_gerar_dados.py     # gera um extrato fictício de ~1 ano
│   ├── 2_processar.py       # limpa e categoriza os dados
│   └── 3_dashboard.py       # monta o dashboard HTML
├── Dados/
│   ├── extrato_bruto.csv        # dados brutos (saída do passo 1)
│   └── gastos_processados.csv   # dados limpos (saída do passo 2)
└── dashboard.html           # dashboard final (saída do passo 3)
```

| Etapa | Script | Entrada | Saída |
|-------|--------|---------|-------|
| 1. Gerar  | `1_gerar_dados.py` | — | `extrato_bruto.csv` |
| 2. Processar | `2_processar.py` | `extrato_bruto.csv` | `gastos_processados.csv` |
| 3. Visualizar | `3_dashboard.py` | `gastos_processados.csv` | `dashboard.html` |

### Como cada passo funciona

- **1 — Gerar dados:** simula um extrato real, com gastos variáveis (iFood,
  Uber, mercado…), contas fixas mensais (aluguel, assinaturas, luz, água) e
  o salário como entrada. Usa uma semente fixa, então os dados são sempre os
  mesmos.
- **2 — Processar:** converte datas e valores, separa receitas de gastos e
  **categoriza automaticamente** cada transação (Alimentação, Transporte,
  Moradia, Saúde, Assinaturas, etc.) a partir de palavras na descrição.
- **3 — Dashboard:** calcula os indicadores e gera os gráficos.

## Como rodar

```bash
# 1. Instalar as dependências
pip install pandas plotly

# 2. Gerar os dados de exemplo  (cria Dados/extrato_bruto.csv)
python Scripts/1_gerar_dados.py

# 3. Processar e categorizar    (cria Dados/gastos_processados.csv)
python Scripts/2_processar.py

# 4. Gerar o dashboard          (cria dashboard.html e abre no navegador)
python Scripts/3_dashboard.py
```

> Já tem seus próprios dados? Pule o passo 2 e coloque seu CSV em
> `Dados/gastos_processados.csv` seguindo as mesmas colunas, ou ajuste as
> regras de categorização em `2_processar.py`.

## O que o dashboard mostra

**Indicadores (KPIs) no topo:** receitas totais, gastos totais, saldo do
período, taxa de poupança, ticket médio, maior gasto e maior categoria.

**Gráficos interativos**, cada um aplicando um fundamento de análise de dados:

| Análise | Visualização |
|---------|--------------|
| Temporal | Fluxo de caixa mensal (receitas × gastos × saldo) |
| Tendência | Saldo acumulado ao longo do tempo |
| Composição | Gastos por categoria + donut percentual |
| Evolução | Área empilhada das categorias mês a mês |
| Estrutura de custo | Gastos fixos × variáveis por mês |
| Concentração | Mapa de calor categoria × mês, maiores gastos, top estabelecimentos |
| Comportamento | Gasto por dia da semana |
| Distribuição | Histograma dos valores das transações |

Tema escuro, layout responsivo (2 colunas no desktop, 1 no celular) e
tooltips em todos os gráficos.

## Próximos passos

- [ ] Adicionar previsão de gastos para o próximo mês
- [ ] Criar alertas para categorias acima da média
- [ ] Filtros interativos por período/categoria (versão em Streamlit)
- [ ] Conectar diretamente a uma API bancária (Open Finance)

---
*Os dados utilizados são fictícios, gerados apenas para demonstração.*
