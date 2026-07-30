from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'enterprise_ventas_pipeline',
    default_args=default_args,
    description='Pipeline End-to-End: Spark Ingestion + dbt Transformations',
    schedule_interval='@daily',
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=['enterprise', 'spark', 'dbt', 'postgres'],
) as dag:

    # Tarea 1: Ejecución del proceso Batch distribuido con Spark
    run_spark_ingestion = BashOperator(
        task_id='run_spark_ingestion',
        bash_command=(
            'docker exec '
            '-e POSTGRES_USER=postgres '
            '-e POSTGRES_PASSWORD=postgres_enterprise_pass '
            '-e POSTGRES_DB=enterprise_db '
            'spark_master /opt/spark/bin/spark-submit '
            '--master spark://spark-master:7077 '
            '--jars /opt/spark/jars/postgresql-42.6.0.jar '
            '/opt/spark/src/spark/ingest_ventas.py'
        )
    )

    # Tarea 2: Ejecución de las transformaciones declarativas con dbt
    run_dbt_transformations = BashOperator(
        task_id='run_dbt_transformations',
        bash_command='cd /opt/airflow/dbt_project && dbt run --profiles-dir .'
    )

    # Tarea 3: Pruebas automatizadas de calidad de datos con dbt test
    run_dbt_tests = BashOperator(
        task_id='run_dbt_tests',
        bash_command='cd /opt/airflow/dbt_project && dbt test --profiles-dir .'
    )

    # Definición del Lineage y Orden de Ejecución Secuencial
    run_spark_ingestion >> run_dbt_transformations >> run_dbt_tests