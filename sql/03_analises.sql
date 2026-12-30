-- 03_analises.sql — perguntas de negócio respondidas com SQL avançado
-- Técnicas: CTEs, window functions (LAG, RANK, DENSE_RANK, SUM OVER),
-- agregação condicional e subconsultas.

-- ============================================================
-- 1) Quanto faturamos por mês e quanto crescemos vs. o mês anterior?
--    (CTE mensal + LAG para comparar com o mês passado)
-- ============================================================
WITH mensal AS (
    SELECT TRUNC(data_venda, 'MM') AS mes,
           COUNT(*) AS vendas,
           SUM(quantidade * valor_unit) AS faturamento
      FROM vendas
     GROUP BY TRUNC(data_venda, 'MM')
)
SELECT TO_CHAR(mes, 'YYYY-MM') AS mes,
       vendas,
       faturamento,
       LAG(faturamento) OVER (ORDER BY mes) AS mes_anterior,
       ROUND((faturamento / LAG(faturamento) OVER (ORDER BY mes) - 1) * 100, 1)
           AS crescimento_pct
  FROM mensal
 ORDER BY mes;

-- ============================================================
-- 2) Qual é o acumulado do ano, mês a mês? (running total)
--    (SUM OVER com janela acumulada)
-- ============================================================
WITH mensal AS (
    SELECT TRUNC(data_venda, 'MM') AS mes,
           SUM(quantidade * valor_unit) AS faturamento
      FROM vendas
     GROUP BY TRUNC(data_venda, 'MM')
)
SELECT TO_CHAR(mes, 'YYYY-MM') AS mes,
       faturamento,
       SUM(faturamento) OVER (ORDER BY mes
                              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
           AS acumulado_ano
  FROM mensal
 ORDER BY mes;

-- ============================================================
-- 3) Quem são os 10 clientes que mais compram?
--    (RANK sobre o total por cliente)
-- ============================================================
WITH por_cliente AS (
    SELECT c.id, c.nome, c.cidade,
           COUNT(*) AS compras,
           SUM(v.quantidade * v.valor_unit) AS total
      FROM vendas v
      JOIN clientes c ON c.id = v.cliente_id
     GROUP BY c.id, c.nome, c.cidade
)
SELECT RANK() OVER (ORDER BY total DESC) AS posicao,
       nome, cidade, compras, total
  FROM por_cliente
 ORDER BY total DESC
 FETCH FIRST 10 ROWS ONLY;

-- ============================================================
-- 4) Qual o produto campeão de cada categoria?
--    (DENSE_RANK com PARTITION BY categoria)
-- ============================================================
WITH por_produto AS (
    SELECT p.categoria, p.nome AS produto,
           SUM(v.quantidade) AS unidades,
           SUM(v.quantidade * v.valor_unit) AS receita
      FROM vendas v
      JOIN produtos p ON p.id = v.produto_id
     GROUP BY p.categoria, p.nome
),
ranqueado AS (
    SELECT categoria, produto, unidades, receita,
           DENSE_RANK() OVER (PARTITION BY categoria ORDER BY receita DESC) AS pos
      FROM por_produto
)
SELECT categoria, produto, unidades, receita
  FROM ranqueado
 WHERE pos = 1
 ORDER BY receita DESC;

-- ============================================================
-- 5) Como o ticket médio evolui ao longo do ano?
--    (faturamento / nº de vendas por mês)
-- ============================================================
SELECT TO_CHAR(TRUNC(data_venda, 'MM'), 'YYYY-MM') AS mes,
       COUNT(*) AS vendas,
       ROUND(SUM(quantidade * valor_unit) / COUNT(*), 2) AS ticket_medio
  FROM vendas
 GROUP BY TRUNC(data_venda, 'MM')
 ORDER BY mes;

-- ============================================================
-- 6) Cliente de uma compra só vs. recorrente: quantos são e
--    quanto cada grupo representa da receita?
--    (agregação condicional com CASE dentro do SUM/COUNT)
-- ============================================================
WITH por_cliente AS (
    SELECT cliente_id,
           COUNT(*) AS compras,
           SUM(quantidade * valor_unit) AS total
      FROM vendas
     GROUP BY cliente_id
)
SELECT CASE WHEN compras = 1 THEN 'Comprou 1 vez' ELSE 'Recorrente' END AS grupo,
       COUNT(*) AS clientes,
       SUM(total) AS receita,
       ROUND(SUM(total) / SUM(SUM(total)) OVER () * 100, 1) AS pct_receita
  FROM por_cliente
 GROUP BY CASE WHEN compras = 1 THEN 'Comprou 1 vez' ELSE 'Recorrente' END
 ORDER BY receita DESC;

-- ============================================================
-- 7) Qual foi o melhor mês de cada categoria?
--    (CTE categoria x mês + RANK particionado)
-- ============================================================
WITH cat_mes AS (
    SELECT p.categoria,
           TRUNC(v.data_venda, 'MM') AS mes,
           SUM(v.quantidade * v.valor_unit) AS receita
      FROM vendas v
      JOIN produtos p ON p.id = v.produto_id
     GROUP BY p.categoria, TRUNC(v.data_venda, 'MM')
),
ranqueado AS (
    SELECT categoria, mes, receita,
           RANK() OVER (PARTITION BY categoria ORDER BY receita DESC) AS pos
      FROM cat_mes
)
SELECT categoria, TO_CHAR(mes, 'YYYY-MM') AS melhor_mes, receita
  FROM ranqueado
 WHERE pos = 1
 ORDER BY receita DESC;

-- ============================================================
-- 8) Quanto cada categoria representa do faturamento total?
--    (SUM OVER () para o total geral na mesma consulta)
-- ============================================================
SELECT p.categoria,
       SUM(v.quantidade * v.valor_unit) AS receita,
       ROUND(SUM(v.quantidade * v.valor_unit)
             / SUM(SUM(v.quantidade * v.valor_unit)) OVER () * 100, 1)
           AS pct_do_total
  FROM vendas v
  JOIN produtos p ON p.id = v.produto_id
 GROUP BY p.categoria
 ORDER BY receita DESC;

-- ============================================================
-- 9) Clientes cadastrados que nunca compraram (oportunidade)
--    (subconsulta NOT EXISTS)
-- ============================================================
SELECT COUNT(*) AS clientes_sem_compra
  FROM clientes c
 WHERE NOT EXISTS (SELECT 1 FROM vendas v WHERE v.cliente_id = c.id);
