# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

import streamlit as st

from app.ui_helpers import (
    LOGO_PATH,
    render_logo,
    render_footer
)


st.set_page_config(
    page_title="Contact",
    page_icon="📞"
)

render_logo(LOGO_PATH)

st.title("Contact")

st.write("""
### Idaho National Laboratory

**Energy and Environment Science & Technology**

1955 Fremont Ave
Idaho Falls, ID 83402

**Email:** caldera@inl.gov
""")

st.divider()
try:
    if st.button(
            "Back to Home",
            icon=":material/home:",
            key="back_to_home_ContactsPage00",
        ):
        st.switch_page("home.py")
except Exception:
    st.caption("Home navigation is available when this workflow is opened from the main app.")

render_footer()
