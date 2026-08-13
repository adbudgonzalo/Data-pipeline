
  create view "enterprise_db"."public"."stg_ventas__dbt_tmp"
    
    
  as (
    

WITH source_data AS (
    SELECT
        id_venta,
        producto,
        cantidad,
        precio_unitario,
        loaded_at AS raw_loaded_at
    FROM "enterprise_db"."public"."raw_ventas"
)

SELECT
    id_venta,
    producto,
    cantidad,
    precio_unitario,
    -- Transformación de negocio: calculamos el monto total
    (cantidad * precio_unitario) AS monto_total,
    -- Trazabilidad
    raw_loaded_at,
    CURRENT_TIMESTAMP AS staging_updated_at
FROM source_data
  );