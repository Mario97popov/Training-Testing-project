import pandas as pd
import pandera.pandas as pa

from pandera.pandas import Column, Check

seasonal_sales_pattern_schema = pa.DataFrameSchema({
    "quarter": Column(int),
    "category": Column(str),
    "total_sales": Column(int, Check.ge(0)),
})

def validate_seasonal_sales_pattern_schema(df: pd.DataFrame) -> pd.DataFrame:
    return seasonal_sales_pattern_schema.validate(df)