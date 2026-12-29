import pandas as pd
from sqlalchemy import create_engine
from datetime import date, timedelta
import random

# Настройки подключения к твоей базе PostgreSQL
DB_USER = "postgres"
DB_PASSWORD = "1234"  
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "postgres"

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

print("Генерируем данные склада автозапчастей...")

# Справочник товаров с историей цен (SCD Type 2)
products_data = [
    ("OC-90", "Фильтр масляный MAHLE", "Фильтры", 450.00, "2025-01-01", "2026-01-31", False),
    ("OC-90", "Фильтр масляный MAHLE", "Фильтры", 520.00, "2026-02-01", "2099-12-31", True),
    ("GDB-1550", "Колодки тормозные передние TRW", "Тормозная система", 2800.00, "2025-01-01", "2099-12-31", True),
    ("W-712/95", "Фильтр масляный MANN", "Фильтры", 890.00, "2025-01-01", "2026-06-30", False),
    ("W-712/95", "Фильтр масляный MANN", "Фильтры", 960.00, "2026-07-01", "2099-12-31", True),
    ("BKR6E-11", "Свеча зажигания NGK", "Зажигание", 320.00, "2025-01-01", "2099-12-31", True),
    ("6PK1195", "Ремень поликлиновой GATES", "Привод", 1450.00, "2025-01-01", "2099-12-31", True),
    ("DF4295", "Диск тормозной TRW (Неликвид)", "Тормозная система", 4100.00, "2025-01-01", "2099-12-31", True),
]

df_products = pd.DataFrame(products_data, columns=[
    "sku_code", "product_name", "category", "purchase_price", "valid_from", "valid_to", "is_current"
])

# Журнал складских операций (с пробелами в артикулах, недовозами и неликвидом)
random.seed(42)
moves = []
start_date = date(2026, 1, 1)
skus_active = ["OC-90", " oc-90 ", "GDB-1550", "W-712/95", "BKR6E-11", "6PK1195"]

moves.append({
    "move_date": date(2026, 2, 10),
    "doc_number": "УПД-10001",
    "warehouse": "Склад Москва-Юг",
    "sku_code": "DF4295",
    "move_type": "Приход",
    "doc_qty": 40,
    "fact_qty": 40
})

for i in range(1, 501):
    curr_date = start_date + timedelta(days=random.randint(0, 350))
    sku = random.choice(skus_active)
    m_type = random.choice(["Приход", "Приход", "Отгрузка", "Отгрузка", "Отгрузка"])
    doc_q = random.randint(10, 100)
    fact_q = doc_q - random.randint(1, 4) if (m_type == "Приход" and random.random() < 0.15) else doc_q

    moves.append({
        "move_date": curr_date,
        "doc_number": f"УПД-{10001 + i}",
        "warehouse": "Склад Москва-Юг",
        "sku_code": sku,
        "move_type": m_type,
        "doc_qty": doc_q,
        "fact_qty": fact_q
    })

df_moves = pd.DataFrame(moves)

# Загрузка в PostgreSQL
df_products.to_sql("stg_erp_products", engine, if_exists="replace", index=False)
df_moves.to_sql("stg_wms_stock_moves", engine, if_exists="replace", index=False)

print(f"Успешно загружено в PostgreSQL: {len(df_products)} записей справочника и {len(df_moves)} складских движений!")
