import pandas as pd

from include.validations.enrich_schema import validate_output_enrich_schema
from include.validations.product_sales_schema import validate_product_sales_schema
from include.validations.product_schema import validate_input_products_schema, validate_output_products_schema
from include.validations.sales_schema import validate_input_sales_schema, validate_output_sales_schema
from include.validations.seasonal_sales_pattern import validate_seasonal_sales_pattern_schema


def transform_sales_data(sales_df: pd.DataFrame) -> pd.DataFrame:
    sales_df = validate_input_sales_schema(sales_df)
    sales_df.columns = sales_df.columns.str.strip().str.replace(" ", "_")
    sales_df["region"] = sales_df["region"].str.strip().str.lower()
    sales_df = sales_df.dropna(subset=["region", "timestamp"])
    sales_df = sales_df[(sales_df["price"] > 0) & (sales_df["quantity"] > 0)]
    sales_df["timestamp"] = pd.to_datetime(sales_df["timestamp"], format="mixed", errors="coerce")
    sales_df["total_sales"] = sales_df["quantity"] * sales_df["price"]
    return validate_output_sales_schema(sales_df)

def transform_products_data(products_df: pd.DataFrame) -> pd.DataFrame:
    products_df = validate_input_products_schema(products_df)
    products_df.columns = products_df.columns.str.strip().str.replace(" ", "_")
    products_df["brand"] = products_df["brand"].str.strip().str.upper()
    products_df["category"] = products_df["category"].str.strip().str.lower()
    products_df = products_df.dropna(subset=["product_id", "rating"])
    products_df = products_df.drop_duplicates()
    return validate_output_products_schema(products_df)

def merged_sales_and_products(sales_df: pd.DataFrame, products_df: pd.DataFrame) -> pd.DataFrame:
    merge_df = sales_df.merge(products_df, on="product_id", how="inner")
    return merge_df

def enrich_merged_data(merge_df: pd.DataFrame) -> pd.DataFrame:
    merge_df["timestamp"] = pd.to_datetime(merge_df["timestamp"], format="mixed", errors="coerce")
    merge_df["month"] = merge_df["timestamp"].dt.to_period("M").astype(str)
    merge_df["week"] = merge_df["timestamp"].dt.isocalendar().week
    merge_df["weekday"] = merge_df["timestamp"].dt.day_name()
    merge_df["hour"] = merge_df["timestamp"].dt.hour.astype("int64")
    merge_df["sales_bucket"] = pd.cut(
        merge_df["total_sales"],
        bins=[0,100,500,float("inf")],
        labels=["Low", "Medium", "High"],
    )
    merge_df["sales_bucket"] = merge_df["sales_bucket"].astype("int64")
    return validate_output_enrich_schema(merge_df)

def hourly_sales_trend(enriched_df: pd.DataFrame) -> pd.DataFrame:
    agg = enriched_df.groupby(["region", "category", "hour"], as_index=False).agg(hourly_sales_trend=("total_sales", "sum"))
    idx = agg.groupby(["region", "category"])["hourly_sales_trend"].idxmax()
    peaks = agg.loc[idx].reset_index(drop=True)
    return validate_output_hourly_sales_trend_schema(peaks)

def product_sales_ranking_with_brand(enriched_df: pd.DataFrame) -> pd.DataFrame:
    summary = (enriched_df.groupby(["product_id", "category", "brand", "rating"], as_index=False)
               .agg(revenue=("total_sales", "sum"), sales_count=("quantity", "sum")))

    summary["value_bucket"] = pd.qcut(
        summary["revenue"],
        q=[0, 0.2, 0.8, 1],
        labels=["Low", "Medium", "High"],
    )
    return validate_product_sales_schema(summary)


def seasonal_sales_pattern(enriched_df: pd.DataFrame) -> pd.DataFrame:
    enriched_df["timestamp"] = pd.to_datetime(enriched_df["timestamp"], errors="coerce")
    enriched_df["quarter"] = enriched_df["timestamp"].dt.to_period("Q").astype(str)
    seasonal_patterns = enriched_df.groupby(["quarter", "category"], as_index=False).agg(total_sales=("total_sales", "sum"))

    return validate_seasonal_sales_pattern_schema(seasonal_patterns)