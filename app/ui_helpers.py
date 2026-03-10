from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st


def inject_button_styles() -> None:
    st.markdown(
        """
        <style>

        div.stButton > button {
            width: 100%;
            height: 80px;
            font-size: 18px;
            font-weight: 600;
            border-radius: 12px;
            border: 2px solid #00AEEF;
            background-color: white;
            color: #111827;
            transition: all 0.2s ease-in-out;
        }

        div.stButton > button:hover {
            background-color: #00AEEF;
            color: white;
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(0, 174, 239, 0.35);
        }

        div.stButton > button:focus {
            outline: none;
            box-shadow: 0 0 0 3px rgba(0, 174, 239, 0.35);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_logo(logo_path: Path) -> None:
    col1, col2, col3 = st.columns((1, 4, 1))
    with col2:
        st.image(str(logo_path))


def ensure_run_dir(base_dir: Path, run_id: str) -> Path:
    if "run_dir" not in st.session_state:
        st.session_state.run_dir = base_dir / run_id

    run_dir = Path(st.session_state.run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    st.session_state.run_dir = run_dir
    return run_dir


def persist_upload(uploaded_file, run_dir: Path) -> Path:
    run_dir = Path(run_dir)
    safe_name = Path(uploaded_file.name).name
    dest = run_dir / safe_name
    dest.write_bytes(uploaded_file.getbuffer())
    return dest


def upload_csv_section(
    title: str,
    label: str,
    help_text: str,
    run_dir: Path,
    uploaded_label_prefix: str,
    key: str | None = None,
) -> Path:
    st.title(title)
    uploaded = st.file_uploader(
        label,
        type="csv",
        accept_multiple_files=False,
        help=help_text,
        label_visibility="visible",
        key=key,
    )

    if uploaded is None:
        st.info("Upload a CSV to continue.")
        st.stop()

    csv_path = persist_upload(uploaded, run_dir)
    #st.write(f"{uploaded_label_prefix} Data Uploaded to : {csv_path}")
    return csv_path


def load_csv(csv_path: Path) -> pd.DataFrame:
    return pd.read_csv(csv_path)


def show_optional_dataframe(
    checkbox_label: str,
    subheader: str,
    df: pd.DataFrame,
) -> None:
    if st.checkbox(checkbox_label):
        st.subheader(subheader)
        st.write(df)
