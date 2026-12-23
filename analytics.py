"""File profiling, filtering, and reusable DuckDB measures."""

from dataclasses import dataclass
from io import BytesIO
import csv
import re

import duckdb
import pandas as pd


@dataclass(frozen=True)
class Measure:
    operation: str
    first: str | None = None
    second: str | None = None


AGGREGATIONS = {
    "Sum": "SUM",
    "Average": "AVG",
    "Minimum": "MIN",
    "Maximum": "MAX",
}


def sample_data() -> pd.DataFrame:
    dates = pd.date_range("2026-01-05", periods=26, freq="W-MON")
    regions = ("West", "Central", "East")
    categories = ("Accessories", "Hardware", "Software")
    rows = []
    for week, date in enumerate(dates):
        for region_index, region in enumerate(regions):
            for category_index, category in enumerate(categories):
                orders = 19 + (week * 3 + region_index * 7 + category_index * 5) % 31
                revenue = orders * (64 + week * 2 + 26 * category_index)
                rows.append((date, region, category, revenue, orders))
    return pd.DataFrame(rows, columns=["Order date", "Region", "Category", "Revenue", "Orders"])


def read_source(content: bytes, sheet: str | None = None) -> pd.DataFrame:
    if sheet is None:
        try:
            delimiter = csv.Sniffer().sniff(content[:8192].decode("utf-8-sig", errors="ignore"), delimiters=",;\t|").delimiter
        except csv.Error:
            delimiter = ","
        frame = pd.read_csv(BytesIO(content), sep=delimiter, encoding="utf-8-sig")
    else:
        frame = pd.read_excel(BytesIO(content), sheet_name=sheet, engine="openpyxl")
    if frame.empty:
        raise ValueError("The selected source has no data rows.")

    headers = []
    seen = set()
    for column in frame.columns:
        root = str(column).strip() or "Field"
        name, suffix = root, 2
        while name.casefold() in seen:
            name = f"{root} ({suffix})"
            suffix += 1
        headers.append(name)
        seen.add(name.casefold())
    frame.columns = headers

    for column in frame.select_dtypes(include=["string", "object"]):
        values = frame[column].dropna().astype(str)
        if values.empty:
            continue
        date_like = values.str.match(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}\b").mean() >= 0.9
        if date_like or re.search(r"\b(date|timestamp)\b", str(column), re.IGNORECASE):
            dates = pd.to_datetime(values, format="mixed", errors="coerce", utc=True)
            if dates.notna().all():
                frame[column] = dates.dt.tz_convert(None).reindex(frame.index)
    return frame


def profile(frame: pd.DataFrame) -> tuple[list[str], list[str], list[str]]:
    dates = [name for name in frame.select_dtypes(include=["datetime"]).columns if frame[name].notna().any()]
    numbers = [
        name for name in frame.select_dtypes(include=["number"]).columns
        if not re.search(r"(?:^|[ _-])(id|key|zip|postal)(?:$|[ _-])", name, re.IGNORECASE)
        and not name.endswith(("ID", "Id"))
        and frame[name].notna().any()
    ]
    categories = [
        name for name in frame.select_dtypes(include=["string", "object", "bool", "category"]).columns
        if 2 <= frame[name].nunique() <= 30
    ]
    return dates, numbers, categories


def default_measures(numbers: list[str]) -> dict[str, Measure]:
    return {"Rows": Measure("Count rows")} | {
        f"Total {column}": Measure("Sum", column) for column in numbers
    }


def quote_identifier(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def measure_sql(name: str, measures: dict[str, Measure]) -> str:
    measure = measures[name]
    if measure.operation == "Count rows":
        return "COUNT(*)"
    if measure.operation == "Ratio":
        numerator = measure_sql(measure.first, measures)
        denominator = measure_sql(measure.second, measures)
        return f"({numerator}) / NULLIF(({denominator}), 0)"
    field = quote_identifier(measure.first)
    if measure.operation == "Distinct count":
        return f"COUNT(DISTINCT {field})"
    return f"{AGGREGATIONS[measure.operation]}({field})"


def query(
    frame: pd.DataFrame,
    measures: dict[str, Measure],
    names: list[str],
    group: str | None = None,
    monthly: bool = False,
) -> pd.DataFrame:
    # Internal aliases keep source headers from colliding with result columns.
    columns = [f"{measure_sql(name, measures)} AS value_{index}" for index, name in enumerate(names)]
    suffix = ""
    if group is not None:
        field = quote_identifier(group)
        group_sql = f"date_trunc('month', {field})" if monthly else field
        columns.insert(0, f"{group_sql} AS segment")
        suffix = f" WHERE {field} IS NOT NULL GROUP BY 1 ORDER BY "
        suffix += "1" if monthly else "2 DESC NULLS LAST, 1 LIMIT 30"
    with duckdb.connect(config={"threads": 2}) as connection:
        connection.register("source", frame)
        return connection.execute(f"SELECT {', '.join(columns)} FROM source{suffix}").df()
