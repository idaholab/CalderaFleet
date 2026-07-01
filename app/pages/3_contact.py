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
st.page_link(
    "home.py",
    label="Back to Home",
    icon=":material/home:",
)

render_footer()
