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

    # Tarea 1: Ingesta batch distribuida con Spark (Jinja template para variable)
    run_spark_ingestion = BashOperator(
        task_id='run_spark_ingestion',
        bash_command=(
            'docker exec '
            '-e POSTGRES_USER=postgres '
            '-e POSTGRES_PASSWORD={{ var.value.POSTGRES_PASSWORD }} '
            '-e POSTGRES_DB=enterprise_db '
            'spark_master /opt/spark/bin/spark-submit '
            '--master spark://spark-master:7077 '
            '--jars /opt/spark/jars/postgresql-42.6.0.jar '
            '/opt/spark/src/spark/ingest_ventas.py'
        )
    )

    # Tarea 2: Transformaciones con dbt (Exportamos variable para el profiles.yml)
    run_dbt_transformations = BashOperator(
        task_id='run_dbt_transformations',
        bash_command='export POSTGRES_PASSWORD={{ var.value.POSTGRES_PASSWORD }} && cd /opt/airflow/dbt/dbt_project && dbt run --profiles-dir ..'
    )

    # Tarea 3: Tests de calidad de datos con dbt (Exportamos variable para el profiles.yml)
    run_dbt_tests = BashOperator(
        task_id='run_dbt_tests',
        bash_command='export POSTGRES_PASSWORD={{ var.value.POSTGRES_PASSWORD }} && cd /opt/airflow/dbt/dbt_project && dbt test --profiles-dir ..'
    )

    # Lineage / Dependencias de ejecución
    run_spark_ingestion >> run_dbt_transformations >> run_dbt_tests