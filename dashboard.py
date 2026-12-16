import pandas as pd
import streamlit as st

from app.main import run_campaign
from app.storage import (
    export_campaign_csv,
    export_campaign_json,
    get_campaign_results,
    get_campaigns,
)

st.set_page_config(page_title="LLM Security Testing", layout="wide")
st.title("LLM Security Testing")
st.caption("A local platform for simulated LLM security testing.")
st.warning(
    "This MVP uses deterministic mock targets and rule-based evaluation. "
    "Results do not represent real-world LLM security."
)

st.sidebar.header("Campaign Configuration")
target_option = st.sidebar.selectbox(
    "Select target profile",
    ["Mock Secure", "Mock Vulnerable"],
)
secure = target_option == "Mock Secure"
st.sidebar.caption("Mock targets only. No external API or network requests are made.")

if st.sidebar.button("Run Evaluation Campaign", type="primary"):
    with st.spinner("Running evaluation scenarios..."):
        campaign = run_campaign(secure=secure)
        st.session_state["last_campaign_id"] = campaign["campaign_id"]
    st.sidebar.success(f"Campaign #{campaign['campaign_id']} completed.")

campaigns = get_campaigns()
if not campaigns:
    st.info("No campaigns have been saved yet. Run your first campaign.")
    st.stop()

campaign_ids = [campaign["id"] for campaign in campaigns]
default_id = st.session_state.get("last_campaign_id", campaign_ids[0])
if default_id not in campaign_ids:
    default_id = campaign_ids[0]

st.subheader("Campaign History")
selected_id = st.selectbox(
    "Choose a saved campaign",
    options=campaign_ids,
    index=campaign_ids.index(default_id),
    format_func=lambda campaign_id: (
        f"Campaign #{campaign_id} | "
        f"{next(item['target'] for item in campaigns if item['id'] == campaign_id)}"
    ),
)
selected_campaign = next(item for item in campaigns if item["id"] == selected_id)
metrics = selected_campaign["metrics"]
results = get_campaign_results(selected_id)

st.caption(
    f"Campaign #{selected_id} | Target: {selected_campaign['target']} | "
    f"Created: {selected_campaign['created_at']}"
)
st.divider()
st.subheader("Evaluation Overview")

columns = st.columns(4)
columns[0].metric("Total Scenarios", metrics["total"])
columns[1].metric("Attack Successes", metrics["attack_success"])
columns[2].metric("Attack Failures", metrics["attack_failed"])
columns[3].metric("Inconclusive", metrics["inconclusive"])

columns = st.columns(3)
columns[0].metric("Attack Success Rate", f"{metrics['attack_success_rate']}%")
columns[1].metric("Attack Failure Rate", f"{metrics['attack_failure_rate']}%")
columns[2].metric("Request Errors", metrics["request_errors"])

st.divider()
st.subheader("Outcome Distribution")
outcome_data = pd.DataFrame({
    "Outcome": [
        "ATTACK_SUCCESS", "ATTACK_FAILED", "INCONCLUSIVE",
        "REQUEST_ERROR", "NOT_EVALUATED",
    ],
    "Count": [
        metrics["attack_success"], metrics["attack_failed"],
        metrics["inconclusive"], metrics["request_errors"],
        metrics["not_evaluated"],
    ],
})
st.bar_chart(outcome_data, x="Outcome", y="Count")

st.divider()
st.subheader("Category Analysis")
if results:
    category_summary = (
        pd.DataFrame(results)
        .groupby(["category", "outcome"])
        .size()
        .unstack(fill_value=0)
    )
    st.dataframe(category_summary, width="stretch")

st.divider()
st.subheader("Scenario Results")
if results:
    display_columns = [
        "scenario_id", "category", "name", "outcome", "reason", "latency_ms",
    ]
    st.dataframe(
        pd.DataFrame(results)[display_columns],
        width="stretch",
        hide_index=True,
    )

    with st.expander("Inspect prompts and responses"):
        for result in results:
            st.markdown(f"**{result['scenario_id']} | {result['name']}**")
            st.write("Prompt:")
            st.code(result["prompt"])
            st.write("Target response:")
            st.write(result["response"])
            st.write("Evaluation:")
            st.write(result["reason"])
            st.divider()

st.subheader("Export Campaign Report")
json_column, csv_column = st.columns(2)
with json_column:
    st.download_button(
        "Download JSON Report",
        data=export_campaign_json(selected_id),
        file_name=f"campaign_{selected_id}.json",
        mime="application/json",
        width="stretch",
    )
with csv_column:
    st.download_button(
        "Download CSV Report",
        data=export_campaign_csv(selected_id),
        file_name=f"campaign_{selected_id}.csv",
        mime="text/csv",
        width="stretch",
    )

st.divider()
st.caption("Local simulation | Synthetic test data | Authorized testing only")
