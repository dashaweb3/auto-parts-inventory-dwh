import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from sqlalchemy import create_engine

DB_USER = "postgres"
DB_PASSWORD = "1234"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "postgres"

engine = create_engine(f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")
df = pd.read_sql("SELECT * FROM dm_inventory_health ORDER BY frozen_money_rub DESC", engine)

# Убираем дубликаты по артикулу, оставляя только самую высокую (актуальную) стоимость
df = df.drop_duplicates(subset=["sku_code"], keep="first")

plt.rcParams["font.sans-serif"] = "DejaVu Sans"
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6), dpi=150)
fig.patch.set_facecolor("#F8F9FA")

# --- ГРАФИК 1: Стоимость остатков на складе (тыс. руб.) ---
colors_status = {
    "Неликвид (Dead Stock)": "#E63946",   # Красный — тревога, деньги заморожены
    "Дефицит (Out-of-Stock)": "#F4A261",   # Оранжевый
    "Норма": "#2A9D8F"                     # Зеленый — ходовой товар
}
bar_colors = [colors_status.get(st, "#457B9D") for st in df["inventory_status"]]

bars1 = ax1.barh(df["product_name"], df["frozen_money_rub"] / 1000, color=bar_colors)
ax1.invert_yaxis()
ax1.set_xlim(0, (df["frozen_money_rub"].max() / 1000) * 1.38)
ax1.set_title("Стоимость остатков на складе (тыс. руб.)", fontsize=12, fontweight="bold", pad=12)
ax1.set_xlabel("Тыс. рублей")
ax1.grid(axis="x", linestyle="--", alpha=0.5)
ax1.set_facecolor("white")

for bar, status in zip(bars1, df["inventory_status"]):
    width = bar.get_width()
    label_text = f"{width:,.0f} тыс. ({status.split()[0]})".replace(",", " ")
    ax1.text(width + (ax1.get_xlim()[1] * 0.02), bar.get_y() + bar.get_height()/2,
             label_text, va="center", fontsize=9, fontweight="bold", color="#222222")

# Легенда для левого графика
legend_left = [
    Patch(facecolor="#2A9D8F", label="Норма (оборачиваемый запас)"),
    Patch(facecolor="#E63946", label="Неликвид (> 90 дней без продаж)")
]
ax1.legend(handles=legend_left, loc="lower right", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=9)

# --- ГРАФИК 2: Накопленный недовоз при приёмке (УПД vs WMS, шт.) ---
df_disc = df[df["total_discrepancy_qty"] < 0].copy()
df_disc["shortage_abs"] = df_disc["total_discrepancy_qty"].abs()
df_disc = df_disc.sort_values("shortage_abs", ascending=False)

bars2 = ax2.bar(df_disc["sku_code"], df_disc["shortage_abs"], color="#E76F51", width=0.5)
ax2.set_ylim(0, df_disc["shortage_abs"].max() * 1.25)
ax2.set_title("Накопленный недовоз от поставщиков (УПД vs WMS, шт.)", fontsize=12, fontweight="bold", pad=12)
ax2.set_ylabel("Недовезено (штук)")
ax2.grid(axis="y", linestyle="--", alpha=0.5)
ax2.set_facecolor("white")

for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2, height + 0.5, f"{int(height)} шт.",
             ha="center", va="bottom", fontsize=10, fontweight="bold", color="#222222")

# Легенда для правого графика
legend_right = [
    Patch(facecolor="#E76F51", label="Расхождение УПД vs WMS (основание для акта ТОРГ-2)")
]
ax2.legend(handles=legend_right, loc="upper right", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=9)

plt.suptitle("Управленческий дашборд: Здоровье запасов и контроль приёмки (dm_inventory_health)",
             fontsize=14, fontweight="bold", y=1.02)
plt.tight_layout()

plt.savefig("docs/dashboard_preview.png", bbox_inches="tight")
print("Дашборд с легендами для обоих графиков успешно сохранен!")
