# AI Analytics Studio

[Open the live portfolio demo on Vercel](https://ai-analytics-studio-liart.vercel.app).

An AI-assisted, browser-based business intelligence authoring tool. The long-term goal is to replace day-to-day report authoring workflows in Power BI Desktop.

## Phase one

- Upload a CSV or select an Excel `.xlsx` sheet. The app automatically profiles the source and generates a dashboard with relevant slicers.
- Change visual types and field assignments, then add reusable DAX-style measures that recalculate when slicers change.
- Ask AI to explain a visual or suggest a chart or measure. Review suggested edits before applying them.
- Build phase one in Python with Streamlit.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

- The app starts with sample sales data. Upload a CSV or `.xlsx` file in the sidebar to generate a dashboard from your data.
- Open the **⋮** menu and choose **Light** or **Dark**. Slicers update generated charts, the visual builder, and measure previews.
- The current build keeps uploads and measures in session. Saved dashboards and AI suggestions are planned.

## Portfolio deployment

- Host on Streamlit Community Cloud from the GitHub repository’s `main` branch. Set the entry point to `streamlit_app.py` and select Python 3.13, which matches the local verification environment. [Community Cloud deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
- Set the App URL subdomain to `ai-analytics-studio`. The intended portfolio address is `https://ai-analytics-studio.streamlit.app`.
- This public portfolio demo starts with synthetic sales data. AI suggestions and saved dashboards remain planned.
- Community Cloud apps hibernate after 12 hours without traffic. A visitor can wake the demo from its sleep screen. [App hibernation](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app#app-hibernation)

## Planning files

| File | Purpose |
| --- | --- |
| [Product blueprint](docs/BLUEPRINT.md) | User workflow, release scope, milestones, and acceptance criteria |
| [Architecture](docs/ARCHITECTURE.md) | Dashboard generation, query flow, measure semantics, and AI boundaries |
| [Tech stack guide](docs/TECH_STACK.md) | Why Python and Streamlit fit, library choices, and portfolio demonstration |
| [HTML concept](prototype.html) | Static upload, generated dashboard, slicers, visuals, and measure editor |

Open `prototype.html` directly in a browser to review the layout. It uses inline CSS and needs no server, JavaScript, or dependencies.

## Git workflow

- Keep planning documents and the HTML concept in Git. Commit related changes together with descriptive messages.
- Keep credentials, customer datasets, local environment files, and generated output outside Git.
- Add a remote when its provider and repository are chosen. Authenticate through the provider’s sign-in flow when needed.
