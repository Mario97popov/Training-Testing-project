import pandas as pd
import pandera.pandas as pa

from pandera.pandas import Column, Check
from pandera.errors import SchemaError

enrich_output_schema = pa.DataFrameSchema({
    "sales_id": Column(int),
    "product_id": Column(int),
    "region": Column(str),
    "quantity": Column(int),
    "price": Column(float),
    "timestamp": Column(pa.DateTime),
    "total_sales": Column(float),
    "category": Column(str),
    "brand": Column(str),
    "rating": Column(float),
    "month": Column(str),
    "hour": Column(str),
    "sales_bucket": Column(str),
})


def validate_output_enrich_schema(merge_df: pd.DataFrame) -> pd.DataFrame:
    return enrich_output_schema.validate(merge_df)