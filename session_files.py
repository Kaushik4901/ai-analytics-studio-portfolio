"""Transfer Vercel uploads and exports through the active Streamlit session."""

from base64 import b64decode
from binascii import Error
from uuid import uuid4

import pandas as pd
import streamlit as st


UPLOAD_LIMIT = 4 * 1024 * 1024

file_picker = st.components.v2.component(
    "studio_session_upload",
    html="""
        <label for="studio-file">Upload CSV or Excel</label>
        <input id="studio-file" type="file" accept=".csv,.xlsx" />
        <small>CSV or XLSX · 4 MB per file</small>
        <p role="status"></p>
        <button type="button">Clear file</button>
    """,
    css="""
        label, small { display: block; }
        input { width: 100%; margin: .4rem 0; }
        input::file-selector-button, button {
            background: var(--st-secondary-background-color);
            color: var(--st-text-color);
            border: 1px solid var(--st-border-color, currentColor);
            border-radius: .375rem;
            padding: .35rem .6rem;
        }
        p:empty { display: none; }
        p { margin: .4rem 0; }
    """,
    js="""
        export default function({parentElement, data, setTriggerValue}) {
            const input = parentElement.querySelector('input');
            const status = parentElement.querySelector('[role="status"]');
            const clear = parentElement.querySelector('button');
            input.onchange = () => {
                const file = input.files[0];
                if (!file) return;
                if (!/\\.(csv|xlsx)$/i.test(file.name) || file.size > data.limit) {
                    status.textContent = 'Choose a CSV or XLSX file of 4 MB or less.';
                    input.value = '';
                    return;
                }
                const reader = new FileReader();
                reader.onload = () => {
                    if (input.files[0] !== file) return;
                    status.textContent = file.name;
                    setTriggerValue('selection', {
                        name: file.name,
                        encoded: reader.result.split(',', 2)[1],
                    });
                };
                reader.onerror = () => { status.textContent = 'This file could not be read.'; };
                reader.readAsDataURL(file);
            };
            clear.onclick = () => {
                input.value = '';
                status.textContent = '';
                setTriggerValue('selection', { clear: true });
            };
        }
    """,
)


def select_file() -> tuple[str, bytes] | None:
    selection = file_picker(key="studio_upload", data={"limit": UPLOAD_LIMIT}).get("selection")
    if isinstance(selection, dict):
        if selection.get("clear") is True:
            st.session_state.pop("studio_upload_data", None)
        else:
            name, encoded = selection.get("name"), selection.get("encoded")
            try:
                if not isinstance(name, str) or not name.lower().endswith((".csv", ".xlsx")):
                    raise ValueError("Unsupported file type")
                if not isinstance(encoded, str) or len(encoded) > 4 * ((UPLOAD_LIMIT + 2) // 3):
                    raise ValueError("Upload too large")
                content = b64decode(encoded, validate=True)
                if len(content) > UPLOAD_LIMIT:
                    raise ValueError("Upload too large")
                st.session_state.studio_upload_data = (name, content)
            except (ValueError, Error):
                st.error("Choose a valid CSV or XLSX file of 4 MB or less.")
    return st.session_state.get("studio_upload_data")


csv_downloader = st.components.v2.component(
    "studio_session_download",
    html='<button type="button">Download filtered CSV</button>',
    css="""
        button {
            background: var(--st-secondary-background-color);
            color: var(--st-text-color);
            border: 1px solid var(--st-border-color, currentColor);
            border-radius: .375rem;
            padding: .35rem .6rem;
        }
    """,
    js="""
        export default function({parentElement, data, setTriggerValue}) {
            const button = parentElement.querySelector('button');
            button.onclick = () => setTriggerValue('request', true);
            if (!data?.id || button.dataset.downloadId === data.id) return;
            button.dataset.downloadId = data.id;
            const url = URL.createObjectURL(new Blob([data.csv], {type: 'text/csv;charset=utf-8'}));
            const link = document.createElement('a');
            link.href = url;
            link.download = 'filtered-data.csv';
            link.click();
            setTimeout(() => URL.revokeObjectURL(url), 1000);
        }
    """,
)


def download_csv(frame: pd.DataFrame) -> None:
    def queue_download() -> None:
        st.session_state.studio_csv_download = {"id": uuid4().hex, "csv": frame.to_csv(index=False)}

    csv_downloader(
        key="studio_csv_export",
        data=st.session_state.pop("studio_csv_download", None),
        on_request_change=queue_download,
    )
