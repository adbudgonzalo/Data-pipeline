
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select monto_total
from "enterprise_db"."public"."dim_ventas"
where monto_total is null



  
  
      
    ) dbt_internal_test