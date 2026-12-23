"""Streamlit entry point for AI Analytics Studio."""

from hashlib import sha256
from io import BytesIO
import os
from zipfile import BadZipFile

from openpyxl.utils.exceptions import InvalidFileException
import pandas as pd
import plotly.express as px
import streamlit as st

from analytics import AGGREGATIONS, Measure, default_measures, profile, query, read_source, sample_data


def load_dataset() -> tuple[pd.DataFrame, str, str]:
    with st.sidebar:
        st.header("Data source")
        if os.environ.get("STUDIO_SESSION_FILES") == "1":
            from session_files import select_file

            source = select_file()
        else:
            upload = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])
            source = (upload.name, upload.getvalue()) if upload is not None else None

        if source is None:
            st.session_state.pop("dataset", None)
            st.session_state.pop("excel_sheets", None)
            return sample_data(), "Sample sales data", "sample"

        filename, content = source
        fingerprint = sha256(content).hexdigest()
        sheet = None
        try:
            if filename.lower().endswith(".xlsx"):
                cached_excel = st.session_state.get("excel_sheets")
                if cached_excel is None or cached_excel[0] != fingerprint:
                    with pd.ExcelFile(BytesIO(content), engine="openpyxl") as workbook:
                        cached_excel = (fingerprint, workbook.sheet_names)
                    st.session_state.excel_sheets = cached_excel
                sheet = st.selectbox("Excel sheet", cached_excel[1], key=f"sheet_{fingerprint}")
            dataset_id = f"{fingerprint}:{sheet}"
            cached_dataset = st.session_state.get("dataset")
            if cached_dataset is None or cached_dataset[0] != dataset_id:
                frame = read_source(content, sheet)
                st.session_state.dataset = (dataset_id, frame, filename, sheet)
        except (ValueError, OSError, KeyError, BadZipFile, InvalidFileException):
            st.error("This file or sheet could not be read. Check that it is a populated UTF-8 CSV or a valid .xlsx workbook.")
            if "dataset" not in st.session_state:
                return sample_data(), "Sample sales data", "sample"
            st.caption("Showing the last valid upload.")

    dataset_id, frame, filename, sheet = st.session_state.dataset
    label = f"{filename} · {sheet}" if sheet else filename
    return frame, label, dataset_id


def apply_slicers(frame: pd.DataFrame, dates: list[str], categories: list[str], scope: str) -> pd.DataFrame:
    with st.sidebar:
        st.header("Slicers")
        filtered = frame
        if dates:
            date = dates[0]
            start, end = frame[date].min().date(), frame[date].max().date()
            if start < end:
                period = st.date_input(date, (start, end), min_value=start, max_value=end, key=f"{scope}:dates")
                if len(period) == 2 and period != (start, end):
                    filtered = filtered[filtered[date].dt.date.between(*period)]
        for index, category in enumerate(categories[:4]):
            options = sorted(frame[category].dropna().astype(str).unique())
            selected = st.multiselect(category, options, placeholder="All values", key=f"{scope}:category:{index}")
            if selected:
                filtered = filtered[filtered[category].astype("string").isin(selected)]
        st.button("Reset slicers", key=f"{scope}:reset", on_click=reset_slicers, args=(scope,))
        st.caption("Appearance: choose Light or Dark in the ⋮ menu.")
    return filtered


def reset_slicers(scope: str) -> None:
    for key in list(st.session_state):
        if key == f"{scope}:dates" or key.startswith(f"{scope}:category:"):
            del st.session_state[key]


def format_value(value: float) -> str:
    if pd.isna(value):
        return "—"
    return f"{value:,.2f}".rstrip("0").rstrip(".")


def show_chart(figure, key: str, *, legend: bool = False) -> None:
    figure.update_layout(height=330, margin=dict(l=16, r=16, t=20, b=16), showlegend=legend)
    st.plotly_chart(figure, key=key, width="stretch", config={"displaylogo": False})


def measure_editor(frame: pd.DataFrame, numbers: list[str], measures: dict[str, Measure]) -> None:
    st.subheader("Create a measure")
    name = st.text_input("Measure name", placeholder="Average order value").strip()
    operations = ["Count rows", "Distinct count", "Ratio"]
    if numbers:
        operations[1:1] = list(AGGREGATIONS)
    operation = st.selectbox("Calculation", operations)
    first = second = None
    if operation == "Ratio":
        left, right = st.columns(2)
        first = left.selectbox("Numerator", list(measures))
        second = right.selectbox("Denominator", list(measures))
    elif operation != "Count rows":
        first = st.selectbox("Field", list(frame.columns) if operation == "Distinct count" else numbers)

    draft = Measure(operation, first, second)
    preview = query(frame, {**measures, "": draft}, [""]).iloc[0, 0]
    st.metric("Preview under current slicers", format_value(preview), border=True)
    if name and name.casefold() in {saved.casefold() for saved in measures}:
        st.warning("Choose a unique measure name.")
    elif st.button("Save measure", type="primary", disabled=not name):
        measures[name] = draft
        st.rerun()
    st.dataframe(
        pd.DataFrame([{"Measure": name, "Calculation": measure.operation, "Field or numerator": measure.first, "Denominator": measure.second}
                      for name, measure in measures.items()]),
        hide_index=True,
    )


def main() -> None:
    st.set_page_config(page_title="AI Analytics Studio", page_icon="📊", layout="wide")
    frame, source, scope = load_dataset()
    dates, numbers, categories = profile(frame)
    filtered = apply_slicers(frame, dates, categories, scope)
    if st.session_state.get("measure_scope") != scope:
        st.session_state.measure_scope = scope
        st.session_state.measures = default_measures(numbers)
    measures = st.session_state.measures

    st.title("AI Analytics Studio", anchor=False)
    st.text(source)
    st.caption(f"{len(filtered):,} of {len(frame):,} rows · {len(frame.columns)} fields")
    dashboard, customize, data, calculations = st.tabs(["Dashboard", "Customize visual", "Data preview", "Measures"])

    with dashboard:
        st.subheader("Overview", anchor=False)
        names = list(measures)
        cards = st.multiselect("KPI measures", names, default=names[:3], max_selections=4, key=f"{scope}:kpis")
        if cards:
            values = query(filtered, measures, cards).iloc[0]
            for column, label, value in zip(st.columns(len(cards)), cards, values):
                column.metric(label, format_value(value), border=True)
        if filtered.empty:
            st.info("No rows match the current slicers.")
        else:
            amount = f"Total {numbers[0]}" if numbers else "Rows"
            if dates and categories:
                trend, breakdown = st.columns(2)
            else:
                trend = breakdown = st.container()
            if dates:
                with trend.container(border=True):
                    st.markdown("**Monthly trend**")
                    result = query(filtered, measures, [amount], dates[0], monthly=True)
                    show_chart(px.line(result, x="segment", y="value_0", markers=True, labels={"segment": "Month", "value_0": amount}), "trend")
            if categories:
                with breakdown.container(border=True):
                    st.markdown("**Category breakdown**")
                    result = query(filtered, measures, [amount], categories[0])
                    show_chart(px.bar(result, x="segment", y="value_0", labels={"segment": categories[0], "value_0": amount}), "breakdown")
            if not dates and not categories:
                st.dataframe(filtered.head(20), hide_index=True)

    with customize:
        st.subheader("Visual builder", anchor=False)
        plot_types = ["Table", "KPI"]
        if dates or categories:
            plot_types.extend(["Bar", "Line", "Area"])
        if categories:
            plot_types.append("Donut")
        if len(numbers) > 1:
            plot_types.append("Scatter")
        options = st.columns(3)
        kind = options[0].selectbox("Visual type", plot_types, index=2 if dates or categories else 0, key=f"{scope}:kind")
        if kind == "Scatter":
            x = options[1].selectbox("X field", numbers, key=f"{scope}:scatter_x")
            y = options[2].selectbox("Y field", numbers, index=1, key=f"{scope}:scatter_y")
            show_chart(px.scatter(filtered.head(5000), x=x, y=y), "custom_scatter")
        elif kind == "Table":
            st.dataframe(filtered.head(1000), hide_index=True)
        else:
            name = options[1].selectbox("Measure", list(measures), key=f"{scope}:visual_measure")
            if kind == "KPI":
                st.metric(name, format_value(query(filtered, measures, [name]).iloc[0, 0]), border=True)
            else:
                group = options[2].selectbox("Group by", categories if kind == "Donut" else dates + categories, key=f"{scope}:visual_group:{kind}")
                result = query(filtered, measures, [name], group, monthly=group in dates)
                if result.empty:
                    st.info("No rows match this visual.")
                elif kind == "Donut":
                    if result["value_0"].fillna(0).lt(0).any() or not result["value_0"].gt(0).any():
                        st.info("Choose a measure with nonnegative values and a positive total for the donut chart.")
                    else:
                        figure = px.pie(result, names="segment", values="value_0", hole=0.56)
                        show_chart(figure, "custom_donut", legend=True)
                else:
                    factory = {"Bar": px.bar, "Line": px.line, "Area": px.area}[kind]
                    show_chart(factory(result, x="segment", y="value_0", labels={"segment": group, "value_0": name}), "custom_grouped")

    with data:
        st.subheader("Filtered data", anchor=False)
        st.dataframe(filtered.head(1000), hide_index=True)
        if len(filtered) > 1000:
            st.caption("Showing the first 1,000 rows. The export includes all matching rows.")
        if os.environ.get("STUDIO_SESSION_FILES") == "1":
            from session_files import download_csv

            download_csv(filtered)
        else:
            st.download_button("Download filtered CSV", lambda: filtered.to_csv(index=False), "filtered-data.csv", "text/csv")

    with calculations:
        measure_editor(filtered, numbers, measures)


main()
