import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, current_timestamp

def main():
    # Inicialización de SparkSession con soporte dinámico para el driver JDBC de PostgreSQL
    spark = SparkSession.builder \
        .appName("Enterprise-Ingestion-Staging-Ventas") \
        .config("spark.jars.packages", "org.postgresql:postgresql:42.6.0") \
        .getOrCreate()

    # Rutas y parámetros de conexión basados en variables de entorno del stack
    input_path = "/opt/spark/data/ventas.parquet"
    
    db_host = os.getenv("POSTGRES_HOST", "postgres")
    db_port = os.getenv("POSTGRES_PORT", "5432")
    db_name = os.getenv("POSTGRES_DB", "airflow")
    db_user = os.getenv("POSTGRES_USER", "airflow")
    db_password = os.getenv("POSTGRES_PASSWORD", "airflow")
    
    jdbc_url = f"jdbc:postgresql://{db_host}:{db_port}/{db_name}"

    print(f"[*] Leyendo dataset desde: {input_path}")
    df = spark.read.parquet(input_path)
    
    # Validaciones iniciales y conteo en memoria distribuida
    total_rows = df.count()
    print(f"[*] Registros totales detectados en origen: {total_rows}")
    df.printSchema()

    # Transformación de negocio estándar y metadatos de auditoría
    if "ingreso_total" not in df.columns and "cantidad" in df.columns and "precio_unitario" in df.columns:
        df = df.withColumn("ingreso_total", col("cantidad") * col("precio_unitario"))
    
    df_staging = df.withColumn("loaded_at", current_timestamp())

    # Escritura idempotente en PostgreSQL (Capa Staging)
    # El uso de mode('overwrite') asegura que ejecuciones repetidas reemplacen el staging limpiamente sin duplicados.
    print(f"[*] Escribiendo en PostgreSQL (Staging) -> URL: {jdbc_url}")
    
    df_staging.write \
        .format("jdbc") \
        .option("url", jdbc_url) \
        .option("dbtable", "public.stg_ventas") \
        .option("user", db_user) \
        .option("password", db_password) \
        .option("driver", "org.postgresql.Driver") \
        .mode("overwrite") \
        .save()

    print("[*] Ingesta a Staging completada exitosamente.")
    spark.stop()

if __name__ == "__main__":
    main()