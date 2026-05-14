from datetime import datetime
from airflow import DAG
from airflow.providers.docker.operators.docker import DockerOperator

default_args = {
    'owner': 'airflow',
}

NETWORK = 'financial-data-pipeline_default'

with DAG(
    dag_id='financial_etl',
    default_args=default_args,
    start_date=datetime(2026, 5, 14),
    schedule_interval=None,
    catchup=False,
) as dag:

    extract = DockerOperator(
        task_id='extract',
        image='financial-data-pipeline-etl:latest',
        api_version='auto',
        auto_remove=True,
        command='python app/etl/extract_data.py',
        docker_url='unix://var/run/docker.sock',
        network_mode=NETWORK,
    )

    transform = DockerOperator(
        task_id='transform',
        image='financial-data-pipeline-etl:latest',
        api_version='auto',
        auto_remove=True,
        command='python app/etl/transform_data.py',
        docker_url='unix://var/run/docker.sock',
        network_mode=NETWORK,
    )

    load = DockerOperator(
        task_id='load',
        image='financial-data-pipeline-etl:latest',
        api_version='auto',
        auto_remove=True,
        command='python app/etl/load_data.py',
        docker_url='unix://var/run/docker.sock',
        network_mode=NETWORK,
    )

    extract >> transform >> load
