from pyspark.sql import SparkSession
from pyspark.sql.functions import col, current_timestamp

def run_spark_pipeline():
    # Inicialización de la sesión de Spark con soporte para PostgreSQL JDBC
    spark = SparkSession.builder \
        .appName("EnterpriseVentasIngestion") \
        .config("spark.jars.packages", "org.postgresql:postgresql:42.5.4") \
        .getOrCreate()

    print("--- Iniciando proceso de Ingesta con PySpark ---")

    # Simulación o lectura de datos fuente (ej. archivos generados o CSV crudo)
    # Si lees de un CSV, podés usar spark.read.option("header", True).csv("path/to/data.csv")
    
    # Dataset de ejemplo estructurado para pruebas e integración
    data = [
        (1, "Producto A", 10, 150.50, "2026-08-01"),
        (2, "Producto B", 5, 300.00, "2026-08-02"),
        (3, "Producto C", 2, 1200.00, "2026-08-03")
    ]
    columns = ["id_venta", "producto", "cantidad", "monto_total", "fecha"]

    df = spark.createDataFrame(data, columns)

    # Transformación y limpieza inicial
    df_transformed = df \
        .withColumn("monto_total", col("monto_total").cast("double")) \
        .withColumn("processed_at", current_timestamp())

    print(f"Registros procesados en Spark: {df_transformed.count()}")

    # Configuración de conexión al Data Warehouse (PostgreSQL)
    postgres_url = "jdbc:postgresql://postgres_dw:5432/enterprise_db"
    properties = {
        "user": "postgres",
        "password": "postgrespassword",  # O ajustalo según tus variables de entorno
        "driver": "org.postgresql.Driver"
    }

    df_transformed.write \
        .jdbc(url=postgres_url, table="raw_ventas", mode="append", properties=properties)

    print("--- Ingesta y volcado a PostgreSQL completados con éxito ---")
    spark.stop()

if __name__ == "__main__":
    run_spark_pipeline()