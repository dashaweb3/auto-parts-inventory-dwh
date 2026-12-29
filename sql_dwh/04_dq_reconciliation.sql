-- СЛОЙ 4: Автотесты качества данных и сверка контрольных сумм («Ревизор»)

-- 1. Сверка контрольных сумм между сырым слоем (STG) и ядром (DDS) — должно сойтись до штуки!
SELECT 
    '1. Сырой слой (STG)' AS layer,
    COUNT(*) AS rows_count,
    SUM(fact_qty) AS total_fact_qty
FROM stg_wms_stock_moves

UNION ALL

SELECT 
    '2. Чистое ядро (DDS)' AS layer,
    COUNT(*) AS rows_count,
    SUM(fact_qty) AS total_fact_qty
FROM dds_fct_stock_moves;

-- 2. Проверка уникальности первичного ключа витрины (если вернуло 0 строк — дублей нет!)
SELECT warehouse, sku_code, COUNT(*) AS duplicates
FROM dm_inventory_health
GROUP BY warehouse, sku_code
HAVING COUNT(*) > 1;

-- 3. Просмотр итоговой витрины для бизнеса
SELECT * FROM dm_inventory_health ORDER BY frozen_money_rub DESC;
