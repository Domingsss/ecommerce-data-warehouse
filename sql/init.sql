CREATE TABLE IF NOT EXISTS dim_produtos (
    id_produto INT PRIMARY KEY,
    titulo VARCHAR(255),
    categoria VARCHAR(100),
    marca VARCHAR(100),
    preco NUMERIC(10, 2),
);

CREATE TABLE IF NOT EXISTS dim_clientes (
    id_usuario INT PRIMARY KEY,
    nome_completo VARCHAR(255),
    cidade VARCHAR(100),
    estado VARCHAR(100),
);

CREATE TABLE IF NOT EXISTS fato_vendas (
    id_venda SERIAL PRIMARY KEY,
    id_pedido INT,
    id_usuario INT REFERENCES dim_usuarios(id_usuario),
    id_produto INT REFERENCES dim_produtos(id_produto),
    quantidade INT,
    preco_unitario NUMERIC(10, 2),
    valor_total NUMERIC(10, 2),
    data_carga TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);