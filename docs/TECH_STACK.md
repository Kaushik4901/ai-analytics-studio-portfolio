# Python tech stack guide

| Layer | Phase-one choice | What it does |
| --- | --- | --- |
| Web interface | Python and Streamlit | Upload CSV or XLSX files, render dashboard layouts, and handle slicers, visual configuration, and formula previews. [File uploader](https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader) · [Dashboard layouts](https://docs.streamlit.io/develop/concepts/design/dashboards) |
| Ingestion and profiling | pandas and openpyxl | Read CSV and Excel sheets, normalize values, and profile field types, missing values, and cardinality. [pandas Excel support](https://pandas.pydata.org/docs/reference/api/pandas.read_excel.html) |
| Analytics | DuckDB and Parquet | Query typed datasets with SQL for filtering, grouped aggregation, and reusable measures. Store local dataset snapshots in Parquet. [DuckDB Python](https://duckdb.org/docs/stable/clients/python/overview) |
| Visuals | Plotly Express and Streamlit tables and metrics | Create interactive line, bar, area, scatter, and donut charts in Python. Use Streamlit for tabular results and KPI cards. [Plotly Express](https://plotly.com/python/plotly-express/) · [Streamlit Plotly integration](https://docs.streamlit.io/develop/api-reference/charts/st.plotly_chart) |
| Report storage | SQLite | Save local dashboard definitions, measures, slicer choices, and dataset references for reopening later. |
| AI assistance | Optional Python provider adapter | Produce structured visual or measure suggestions and chart explanations. The app validates edits before the user can apply them. |

## Why Streamlit fits

- Streamlit supports the required upload, chart, and filter workflows with Python. Use built-in widgets for all essential edits and an orderly dashboard grid for phase one. [Streamlit dashboard patterns](https://docs.streamlit.io/develop/concepts/design/dashboards)
- Streamlit reruns code on interactions and keeps Session State for the active session. Preserve expensive import results across reruns and write saved reports to SQLite so users can reopen them after a session ends. [Streamlit execution and state](https://docs.streamlit.io/get-started/fundamentals/advanced-concepts)
- A freeform drag-and-drop canvas, deep keyboard editing, or a rich formula IDE would require custom frontend work. Revisit a Streamlit custom component or a React editor backed by a Python API only if those features become priorities. Keep Python query and measure modules independent of the UI. [Streamlit custom components](https://docs.streamlit.io/develop/concepts/custom-components/components-v2/state-and-triggers)

## Data analyst portfolio demo

- Use a public or synthetic sales file to demonstrate data profiling, automated visual selection, and interactive segmentation in one walkthrough.
- Show a slicer changing revenue, distinct orders, and average order value. Include a small SQL reconciliation with known totals to show how the measures were verified.
- Once implemented, describe the project on your résumé as a Python and Streamlit BI app that generates dashboards from Excel and CSV and calculates reusable, filter-aware measures with DuckDB SQL.
