
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select monto
from "enterprise_db"."public"."dim_ventas"
where monto is null



  
  
      
    ) dbt_internal_test