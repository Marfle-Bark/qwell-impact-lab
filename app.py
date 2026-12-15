"""Streamlit interface. Owner: Topher. Calls only functions in logic.py."""

import streamlit as st

import logic

st.set_page_config(page_title="QWELL prototype")

with st.sidebar:
    st.subheader("Big red button")
    if logic.paused():
        st.error("Paused: no Claude calls and no outbox drafts.")
        if st.button("Resume"):
            logic.set_paused(False)
            st.rerun()
    else:
        if st.button("Pause everything", type="primary"):
            logic.set_paused(True)
            st.rerun()
    st.caption(logic.usage_summary())

st.title("QWELL prototype")

if logic.demo_mode():
    st.info("Demo backup mode: showing results saved earlier, not live API calls.")

st.write(logic.healthcheck())

# Keep this at the bottom of the page: it shows judges what the privacy layer let through.
with st.expander("What we sent to Claude"):
    sent = logic.last_sent()
    if not sent:
        st.caption("Nothing yet.")
    for text in sent:
        st.code(text, language=None)
