from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.exceptions import AirflowException
from docker.types import Mount

default_args = {
    'owner': 'airflow',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'execution_timeout': timedelta(hours=2),
}

NETWORK = 'financial-data-pipeline_default'
DATA_VOLUME = 'financial_pipeline_data'

with DAG(
    dag_id='financial_etl',
    default_args=default_args,
    start_date=datetime(2026, 5, 14),
    schedule_interval='0 2 * * *',  # Executa diariamente às 2 AM
    catchup=False,
    sla_miss_callback=None,  # Pode adicionar notificação aqui
    tags=['etl', 'financial', 'daily'],
) as dag:
    """
    Pipeline ETL de dados financeiros - Orquestrada no Airflow
    
    Fluxo:
    1. extract: Gera dados sintéticos (users, merchants, devices, transactions)
    2. transform: Limpa e padroniza os dados (pandas)
    3. load: Insere no PostgreSQL com validações
    
    SLA: 2 horas de execução total
    Retry: 2 tentativas com 5 minutos de intervalo
    """

    extract = DockerOperator(
        task_id='extract',
        image='financial-data-pipeline-etl:latest',
        api_version='auto',
        auto_remove=True,
        command='python app/etl/extract_data.py',
        docker_url='unix://var/run/docker.sock',
        network_mode=NETWORK,
        mounts=[Mount(target='/app/data', source=DATA_VOLUME, type='volume')],
        mount_tmp_dir=False,
        execution_timeout=timedelta(minutes=30),
    )

    transform = DockerOperator(
        task_id='transform',
        image='financial-data-pipeline-etl:latest',
        api_version='auto',
        auto_remove=True,
        command='python app/etl/transform_data.py',
        docker_url='unix://var/run/docker.sock',
        network_mode=NETWORK,
        mounts=[Mount(target='/app/data', source=DATA_VOLUME, type='volume')],
        mount_tmp_dir=False,
        execution_timeout=timedelta(minutes=30),
    )

    load = DockerOperator(
        task_id='load',
        image='financial-data-pipeline-etl:latest',
        api_version='auto',
        auto_remove=True,
        command='python app/etl/load_data.py',
        docker_url='unix://var/run/docker.sock',
        network_mode=NETWORK,
        mounts=[Mount(target='/app/data', source=DATA_VOLUME, type='volume')],
        mount_tmp_dir=False,
        execution_timeout=timedelta(minutes=30),
    )

    extract >> transform >> load
