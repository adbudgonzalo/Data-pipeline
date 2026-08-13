SELECT 
    id_venta,
    producto,
    cantidad,
    precio_unitario,
    monto_total,
    raw_loaded_at,
    staging_updated_at
FROM {{ ref('stg_ventas') }}