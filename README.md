# Enterprise Ventas Pipeline

Pipeline de datos end-to-end: ingesta distribuida con PySpark, transformación y
tests de calidad con dbt, orquestación con Airflow, y observabilidad con
Prometheus + Grafana. Corre completo con Docker Compose.

## Arquitectura

data/raw/ventas.parquet (2000 filas: id_venta, producto, cantidad, precio_unitario)
│
▼
[Airflow DAG: enterprise_ventas_pipeline]
│
├─► run_spark_ingestion
│ Spark lee el parquet, agrega columna de auditoría (loaded_at),
│ escribe en PostgreSQL tabla public.raw_ventas vía JDBC
│ (truncate + overwrite: idempotente, no rompe las vistas de dbt)
│
├─► run_dbt_transformations
│ stg_ventas: lee de raw_ventas, calcula monto_total = cantidad * precio_unitario
│ dim_ventas: expone las columnas finales listas para consumo
│
└─► run_dbt_tests
8 tests (not_null, unique) sobre source, staging y mart


## Decisiones de arquitectura

- **Separación raw → staging → mart**: Spark solo ingiere datos crudos con
  metadata de auditoría, sin lógica de negocio. Todo el cálculo (monto_total,
  limpieza, tipado) vive en dbt, versionado y testeado — separa responsabilidades
  y evita que dos herramientas escriban sobre el mismo objeto en Postgres.
- **`truncate=true` en la escritura de Spark**: evita el error de Postgres
  `cannot drop table because other objects depend on it`, ya que las vistas de
  dbt (`stg_ventas`, `dim_ventas`) dependen de `raw_ventas`. Con truncate se
  vacía y repuebla la tabla sin tocar su definición, garantizando idempotencia
  (probado con múltiples corridas manuales consecutivas, todas exitosas).
- **Credenciales fuera del código**: la contraseña de Postgres se gestiona vía
  Airflow Variables (consumida con Jinja templating `{{ var.value.POSTGRES_PASSWORD }}`
  para no sobrecargar al scheduler) y `env_var()` en `profiles.yml` de dbt.
  Ningún archivo `.py` o `.yml` versionado contiene credenciales en texto plano.
- **Observabilidad con postgres-exporter**: Airflow no expone métricas
  Prometheus nativamente, por lo que se optó por instrumentar Postgres
  directamente vía `prometheuscommunity/postgres-exporter`, dando visibilidad
  real sobre conexiones activas, estado de la base y actividad de commits.

## Estructura del repositorio

.
├── airflow/dags/enterprise_ventas_pipeline.py # DAG de orquestación
├── src/spark/ingest_ventas.py # Job de ingesta distribuida
├── dbt/dbt_project/
│ ├── models/staging/ # sources.yml + stg_ventas.sql
│ ├── models/marts/dim_ventas.sql
│ └── models/schema.yml # tests de calidad
├── monitoring/
│ ├── prometheus/prometheus.yml
│ └── grafana/provisioning/ # datasource + dashboard autoprovisionado
├── tests/test_pipeline.py # tests con pytest
├── .github/workflows/ci.yml # CI: lint + pytest en cada push
├── data/raw/ventas.parquet # dataset de ejemplo (2000 filas)
└── docker-compose.yml # Postgres, Spark, Airflow, Prometheus, Grafana


## Cómo levantarlo

```bash
git clone <repo>
cd Data-pipeline
cp .env.example .env   # completar POSTGRES_PASSWORD, AIRFLOW_ADMIN_*, GRAFANA_ADMIN_PASSWORD
docker-compose up -d --build
```

Servicios disponibles:
- Airflow UI: http://localhost:8081 (admin / la definida en `.env`)
- Spark Master UI: http://localhost:8080
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin / la definida en `.env`)

## Ejecutar el pipeline

1. Entrar a la UI de Airflow, activar (unpause) el DAG `enterprise_ventas_pipeline`.
2. Disparar un Trigger manual.
3. Verificar que las 3 tareas (`run_spark_ingestion`, `run_dbt_transformations`,
   `run_dbt_tests`) terminen en verde.
4. Verificar datos: `docker exec -it postgres_dw psql -U postgres -d enterprise_db -c "SELECT COUNT(*) FROM public.dim_ventas;"`

## Testing

```bash
pytest tests/ -v
```

CI/CD: cada push/PR a `main` corre lint + pytest automáticamente (`.github/workflows/ci.yml`).

## Troubleshooting

- **Airflow no puede conectarse a Postgres (`host localhost`)**: confirmar que
  `dbt/profiles.yml` usa `host: postgres` (nombre del servicio en la red
  interna de Docker), no `localhost`.
- **Error `cannot drop table because other objects depend on it`**: confirmar
  que `ingest_ventas.py` tiene `.option("truncate", "true")` antes de
  `.mode("overwrite")`.
- **Variable `POSTGRES_PASSWORD` no encontrada por Airflow**: registrarla con
  `docker exec airflow_scheduler airflow variables set POSTGRES_PASSWORD <valor>`
  antes de disparar el DAG.
- **Grafana sin dashboards**: confirmar que el volumen
  `./monitoring/grafana/provisioning:/etc/grafana/provisioning` está montado en
  el servicio `grafana` del `docker-compose.yml`.