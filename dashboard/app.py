import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Care Transition Efficiency Dashboard", layout="wide")

# ---------- Load Data ----------
import os

# Build a path that works regardless of where the script is run from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(BASE_DIR, '..', 'outputs', 'processed_uac_data.csv'))
df['date'] = pd.to_datetime(df['date'])

# ---------- Header ----------
st.title("🏥 Care Transition Efficiency & Placement Outcome Analytics")
st.markdown("Live monitoring dashboard for the UAC care pipeline (CBP → HHS → Sponsor Placement)")

# ---------- Sidebar Controls ----------
st.sidebar.header("Filters")

min_date = df['date'].min()
max_date = df['date'].max()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Handle single-date edge case
if len(date_range) == 2:
    start_date, end_date = date_range
    mask = (df['date'] >= pd.Timestamp(start_date)) & (df['date'] <= pd.Timestamp(end_date))
    filtered_df = df[mask]
else:
    filtered_df = df

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Showing {len(filtered_df)} days of data**")
st.sidebar.markdown("---")
st.sidebar.markdown("""
### About This Dashboard
Tracks the flow of unaccompanied children through the U.S. care pipeline:
**CBP Custody → HHS Care → Sponsor Placement**

Built to surface process bottlenecks and outcome trends that raw headcount monitoring misses.
""")

csv_export = filtered_df.to_csv(index=False).encode('utf-8')
st.sidebar.download_button(
    label="📥 Download filtered data (CSV)",
    data=csv_export,
    file_name='care_transition_filtered_data.csv',
    mime='text/csv'
)

# ---------- KPI Summary Cards ----------
st.subheader("📊 Key Performance Indicators (Period Average)")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Transfer Efficiency", f"{filtered_df['transfer_efficiency_ratio'].mean():.2f}")
col2.metric("Discharge Effectiveness", f"{filtered_df['discharge_effectiveness'].mean():.3f}")
col3.metric("Pipeline Throughput", f"{filtered_df['pipeline_throughput'].mean():.2f}")
col4.metric("Avg Health Index", f"{filtered_df['pipeline_health_index'].mean():.1f} / 100")
col5.metric("Outcome Stability", f"{filtered_df['outcome_stability_score'].mean():.2f}")

st.markdown("---")

# ---------- Pipeline Health Index Chart ----------
st.subheader("🩺 Pipeline Health Index Over Time")
fig_health = px.line(filtered_df, x='date', y='pipeline_health_index',
                       title=None)
fig_health.add_hline(y=50, line_dash="dot", line_color="orange", annotation_text="Moderate threshold")
fig_health.add_hline(y=25, line_dash="dot", line_color="red", annotation_text="Critical threshold")
st.plotly_chart(fig_health, use_container_width=True)

st.markdown("---")

# ---------- Care Pipeline Flow ----------
st.subheader("🔄 Care Pipeline Flow Visualization")
fig_flow = go.Figure()
fig_flow.add_trace(go.Scatter(x=filtered_df['date'], y=filtered_df['cbp_custody'], name='CBP Custody (Load)'))
fig_flow.add_trace(go.Scatter(x=filtered_df['date'], y=filtered_df['hhs_care'], name='HHS Care (Load)'))
fig_flow.add_trace(go.Scatter(x=filtered_df['date'], y=filtered_df['hhs_discharged']*10, name='HHS Discharged (×10 for scale)'))
fig_flow.update_layout(xaxis_title='Date', yaxis_title='Count')
st.plotly_chart(fig_flow, use_container_width=True)

st.markdown("---")

# ---------- Transfer & Discharge Efficiency Panels ----------
st.subheader("⚡ Transfer & Discharge Efficiency Panels")

metric_choice = st.radio(
    "Select metric to view:",
    ["Transfer Efficiency Ratio", "Discharge Effectiveness", "Pipeline Throughput"],
    horizontal=True
)

metric_map = {
    "Transfer Efficiency Ratio": "transfer_efficiency_ratio",
    "Discharge Effectiveness": "discharge_effectiveness",
    "Pipeline Throughput": "pipeline_throughput"
}
selected_col = metric_map[metric_choice]

fig_metric = px.line(filtered_df, x='date', y=selected_col, title=f"{metric_choice} Over Time")
fig_metric.add_vline(x=pd.Timestamp('2025-02-10'), line_dash="dash", line_color="red",
                       annotation_text="Detected changepoint")
st.plotly_chart(fig_metric, use_container_width=True)

st.markdown("---")

# ---------- Bottleneck Detection Charts ----------
st.subheader("🚧 Bottleneck Detection: Backlog by Stage")

fig_backlog = go.Figure()
fig_backlog.add_trace(go.Scatter(x=filtered_df['date'], y=filtered_df['cbp_backlog_rate'], 
                                   name='CBP Backlog Rate', line=dict(color='steelblue')))
fig_backlog.add_trace(go.Scatter(x=filtered_df['date'], y=filtered_df['hhs_backlog_rate'], 
                                   name='HHS Backlog Rate', line=dict(color='darkorange')))
fig_backlog.add_hline(y=0, line_color="black", line_width=1)
fig_backlog.update_layout(xaxis_title='Date', yaxis_title='Net Flow (Entries − Exits, 7-day avg)')
st.plotly_chart(fig_backlog, use_container_width=True)

st.caption("Positive values = backlog building (more entering than exiting). Negative values = system clearing faster than intake.")

st.markdown("---")

# ---------- Outcome Trend & Stability Analysis ----------
st.subheader("📈 Outcome Stability Analysis")

col_a, col_b = st.columns(2)

with col_a:
    fig_stability = px.line(filtered_df, x='date', y='outcome_stability_score', 
                              title="Outcome Stability Score (Higher = More Consistent)")
    st.plotly_chart(fig_stability, use_container_width=True)

with col_b:
    fig_dwell = go.Figure()
    fig_dwell.add_trace(go.Scatter(x=filtered_df['date'], y=filtered_df['hhs_dwell_days_capped'], 
                                     name='HHS Dwell Time (days, capped)', line=dict(color='crimson')))
    fig_dwell.update_layout(title="Implied HHS Dwell Time (Little's Law)", 
                              xaxis_title='Date', yaxis_title='Days')
    st.plotly_chart(fig_dwell, use_container_width=True)

# ---------- Threshold-Based Alert Banner ----------
st.markdown("---")
latest_health = filtered_df['pipeline_health_index'].iloc[-1] if len(filtered_df) > 0 else None

if latest_health is not None:
    if latest_health < 25:
        st.error(f"🔴 CRITICAL: Latest Pipeline Health Index = {latest_health:.1f}/100 — system in severe distress")
    elif latest_health < 50:
        st.warning(f"🟠 MODERATE CONCERN: Latest Pipeline Health Index = {latest_health:.1f}/100")
    else:
        st.success(f"🟢 HEALTHY: Latest Pipeline Health Index = {latest_health:.1f}/100")

