# Product blueprint

## Phase-one workflow

1. Upload one CSV or Excel `.xlsx` workbook. For workbooks with multiple sheets, select the sheet to analyze.
2. The app profiles column types, missing values, and cardinality. Show the inferred types and let the user correct them.
3. Automatically generate a dashboard using the available fields. Typical outputs include numeric summaries, trends by date, category comparisons, and a data table.
4. Add slicers for suitable date, category, and numeric fields. Slicer changes recalculate every compatible visual and measure on the page. Provide a reset control and an empty-results state.
5. Customize the dashboard. Add or remove a visual, switch among KPI, table, bar, line, area, scatter, and donut options, and change fields, aggregation, and titles. Disable incompatible choices and explain which fields they need.
6. Create a named measure with a formula, check its result against the current slicers, and reuse it in cards and charts. Show formula validation errors before applying changes.
7. Ask AI to explain a result or draft a visual or measure. Review proposed edits before applying them.
8. Save and reopen the dashboard in the local portfolio workspace. Export current table or visual results to CSV.

## Workspace views

- **Dashboard** shows the source, generated visuals, page-level slicers, and the selected visual’s configuration.
- **Data preview** shows source rows, inferred types, and missing values.
- **Measures** shows saved formulas, validation, and a preview based on the active slicers.
- **AI assistant** displays the proposal, relevant fields and filters, and an apply action for edits.

## Acceptance criteria

| Milestone | Acceptance criteria |
| --- | --- |
| Upload and generate | A CSV and an equivalent Excel sheet produce the same default dashboard without manual chart construction. A dataset without dates generates no time trend. Numeric identifiers are excluded from default sums. |
| Slice and customize | Changing a category or date slicer changes the cards, charts, and table consistently. Reset restores the original values. Swapping from line to bar preserves compatible field bindings. |
| Create and reuse measures | Revenue, distinct orders, and average order value match fixture results under different slicers. Invalid fields and circular references show validation errors. Dividing by zero returns a blank value. |
| Demonstrate and save | Reopening a saved dashboard restores its visuals, formulas, and slicer choices. An AI-suggested chart can be reviewed and applied. The generation and editing workflow works when AI is unavailable. |

## Scope

- Start with one imported table at a time and one author per local workspace. A hosted portfolio demo can use sample data with session-only uploads.
- Defer multiple tables and relationships, full DAX support, Power Query M, scheduled refresh, shared editing, and Power BI project import.
