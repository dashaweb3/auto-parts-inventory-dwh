-- СЛОЙ 2: Ядро хранилища (DDS) — справочник с историей цен (SCD2) и таблица фактов

DROP TABLE IF EXISTS dds_dim_products CASCADE;
CREATE TABLE dds_dim_products AS
SELECT 
    UPPER(REPLACE(TRIM(sku_code), ' ', '')) AS sku_code,
    TRIM(product_name) AS product_name,
    TRIM(category) AS category,
    CAST(purchase_price AS NUMERIC(10, 2)) AS purchase_price,
    CAST(valid_from AS DATE) AS valid_from,
    CAST(valid_to AS DATE) AS valid_to,
    CAST(is_current AS BOOLEAN) AS is_current
FROM stg_erp_products;

DROP TABLE IF EXISTS dds_fct_stock_moves CASCADE;
CREATE TABLE dds_fct_stock_moves AS
SELECT 
    m.move_date,
    m.doc_number,
    m.warehouse,
    m.clean_sku_code AS sku_code,
    m.move_type,
    m.doc_qty,
    m.fact_qty,
    -- Расхождение приемки: если < 0, значит недовоз (основание для претензии ТОРГ-2)
    (m.fact_qty - m.doc_qty) AS discrepancy_qty,
    -- Подтягиваем историческую цену, действовавшую именно в дату движения (SCD Type 2)
    COALESCE(p.purchase_price, 0) AS historical_price
FROM v_clean_stock_moves m
LEFT JOIN dds_dim_products p 
    ON m.clean_sku_code = p.sku_code 
    AND m.move_date BETWEEN p.valid_from AND p.valid_to;
