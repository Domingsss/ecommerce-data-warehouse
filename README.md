<p align="center">
  <img src="docs/assets/banner.png" alt="E-Commerce Data Warehouse: Pipeline ETL em Python, Pandas e PostgreSQL com modelagem Star Schema" width="100%" />
</p>
<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.13-3767A8?style=flat-square&labelColor=1B2632&logo=python&logoColor=white">
  <img alt="Pandas" src="https://img.shields.io/badge/Pandas-ETL-150458?style=flat-square&labelColor=1B2632&logo=pandas&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/DB-PostgreSQL-5A4BD1?style=flat-square&labelColor=1B2632&logo=postgresql&logoColor=white">
  <img alt="SQLAlchemy" src="https://img.shields.io/badge/ORM-SQLAlchemy-D71F00?style=flat-square&labelColor=1B2632">
</p>

**Pipeline ETL de E-commerce para Data Warehouse (Star Schema)**: extração automatizada de dados de produtos, usuários e carrinhos via API REST (`DummyJSON`), transformação e limpeza com Python/Pandas e carga idempotente no PostgreSQL com modelagem dimensional (`dim_produtos`, `dim_usuarios` e `fato_vendas`) pronta para consultas analíticas e BI.

```mermaid
flowchart LR
    API["DummyJSON REST API"] -->|Extract JSON| Python["Python + Pandas (ETL)"]
    Python -->|Transform & Clean| Schema["Modelagem Star Schema"]
    Schema -->|Load SQLAlchemy| DB[("PostgreSQL (ecommerce_dw)")]
    DB -->|SQL / CTEs / Window Functions| BI["Análises & Power BI"]
```

<p align="center"><sub>Visão simplificada do pipeline. Detalhes da modelagem em <a href="#arquitetura-e-decisões">Arquitetura e Decisões</a>.</sub></p>

## Como rodar

### 1. Pré-requisitos

- Python 3.10+
- PostgreSQL instalado localmente (ou via `docker-compose.yml`)

### 2. Criar banco e tabelas

Crie o banco `ecommerce_dw` no PostgreSQL (via pgAdmin ou `psql`) e execute o script de criação das tabelas em [`sql/init.sql`](sql/init.sql).

### 3. Instalar dependências e executar o ETL

```sh
git clone https://github.com/Domingsss/ecommerce-data-warehouse && cd ecommerce-data-warehouse
pip install -r requirements.txt
python src/etl.py
```

*(Ajuste a senha do banco na variável `DB_PASS` em `src/etl.py` antes de executar.)*

## Modelagem Star Schema

| Tabela | Tipo | Descrição | Chaves |
|---|---|---|---|
| `dim_produtos` | Dimensão | Catálogo de produtos, categoria, marca e preço | `id_produto` (PK) |
| `dim_usuarios` | Dimensão | Dados cadastrais dos clientes, cidade e estado | `id_usuario` (PK) |
| `fato_vendas` | Fato | Itens vendidos por pedido, quantidade e valor total | `id_venda` (PK), `id_usuario` (FK), `id_produto` (FK) |

## Arquitetura e Decisões

| Responsabilidade | Como funciona | Onde está |
|---|---|---|
| **Extração (Extract)** | Consumo de endpoints REST (`/products`, `/users`, `/carts` com `limit=0`) via `requests` | [`src/etl.py`](src/etl.py) |
| **Transformação (Transform)** | Normalização de campos aninhados, tipagem numérica e explosão de itens dos pedidos com `pandas` | [`src/etl.py`](src/etl.py) |
| **Integridade referencial** | Filtro pré-carga garantindo que apenas `id_usuario` e `id_produto` válidos entrem na tabela fato | [`src/etl.py`](src/etl.py), [`sql/init.sql`](sql/init.sql) |
| **Carga idempotente (Load)** | `TRUNCATE ... RESTART IDENTITY CASCADE` antes da inserção via `SQLAlchemy`, permitindo reexecuções sem duplicar registros | [`src/etl.py`](src/etl.py) |
| **Consultas analíticas** | Queries de faturamento por categoria, ranking de produtos e top clientes usando `JOIN`, `CTE` e `RANK() OVER` | [`sql/analytics_queries.sql`](sql/analytics_queries.sql) |

## Estrutura do repositório

```text
.
├── sql/
│   ├── init.sql                # Criação das tabelas Star Schema (dimensões e fato)
│   └── analytics_queries.sql   # Consultas analíticas (CTEs, Window Functions, JOINs)
├── src/
│   └── etl.py                  # Pipeline Extract, Transform & Load
├── docker-compose.yml          # Opcional: subida do PostgreSQL 16 em container
└── requirements.txt            # Dependências Python (requests, pandas, sqlalchemy, psycopg2-binary)
```
