import streamlit as st
import pandas as pd
from src.assistant import InspectionAssistant
from src.seeding import seed_demo_data

st.set_page_config(page_title="Group 67 | Renewable Installation Assistant", page_icon="☀️", layout="wide")
st.title("☀️ Renewable-Energy Installation Inspection & Commissioning Assistant")
st.caption("Group 67 | Phase I prototype | Synthetic demonstration records only")
assistant = InspectionAssistant()

with st.sidebar:
    st.header("Inspection workspace")
    st.caption("Synthetic example records are safe to add; existing records are not overwritten.")
    if st.button("Load synthetic demo scenarios", width="stretch"):
        created = seed_demo_data(assistant.db_path)
        if created:
            st.success(f"Added {created} synthetic demo site(s).")
        else:
            st.info("No new demo sites were added; existing demo IDs were left unchanged.")
    sites = assistant.list_sites()
    st.write(f"Registered sites: **{len(sites)}**")
    with st.form("create_site"):
        st.subheader("Register a site")
        sid = st.text_input("Site ID", placeholder="SOLAR-001")
        sname = st.text_input("Site name", placeholder="North Ridge Solar")
        if st.form_submit_button("Create site"):
            ok, msg = assistant.create_site(sid, sname)
            (st.success if ok else st.error)(msg)
            sites = assistant.list_sites()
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
        if st.button("Evaluate and record simulated commissioning", width="stretch"):
            ok, msg = assistant.commission(selected, approver)
            (st.success if ok else st.warning)(msg)

left, right = st.columns([1.2, 1])
with left:
    if sites:
        evaluations = [assistant.evaluate(site["site_id"]) for site in sites]
        complete_sites = sum(result["eligible"] for result in evaluations)
        metric_columns = st.columns(3)
        metric_columns[0].metric("Sites", len(sites))
        metric_columns[1].metric("Ready for simulated review", complete_sites)
        metric_columns[2].metric("Need attention", len(sites) - complete_sites)

        demo_scenarios = (
            ("DEMO-PASS", "All mandatory checks passed"),
            ("DEMO-FAIL", "Includes a failed check"),
            ("DEMO-PEND", "Checks are pending"),
        )
        demo_sites = {site["site_id"]: site for site in sites}
        visible_scenarios = [
            (site_id, description)
            for site_id, description in demo_scenarios
            if site_id in demo_sites
        ]
        if visible_scenarios:
            st.subheader("Synthetic demo scenarios")
            scenario_columns = st.columns(len(visible_scenarios))
            for column, (site_id, description) in zip(scenario_columns, visible_scenarios):
                result = assistant.evaluate(site_id)
                with column:
                    st.markdown(f"**{site_id}**")
                    st.caption(description)
                    st.metric("Checks passed", f"{result['passed']}/{result['total']}")
                    if result["eligible"]:
                        st.success("Eligible for simulated review")
                    elif result["failed"]:
                        st.error(f"{len(result['failed'])} failed check(s)")
                    else:
                        st.warning("Mandatory checks remain pending")
                    with st.expander("View demo records"):
                        st.dataframe(
                            pd.DataFrame(assistant.checks(site_id)),
                            width="stretch",
                            hide_index=True,
                        )

    st.subheader("Inspection status")
    if sites:
        for s in sites:
            result = assistant.evaluate(s['site_id'])
            st.markdown(f"**{s['site_id']} — {s['site_name']}**")
            st.progress(result['passed'] / result['total'] if result['total'] else 0)
            st.caption(result['message'])
            with st.expander("View checklist"):
                st.dataframe(pd.DataFrame(assistant.checks(s['site_id'])), width="stretch", hide_index=True)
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
