--faturamento total e quantidade vendida por categoria
SELECT 
    p.categoria,
    COUNT(DISTINCT f.id_pedido) AS qtd_pedidos,
    SUM(f.quantidade) AS total_itens,
    SUM(f.valor_total) AS faturamento_total
FROM fato_vendas f
INNER JOIN dim_produtos p
    ON f.id_produtos = p.id_produto
GROUP BY p.categoria
ORDER BY faturamento_total DESC;

-- ranking dos top 5 produtos mais rentaveis (isso usa CTE + window function)
WITH vendas_por_produto AS (
    SELECT 
        p.titulo,
        p.categoria,
        SUM(f.quantidade) AS qtd_vendida,
        SUM(f.valor_total) AS receita_total
    FROM fato_vendas f
    INNER JOIN dim_produtos p
        ON f.id_produto = p.id_produto
    GROUP BY p.titulo, p.categoria
)
SELECT 
    RANK() OVER (ORDER BY receita_total DESC) AS ranking,
    titulo,
    categoria,
    qtd_vendida,
    receita_total
FROM vendas_por_produto
LIMIT 5;

-- top 5 clientes que mais compraram (com cidade e estado)
SELECT 
    u.nome_completo,
    u.cidade,
    u.estado,
    COUNT(DISTINCT f.id_pedido) AS total_pedidos,
    SUM(f.valor_total) AS total_gasto
FROM fato_vendas f
INNER JOIN dim_usuarios u
    ON f.id_usuario = u.id_usuario
GROUP BY u.nome_completo, u.cidade, u.estado
ORDER BY total_gasto DESC
LIMIT 5; 