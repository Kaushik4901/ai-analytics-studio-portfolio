# Phase-one architecture

Use one Streamlit application with Python modules for ingestion, profiling, dashboard generation, querying, measures, and persistence. Streamlit handles the UI and calls the Python modules directly. [See the tech stack guide](TECH_STACK.md)

```text
CSV / Excel sheet -> Ingest and profile -> Typed dataset snapshot
                              |-> Dashboard generator -> Visual and slicer specs

Streamlit -> Active slicers and visual specs -> Measure and query engine -> DuckDB
          <- Aggregated results for KPI cards, Plotly charts, and tables

Optional AI -> Typed visual or measure proposal -> Same validators -> User review
```

## Data and generation

- Normalize headers into stable field IDs and keep source names for display. Profile data types, missing values, and distinct counts. Flag likely identifier fields and let users correct inferred types.
- Generate reproducible default specs from the profile. Prefer trends when a valid date and measure exist, comparisons for categories with manageable cardinality, and a data preview for sparse or ambiguous files. Show the aggregation and field names on generated visuals.
- Version the dataset, visual specs, slicer specs, and measure definitions. Use an upload fingerprint and the selected sheet to reuse the profile across Streamlit reruns. When replacing a source, keep the active dashboard until the new import validates and ask the user to resolve invalid bindings.
- Compile one effective filter context per visual from the active slicer selections and the visual’s grouping. Empty slicer selections mean all values. Combine different slicers with AND and multiple selections within one slicer with OR.
- Query DuckDB over the active dataset snapshot. Validate identifiers against the dataset schema, bind filter values as parameters, and limit chart output cardinality. The display title, chart type, field bindings, and aggregation are stored as a visual spec independent of the renderer.

## Measure semantics

- Support `SUM`, `AVERAGE`, `COUNTROWS`, `DISTINCTCOUNT`, `MIN`, `MAX`, `DIVIDE`, and references to saved measures. Provide a picker and a formula editor for the supported expressions.
- Parse expressions into a typed structure and validate field types, measure references, and cycles before running queries. Calculate measures inside the current slicer and visual context. Compute totals from the filtered data, including ratios whose totals need to be computed separately from their group values.
- For example, `Revenue = SUM(Sales[Revenue])`, `Orders = DISTINCTCOUNT(Sales[Order ID])`, and `Average order = DIVIDE([Revenue], [Orders])`. A zero denominator returns a blank by default. [DAX measures](https://learn.microsoft.com/en-us/dax/dax-overview) · [DIVIDE behavior](https://learn.microsoft.com/en-us/dax/divide-function-dax)

## State and AI

- Keep active edits and slicers in Streamlit Session State. Save local reports by persisting versioned specs in SQLite and normalized data as Parquet. Saved specs refer to datasets and fields by stable IDs and versions.
- Generate the first dashboard with profiling rules. The optional AI provider receives the schema and approved aggregates and returns typed suggestions or explanations with their field and filter context. Validate every proposal through the same authoring logic before users can apply it.
- Keep hosted demo uploads within the browser session’s server-side scope. Use public sample data for the default dashboard. Add authentication and workspace isolation before offering durable hosted storage for user files.
