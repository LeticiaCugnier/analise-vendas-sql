# Análise de Vendas — SQL

Projeto de portfólio da **Letícia Cúgnier**: responder perguntas de negócio com SQL avançado sobre uma base de vendas de 12 meses — CTEs, window functions, agregação condicional e subconsultas, cada consulta comentada com a pergunta que ela responde.

> Todos os dados são fictícios, gerados por script com semente fixa: 180 clientes, 24 produtos em 4 categorias e 730 vendas em 2025.

## Perguntas respondidas

| # | Pergunta | Técnica |
|---|---|---|
| 1 | Quanto faturamos por mês e quanto crescemos vs. o mês anterior? | CTE + `LAG` |
| 2 | Qual o acumulado do ano, mês a mês? | `SUM OVER` (running total) |
| 3 | Quem são os 10 clientes que mais compram? | `RANK` |
| 4 | Qual o produto campeão de cada categoria? | `DENSE_RANK` com `PARTITION BY` |
| 5 | Como o ticket médio evolui no ano? | agregação por mês |
| 6 | Cliente de uma compra só vs. recorrente: quantos e quanto da receita? | agregação condicional (`CASE` no `SUM`) |
| 7 | Qual foi o melhor mês de cada categoria? | CTE + `RANK` particionado |
| 8 | Quanto cada categoria representa do total? | `SUM OVER ()` |
| 9 | Quantos clientes cadastrados nunca compraram? | subconsulta `NOT EXISTS` |

## Principais achados (base fictícia)

- **Faturamento de 2025: R$ 49.723,10** em 730 vendas, ticket médio de R$ 68,12.
- **Fim de ano forte:** novembro cresceu **+42,3%** sobre outubro e dezembro fechou como o melhor mês, com **R$ 8.011,50** — 3,4× o faturamento de janeiro (R$ 2.345,50).
- **Recorrência manda na receita:** 92 clientes recorrentes respondem por **92,0%** do faturamento; 57 compraram uma única vez e 31 cadastrados nunca compraram — a oportunidade está em converter esses dois grupos.
- **Top cliente:** Rafael Mendes, R$ 2.972,60 em 35 compras.
- **Categorias:** Vestuário lidera com R$ 14.653,30 (29,5%), seguida de Decoração (R$ 14.070,10), Presentes (R$ 12.443,60) e Papelaria (R$ 8.556,10).
- **Campeões por categoria:** Jaqueta jeans (Vestuário), Luminária de mesa (Decoração), Garrafa térmica 500ml (Presentes) e Caneta gel kit 6 cores (Papelaria).
- **Melhor mês por categoria:** dezembro para Vestuário, Decoração e Presentes; Papelaria foge da regra e pica em março.

## Estrutura

```
sql/
  01_tabelas.sql    clientes, produtos, vendas + índices
  02_carga.sql      os dados fictícios (180 + 24 + 730 registros)
  03_analises.sql   as 9 consultas, comentadas por pergunta
dados/
  clientes.csv / produtos.csv / vendas.csv
gerar_dados.py      gera a base (semente 42) e confere os números do README
```

## Como rodar

Em qualquer Oracle (Oracle APEX, Live SQL ou XE local), na ordem: `01`, `02` e depois `03`. As consultas usam SQL padrão de janela, então adaptam fácil para outros bancos.

Sem Oracle, rode `python3 gerar_dados.py` — ele regenera os dados e imprime os mesmos números citados aqui.

## Tecnologias

Oracle Database · SQL analítico (CTEs, `LAG`, `RANK`, `DENSE_RANK`, `SUM OVER`, agregação condicional, `NOT EXISTS`)
