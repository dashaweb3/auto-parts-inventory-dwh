-- СЛОЙ 3: Бизнес-витрина здоровья запасов (dm_inventory_health)
-- Гранулярность: 1 строка = 1 склад + 1 артикул на текущую дату

DROP TABLE IF EXISTS dm_inventory_health;
CREATE TABLE dm_inventory_health AS
WITH stock_agg AS (
    SELECT 
        warehouse,
        sku_code,
        -- Доступный остаток (приходы минус отгрузки)
        SUM(CASE 
            WHEN move_type = 'Приход' THEN fact_qty 
            WHEN move_type = 'Отгрузка' THEN -fact_qty 
            ELSE 0 
        END) AS current_stock_qty,
        -- Накопленное расхождение при приемке (УПД vs сканер WMS)
        SUM(CASE WHEN move_type = 'Приход' THEN discrepancy_qty ELSE 0 END) AS total_discrepancy_qty,
        -- Дата последней продажи
        MAX(CASE WHEN move_type = 'Отгрузка' THEN move_date END) AS last_sale_date
    FROM dds_fct_stock_moves
    GROUP BY warehouse, sku_code
)
SELECT 
    CURRENT_DATE AS report_date,
    s.warehouse,
    s.sku_code,
    COALESCE(p.product_name, 'Новый артикул без карточки') AS product_name,
    COALESCE(p.category, 'Без категории') AS category,
    s.current_stock_qty,
    s.total_discrepancy_qty,
    s.last_sale_date,
    -- Дней без продаж (отталкиваемся от максимальной даты в базе для наглядности)
    ((SELECT MAX(move_date) FROM dds_fct_stock_moves) - s.last_sale_date) AS days_without_sales,
    -- Замороженный капитал по актуальной цене
    (s.current_stock_qty * COALESCE(p.purchase_price, 0)) AS frozen_money_rub,
    -- Статус для отдела закупок
    CASE 
        WHEN s.current_stock_qty <= 0 THEN 'Дефицит (Out-of-Stock)'
        WHEN ((SELECT MAX(move_date) FROM dds_fct_stock_moves) - s.last_sale_date) > 90 
             OR s.last_sale_date IS NULL THEN 'Неликвид (Dead Stock)'
        ELSE 'Норма'
    END AS inventory_status
FROM stock_agg s
LEFT JOIN dds_dim_products p 
    ON s.sku_code = p.sku_code 
    AND p.is_current = TRUE;
