{{ config(
    materialized='view'
) }}

WITH source_data AS (
    SELECT
        id_venta,
        producto,
        cantidad,
        precio_unitario,
        loaded_at AS raw_loaded_at
    FROM {{ source('raw', 'raw_ventas') }}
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