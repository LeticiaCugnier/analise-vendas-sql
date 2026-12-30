-- 01_tabelas.sql — base de vendas fictícia para análise (Oracle)
-- 180 clientes, 24 produtos em 4 categorias, 730 vendas em 2025.

CREATE TABLE clientes (
    id     NUMBER PRIMARY KEY,
    nome   VARCHAR2(100) NOT NULL,
    cidade VARCHAR2(80),
    uf     CHAR(2)
);

CREATE TABLE produtos (
    id        NUMBER PRIMARY KEY,
    nome      VARCHAR2(100) NOT NULL,
    categoria VARCHAR2(50)  NOT NULL,
    preco     NUMBER(10,2)  NOT NULL CHECK (preco > 0)
);

CREATE TABLE vendas (
    id         NUMBER PRIMARY KEY,
    cliente_id NUMBER NOT NULL REFERENCES clientes(id),
    produto_id NUMBER NOT NULL REFERENCES produtos(id),
    data_venda DATE   NOT NULL,
    quantidade NUMBER NOT NULL CHECK (quantidade > 0),
    valor_unit NUMBER(10,2) NOT NULL CHECK (valor_unit > 0)
);

CREATE INDEX idx_vendas_data    ON vendas(data_venda);
CREATE INDEX idx_vendas_cliente ON vendas(cliente_id);
CREATE INDEX idx_vendas_produto ON vendas(produto_id);
