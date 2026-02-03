import pandas as pd
from airflow.decorators import dag, task, task_group
from airflow.utils import yaml
from pendulum import datetime
from airflow.exceptions import AirflowException
from include.ETL.extract_data import get_storage_options, extract_data_from_s3

with open("include/config.yaml") as file:
    config = yaml.safe_load(file)

@dag(
    schedule = None,
    start_date=datetime(2025, 1, 1),
    catchup = False,
    tags=['retail'],
)
def retail_etl_dag():
    s3_hook, storage_options = get_storage_options(config["aws_conn_id"])

    @task_group(group_id="extract_group")
    def extract_group():

        @task()
        def extract_csv_files(bucket: str, folder: str, aws_conn_id: str) -> list:
            return extract_data_from_s3(bucket, folder, aws_conn_id, "csv")

        @task()
        def extract_json_files(bucket: str, folder: str, aws_conn_id: str) -> list:
            return extract_data_from_s3(bucket, folder, aws_conn_id, "json")

        @task()
        def get_sales_path(paths: list) -> str:
            for path in paths:
                if "sales" in path.lower():
                    return path
            raise AirflowException("Sales path not found")

        @task()
        def get_product_path(paths: list) -> str:
            for path in paths:
                if "product" in path.lower():
                    return path
            raise AirflowException("Product path not found")

        csv_paths = extract_csv_files(config["s3"]["bucket"], config["s3"]["folder"], config["aws_conn_id"])
        json_paths = extract_json_files(config["s3"]["bucket"], config["s3"]["folder"], config["aws_conn_id"])

        sales_path = get_sales_path(csv_paths)
        product_path = get_product_path(json_paths)

        return {
            "sales_path": sales_path,
            "product_path": product_path,
        }

    extract_output = extract_group()
    sales_path = extract_output["sales_path"]
    product_path = extract_output["product_path"]

retail_etl_dag()