import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp

def main():
    spark = SparkSession.builder \
        .appName("Enterprise-Ingestion-Raw-Ventas") \
        .config("spark.jars.packages", "org.postgresql:postgresql:42.6.0") \
        .getOrCreate()

    input_path = "/opt/spark/data/raw/ventas.parquet"
    
    db_host = os.getenv("POSTGRES_HOST", "postgres")
    db_port = os.getenv("POSTGRES_PORT", "5432")
    db_name = os.getenv("POSTGRES_DB", "enterprise_db")
    db_user = os.getenv("POSTGRES_USER", "postgres")
    db_password = os.getenv("POSTGRES_PASSWORD")
    
    if not db_password:
        raise ValueError("POSTGRES_PASSWORD no fue provisto como variable de entorno.")
    
    jdbc_url = f"jdbc:postgresql://{db_host}:{db_port}/{db_name}"

    print(f"[*] Leyendo dataset desde: {input_path}")
    df = spark.read.parquet(input_path)
    
    print(f"[*] Registros totales detectados en origen: {df.count()}")
    df_raw = df.withColumn("loaded_at", current_timestamp())

    print(f"[*] Escribiendo en PostgreSQL (Capa Raw) -> URL: {jdbc_url}")
    
    df_raw.write \
        .format("jdbc") \
        .option("url", jdbc_url) \
        .option("dbtable", "public.raw_ventas") \
        .option("user", db_user) \
        .option("password", db_password) \
        .option("driver", "org.postgresql.Driver") \
        .option("truncate", "true") \
        .mode("overwrite") \
        .save()

    print("[*] Ingesta a la capa Raw completada exitosamente.")
    spark.stop()

if __name__ == "__main__":
    main()