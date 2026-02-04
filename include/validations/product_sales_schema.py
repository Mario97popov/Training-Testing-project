import pandas as pd
import pandera.pandas as pa

from pandera.pandas import Column, Check

product_sales_ranking_schema = pa.DataFrameSchema({
    "product_id": Column(int),
    "revenue": Column(float, Check.ge(0)),
    "sales_count": Column(int, Check.ge(0)),
    "value_bucket": Column(int, Check.isin(["Low", "Medium", "High"])),
})

def validate_product_sales_schema(df: pd.DataFrame) -> pd.DataFrame:
    return product_sales_ranking_schema.validate(df)