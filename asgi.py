"""ASGI entry point for the Vercel deployment."""

import os
from pathlib import Path

import streamlit as st


# Leave room for multipart form metadata under the Vercel Hobby request limit.
os.environ.setdefault("STREAMLIT_SERVER_MAX_UPLOAD_SIZE", "4")
os.environ.setdefault("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")
os.environ.setdefault("STUDIO_WEBSOCKET_UPLOAD", "1")

app = st.App(Path(__file__).with_name("streamlit_app.py"))
