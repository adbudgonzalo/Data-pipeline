
  create view "enterprise_db"."public"."dim_ventas__dbt_tmp"
    
    
  as (
    SELECT 
    id_venta,
    producto,
    cantidad,
    precio_unitario,
    monto_total,
    raw_loaded_at,
    staging_updated_at
FROM "enterprise_db"."public"."stg_ventas"
  );