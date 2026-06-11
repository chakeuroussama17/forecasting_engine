import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from openai import OpenAI
from forecast import project_metric, compute_rev_per_employee

st.set_page_config(
    page_title="Business Forecasting Engine",
    page_icon="📈",
    layout="wide",
)

st.markdown("""
<style>
    .block-container { padding-top: 2rem; }
    .metric-label { font-size: 0.75rem; color: #888; text-transform: uppercase; letter-spacing: 0.05em; }
    .scenario-header { font-size: 0.7rem; font-weight: 600; text-transform: uppercase;
                       letter-spacing: 0.06em; color: #888; margin-bottom: 0.25rem; }
    .stTabs [data-baseweb="tab"] { font-size: 0.85rem; }
</style>
""", unsafe_allow_html=True)

SCENARIO_COLORS = ["#378ADD", "#1D9E75", "#EF9F27", "#D85A30"]
SCENARIO_DASHES = ["solid", "dash", "dot", "dashdot"]
BADGE_LABELS    = ["Base", "Upside", "Stretch", "Downside"]

DEFAULTS = [
    dict(name="Conservative", rev=1_000_000, rg=15, hc=50, hg=10, inv=200_000, ig=8),
    dict(name="Moderate",     rev=1_000_000, rg=25, hc=50, hg=18, inv=200_000, ig=15),
    dict(name="Aggressive",   rev=1_000_000, rg=38, hc=50, hg=28, inv=200_000, ig=22),
    dict(name="Downside",     rev=1_000_000, rg=5,  hc=50, hg=3,  inv=200_000, ig=2),
]


def fmt_currency(n):
    if n >= 1_000_000_000:
        return f"${n/1e9:.2f}B"
    if n >= 1_000_000:
        return f"${n/1e6:.2f}M"
    return f"${n/1e3:.0f}K"


def fmt_people(n):
    return f"{int(n):,}"


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    horizon = st.radio("Time horizon", [3, 5, 10], index=0, horizontal=True, format_func=lambda x: f"{x} yr")
    st.divider()
    st.markdown("## 📋 Scenarios")

    scenarios = []
    for i, d in enumerate(DEFAULTS):
        with st.expander(f"**Scenario {chr(65+i)} — {BADGE_LABELS[i]}**", expanded=(i == 0)):
            name = st.text_input("Name", value=d["name"], key=f"name_{i}")
            c1, c2 = st.columns(2)
            with c1:
                rev  = st.number_input("Starting revenue ($)", value=d["rev"],  step=50_000, key=f"rev_{i}")
                hc   = st.number_input("Starting headcount",   value=d["hc"],   step=5,      key=f"hc_{i}")
                inv  = st.number_input("Starting inventory ($)",value=d["inv"],  step=10_000, key=f"inv_{i}")
            with c2:
                rg   = st.number_input("Revenue growth (%/yr)", value=float(d["rg"]),  step=1.0, key=f"rg_{i}")
                hg   = st.number_input("Headcount growth (%/yr)",value=float(d["hg"]), step=1.0, key=f"hg_{i}")
                ig   = st.number_input("Inventory growth (%/yr)",value=float(d["ig"]), step=1.0, key=f"ig_{i}")
        scenarios.append(dict(name=name, rev=rev, rg=rg, hc=hc, hg=hg, inv=inv, ig=ig))

    st.divider()
    run = st.button("▶  Run forecast", use_container_width=True, type="primary")


# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown("# 📈 Multi-Scenario Business Forecasting Engine")
st.caption("Model revenue, headcount, and inventory across 4 scenarios — with AI-generated narrative.")

if not run and "forecast_data" not in st.session_state:
    st.info("Configure your scenarios in the sidebar and click **Run forecast** to begin.")
    st.stop()

if run:
    years  = list(range(horizon + 1))
    labels = ["Now"] + [f"Yr {y}" for y in range(1, horizon + 1)]
    data   = []
    for s in scenarios:
        data.append({
            "meta":      s,
            "rev_proj":  project_metric(s["rev"], s["rg"],  horizon),
            "hc_proj":   project_metric(s["hc"],  s["hg"],  horizon),
            "inv_proj":  project_metric(s["inv"], s["ig"],  horizon),
        })
    st.session_state["forecast_data"] = data
    st.session_state["horizon"]       = horizon
    st.session_state["labels"]        = labels
    st.session_state["narrative"]     = None

fd     = st.session_state["forecast_data"]
hz     = st.session_state["horizon"]
labels = st.session_state["labels"]


# ── Summary metrics ───────────────────────────────────────────────────────────
st.markdown("### Year {} summary".format(hz))
cols = st.columns(4)
for i, (d, col) in enumerate(zip(fd, cols)):
    with col:
        dot = f'<span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:{SCENARIO_COLORS[i]};margin-right:6px;vertical-align:1px"></span>'
        st.markdown(f'<div class="metric-label">{dot}{d["meta"]["name"]}</div>', unsafe_allow_html=True)
        st.metric(label="", value=fmt_currency(d["rev_proj"][-1]),
                  delta=f"{d['meta']['rg']}%/yr revenue growth")


# ── Charts ────────────────────────────────────────────────────────────────────
st.markdown("### Projections")
tab_rev, tab_hc, tab_inv = st.tabs(["Revenue", "Headcount", "Inventory"])

def make_chart(metric_key, fmt_fn, y_title):
    fig = go.Figure()
    for i, d in enumerate(fd):
        fig.add_trace(go.Scatter(
            x=labels,
            y=d[metric_key],
            name=d["meta"]["name"],
            line=dict(color=SCENARIO_COLORS[i], dash=SCENARIO_DASHES[i], width=2.5),
            mode="lines+markers",
            marker=dict(size=6, color=SCENARIO_COLORS[i]),
            hovertemplate=f"<b>{d['meta']['name']}</b><br>%{{x}}: {fmt_fn(0).replace('0','%{y:,.0f}')}<extra></extra>",
        ))
    fig.update_layout(
        height=340,
        margin=dict(l=0, r=0, t=20, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        yaxis_title=y_title,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(gridcolor="rgba(128,128,128,0.1)"),
        xaxis=dict(gridcolor="rgba(128,128,128,0.05)"),
    )
    return fig

with tab_rev:
    st.plotly_chart(make_chart("rev_proj", fmt_currency, "Revenue ($)"), use_container_width=True)
with tab_hc:
    fig_hc = go.Figure()
    for i, d in enumerate(fd):
        fig_hc.add_trace(go.Scatter(
            x=labels, y=d["hc_proj"], name=d["meta"]["name"],
            line=dict(color=SCENARIO_COLORS[i], dash=SCENARIO_DASHES[i], width=2.5),
            mode="lines+markers", marker=dict(size=6, color=SCENARIO_COLORS[i]),
        ))
    fig_hc.update_layout(height=340, margin=dict(l=0,r=0,t=20,b=0),
        legend=dict(orientation="h",yanchor="bottom",y=1.02,xanchor="right",x=1),
        yaxis_title="Headcount", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(gridcolor="rgba(128,128,128,0.1)"), xaxis=dict(gridcolor="rgba(128,128,128,0.05)"))
    st.plotly_chart(fig_hc, use_container_width=True)
with tab_inv:
    st.plotly_chart(make_chart("inv_proj", fmt_currency, "Inventory ($)"), use_container_width=True)


# ── Comparison table ──────────────────────────────────────────────────────────
st.markdown("### Side-by-side comparison — Year {}".format(hz))

rows = []
for metric, key, fmt_fn in [
    ("Revenue",         "rev_proj", fmt_currency),
    ("Headcount",       "hc_proj",  fmt_people),
    ("Inventory",       "inv_proj",  fmt_currency),
    ("Rev / employee",  None,       fmt_currency),
]:
    row = {"Metric": metric}
    raws = []
    for d in fd:
        if key:
            val = d[key][-1]
        else:
            val = compute_rev_per_employee(d["rev_proj"][-1], d["hc_proj"][-1])
        row[d["meta"]["name"]] = fmt_fn(int(val))
        raws.append((d["meta"]["name"], int(val)))
    best = max(raws, key=lambda x: x[1])[0]
    row["Best"] = best
    rows.append(row)

df = pd.DataFrame(rows).set_index("Metric")
st.dataframe(df, use_container_width=True)


# ── AI narrative ───────────────────────────────────────────────────────────────
st.markdown("### AI narrative summary")

if st.session_state.get("narrative"):
    st.info(st.session_state["narrative"])
else:
    if "OPENAI_API_KEY" not in st.secrets:
        st.warning("Add your OpenAI API key to Streamlit secrets as `OPENAI_API_KEY` to enable AI summaries.")
    else:
        with st.spinner("Generating narrative..."):
            lines = "\n".join([
                f"• {d['meta']['name']}: Revenue {d['meta']['rg']}%/yr → {fmt_currency(d['rev_proj'][-1])} by Yr{hz}. "
                f"Headcount {d['meta']['hg']}%/yr → {fmt_people(d['hc_proj'][-1])} people. "
                f"Inventory {d['meta']['ig']}%/yr → {fmt_currency(d['inv_proj'][-1])}."
                for d in fd
            ])
            prompt = (
                f"You are a concise business analyst. Four scenarios over {hz} years:\n{lines}\n\n"
                "Write a 4-sentence narrative: compare scale outcomes, identify which scenario has the best "
                "capital efficiency (revenue per employee), flag the biggest operational risk in the highest-growth "
                "case, and end with one concrete decision leadership should consider. Be direct and use actual numbers."
            )
            try:
                client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
                resp = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=350,
                )
                narrative = resp.choices[0].message.content
                st.session_state["narrative"] = narrative
                st.info(narrative)
            except Exception as e:
                st.error(f"OpenAI error: {e}")
