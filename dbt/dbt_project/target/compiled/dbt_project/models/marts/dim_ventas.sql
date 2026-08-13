SELECT 
    id_venta,
    producto,
    cantidad,
    precio_unitario,
    monto_total,
    raw_loaded_at,
    staging_updated_at
FROM "enterprise_db"."public"."stg_ventas"