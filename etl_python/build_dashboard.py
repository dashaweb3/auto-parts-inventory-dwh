import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

# 1. Подключаемся к твоей базе PostgreSQL
DB_USER = "postgres"
DB_PASSWORD = "1234" 
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "postgres"

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# 2. Забираем данные из твоей готовой бизнес-витрины
df = pd.read_sql("SELECT * FROM dm_inventory_health ORDER BY frozen_money_rub DESC", engine)

# 3. Настраиваем красивый визуальный стиль дашборда (2 графика рядом)
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6), dpi=150)
fig.patch.set_facecolor("#F8F9FA")

# --- ГРАФИК 1: Замороженный капитал по товарам и статусам (для отдела закупок) ---
colors_status = {
    "Неликвид (Dead Stock)": "#E63946",   # Красный акцент на проблему
    "Дефицит (Out-of-Stock)": "#F4A261",   # Оранжевый
    "Норма": "#2A9D8F"                     # Спокойный зеленый
}
bar_colors = [colors_status.get(st, "#457B9D") for st in df["inventory_status"]]

bars1 = ax1.barh(df["product_name"], df["frozen_money_rub"] / 1000, color=bar_colors)
ax1.invert_yaxis()  # Самые дорогие запасы сверху
ax1.set_title("Замороженный капитал на складе (тыс. руб.)", fontsize=12, fontweight="bold", pad=12)
ax1.set_xlabel("Тыс. рублей")
ax1.grid(axis="x", linestyle="--", alpha=0.5)
ax1.set_facecolor("white")

# Подписываем цифры прямо на столбиках
for bar, status in zip(bars1, df["inventory_status"]):
    width = bar.get_width()
    if width > 0:
        ax1.text(width + 1, bar.get_y() + bar.get_height()/2, f"{width:.1f} тыс. ({status.split()[0]})",
                 va="center", fontsize=9, fontweight="bold", color="#333333")

# --- ГРАФИК 2: Расхождения при приёмке УПД vs WMS (для претензионного отдела) ---
df_disc = df[df["total_discrepancy_qty"] != 0].copy()
bars2 = ax2.bar(df_disc["sku_code"], df_disc["total_discrepancy_qty"], color="#E76F51", width=0.5)
ax2.axhline(0, color="black", linewidth=1)
ax2.set_title("Накопленный недовоз при приёмке (УПД vs WMS, шт.)", fontsize=12, fontweight="bold", pad=12)
ax2.set_ylabel("Расхождение (штук)")
ax2.grid(axis="y", linestyle="--", alpha=0.5)
ax2.set_facecolor("white")

for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2, height - 1.5, f"{int(height)} шт.",
             ha="center", va="top", fontsize=10, fontweight="bold", color="white")

plt.suptitle("Управленческий дашборд: Здоровье запасов и контроль приёмки (dm_inventory_health)",
             fontsize=14, fontweight="bold", y=1.02)
plt.tight_layout()

# Сохраняем готовый график в папку docs/
output_path = "docs/dashboard_preview.png"
plt.savefig(output_path, bbox_inches="tight")
print(f"Дашборд успешно отрисован и сохранён в {output_path}!")
