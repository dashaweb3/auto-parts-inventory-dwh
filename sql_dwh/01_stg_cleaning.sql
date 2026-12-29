-- СЛОЙ 1: Очистка сырых данных («Стиральная машинка»)
-- Приводим артикулы к единому виду (убираем пробелы и делаем заглавными) и отсекаем пустоты

DROP VIEW IF EXISTS v_clean_stock_moves;
CREATE VIEW v_clean_stock_moves AS
SELECT 
    CAST(move_date AS DATE) AS move_date,
    TRIM(doc_number) AS doc_number,
    TRIM(warehouse) AS warehouse,
    UPPER(REPLACE(TRIM(sku_code), ' ', '')) AS clean_sku_code,
    TRIM(move_type) AS move_type,
    COALESCE(doc_qty, 0) AS doc_qty,
    COALESCE(fact_qty, 0) AS fact_qty
FROM stg_wms_stock_moves
WHERE sku_code IS NOT NULL 
  AND TRIM(sku_code) <> '';
