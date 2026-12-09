import requests
import pandas as pd
from sqlalchemy import create_engine, text

# Conexão com o PostgreSQL local
DB_USER = "postgres"
DB_PASS = "24750104"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "ecommerce_dw"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)


def extract():
    print("1. Extraindo dados da API...")
    produtos = requests.get("https://dummyjson.com/products?limit=0").json()["products"]
    usuarios = requests.get("https://dummyjson.com/users?limit=0").json()["users"]
    carrinhos = requests.get("https://dummyjson.com/carts?limit=0").json()["carts"]
    return produtos, usuarios, carrinhos


def transform(produtos, usuarios, carrinhos):
    print("2. Transformando dados...")

    df_produtos = pd.DataFrame([
        {
            "id_produto": p["id"],
            "titulo": p["title"],
            "categoria": p["category"],
            "marca": p.get("brand", "sem marca"),
            "preco": float(p["price"]),
        }
        for p in produtos
    ])

    df_usuarios = pd.DataFrame([
        {
            "id_usuario": u["id"],
            "nome_completo": f"{u['firstName']} {u['lastName']}",
            "cidade": u.get("address", {}).get("city", "não informado"),
            "estado": u.get("address", {}).get("state", "não informado"),
        }
        for u in usuarios
    ])

    vendas = []
    for c in carrinhos:
        for item in c["products"]:
            vendas.append({
                "id_pedido": c["id"],
                "id_usuario": c["userId"],
                "id_produto": item["id"],
                "quantidade": int(item["quantity"]),
                "preco_unitario": float(item["price"]),
                "valor_total": float(item["total"]),
            })

    df_vendas = pd.DataFrame(vendas)

    #garante a integridade referencial
    df_vendas = df_vendas[
        df_vendas["id_usuario"].isin(df_usuarios["id_usuario"])
        & df_vendas["id_produto"].isin(df_produtos["id_produto"])
    ]

    return df_produtos, df_usuarios, df_vendas

def load(df_produtos, df_usuarios, df_vendas):
    print("3. carregando dados no PostgreSQL...")
    with engine.begin() as conn:
        conn.execute(
            text("TRUNCATE TABLE fato_vendas, dim_produtos, dim_usuarios RESTART IDENTITY CASCADE;")
        )

    df_produtos.to_sql("dim_produtos", engine, if_exists="append", index=False)
    df_usuarios.to_sql("dim_usuarios", engine, if_exists="append", index=False)
    df_vendas .to_sql("fato_vendas", engine, if_exists="append", index=False)

    print(
        f"carga concluido! {len(df_produtos)} produtos, {len(df_usuarios)} usuarios e {len(df_vendas)} itens de venda."
    )

if __name__ == "__main__":
    produtos, usuarios, carrinhos = extract()
    df_prod, df_user, df_vend = transform(produtos, usuarios, carrinhos)
    load(df_prod, df_user, df_vend)