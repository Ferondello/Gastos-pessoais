# Análise de Gastos Pessoais

Projeto de análise de dados que processa um extrato bancário, categoriza
os gastos automaticamente com Python e apresenta os resultados em um
dashboard interativo no Power BI.

## Objetivo

Responder perguntas como:
- Para onde está indo o meu dinheiro?
- Quais categorias consomem mais do orçamento?
- Como os gastos variam ao longo dos meses?
- Sobra ou falta dinheiro no fim do mês?

## Tecnologias

- **Python** (pandas) — limpeza e categorização dos dados
- **Power BI** — visualização e dashboard

## Estrutura do projeto

| Arquivo | O que faz |
|---------|-----------|
| `1_gerar_dados.py` | Gera um extrato fictício de 1 ano (dados de exemplo) |
| `2_processar.py` | Limpa, categoriza e prepara os dados |
| `extrato_bruto.csv` | Dados brutos gerados |
| `gastos_processados.csv` | Dados limpos, prontos para o Power BI |

## Como rodar

```bash
# 1. Instalar a dependência
pip install pandas

# 2. Gerar os dados de exemplo
python 1_gerar_dados.py

# 3. Processar e categorizar
python 2_processar.py
```

## Principais descobertas (dados de exemplo)

- Moradia e Mercado representam a maior fatia dos gastos
- Gasto médio mensal de aproximadamente R$ 9.200
- As assinaturas, apesar de individualmente pequenas, somam um valor relevante no ano

## Próximos passos

- [ ] Adicionar previsão de gastos para o próximo mês
- [ ] Criar alertas para categorias acima da média
- [ ] Conectar diretamente a uma API bancária (Open Finance)

---
*Os dados utilizados são fictícios, gerados para fins de demonstração.*
