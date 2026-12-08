import streamlit as st
import pandas as pd
from src.assistant import InspectionAssistant, REQUIRED_CHECKS

st.set_page_config(page_title="Group 67 | Renewable Installation Assistant", page_icon="☀️", layout="wide")
st.title("☀️ Renewable-Energy Installation Inspection & Commissioning Assistant")
st.caption("Group 67 | Phase I prototype | Synthetic demonstration records only")
assistant = InspectionAssistant()

with st.sidebar:
    st.header("Inspection workspace")
    sites = assistant.list_sites()
    st.write(f"Registered sites: **{len(sites)}**")
    with st.form("create_site"):
        st.subheader("Register a site")
        sid = st.text_input("Site ID", placeholder="SOLAR-001")
        sname = st.text_input("Site name", placeholder="North Ridge Solar")
        if st.form_submit_button("Create site"):
            ok, msg = assistant.create_site(sid, sname)
            (st.success if ok else st.error)(msg)
    if sites:
        selected = st.selectbox("Select site", [s['site_id'] for s in sites])
        rows = assistant.checks(selected)
        st.subheader("Update mandatory check")
        with st.form("update_check"):
            check_id = st.selectbox("Check", [r['check_id'] for r in rows])
            status = st.selectbox("Result", ["PASS", "FAIL", "PENDING"])
            evidence = st.text_input("Evidence reference", placeholder="e.g. TEST-REPORT-014")
            updated_by = st.text_input("Updated by", value="demo-inspector")
            if st.form_submit_button("Save check"):
                ok, msg = assistant.update_check(selected, check_id, status, evidence, updated_by)
                (st.success if ok else st.error)(msg)
        st.subheader("Commissioning gate")
        approver = st.text_input("Approval identity")
        if st.button("Evaluate and record simulated commissioning", use_container_width=True):
            ok, msg = assistant.commission(selected, approver)
            (st.success if ok else st.warning)(msg)

left, right = st.columns([1.2, 1])
with left:
    st.subheader("Inspection status")
    if sites:
        for s in sites:
            result = assistant.evaluate(s['site_id'])
            st.markdown(f"**{s['site_id']} — {s['site_name']}**")
            st.progress(result['passed'] / result['total'] if result['total'] else 0)
            st.caption(result['message'])
            with st.expander("View checklist"):
                st.dataframe(pd.DataFrame(assistant.checks(s['site_id'])), use_container_width=True, hide_index=True)
    else:
        st.info("Register a site from the sidebar to begin. The prototype uses synthetic records.")
with right:
    st.subheader("Conversational assistant")
    if "messages" not in st.session_state: st.session_state.messages = []
    if "dialogue_state" not in st.session_state: st.session_state.dialogue_state = {}
    for item in st.session_state.messages:
        with st.chat_message(item["role"]): st.markdown(item["content"])
    prompt = st.chat_input("Ask about a site, checklist or commissioning eligibility…")
    if prompt:
        st.session_state.messages.append({"role":"user", "content":prompt})
        answer, st.session_state.dialogue_state = assistant.reply(prompt, st.session_state.dialogue_state)
        st.session_state.messages.append({"role":"assistant", "content":answer})
        st.rerun()
    st.caption("Try: 'create site for SOLAR-001 North Ridge Solar', 'show checks for SOLAR-001', or 'commission SOLAR-001'.")

st.divider()
st.caption("Safety boundary: this is an academic workflow prototype. It does not inspect equipment, certify electrical safety, or issue a real commissioning approval.")
