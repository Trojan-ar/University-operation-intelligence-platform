import os
import socket
from urllib.parse import urlencode, quote
import pandas as pd
import numpy as np
import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# UNIVERSITY OPERATIONS INTELLIGENCE
# Dedicated single-college prototype
# Source: supplied CollegeCourseList.csv
# ============================================================

st.set_page_config(
    page_title="UOI | Sardar Patel College",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "CollegeCourseList.csv")
COLLEGE = "Sardar Patel College, Chandrapur"
PAGES = [
    "HOME",
    "Executive Dashboard",
    "Academic Intelligence",
    "Course Catalog",
    "AI Recommendations",
    "Methodology",
]

# ---------------- SHAREABLE LINK HELPERS ----------------
def get_base_url() -> str:
    """Detect the current app base URL from request headers, with a safe fallback."""
    try:
        headers = st.context.headers
        host = headers.get("Host") or headers.get("X-Forwarded-Host")
        proto = headers.get("X-Forwarded-Proto", "http")
        if host:
            return f"{proto}://{host}".rstrip("/")
    except Exception:
        pass
    return "http://localhost:8501"


def get_lan_url(port: int = 8501) -> str:
    """Best-effort local network (Wi-Fi) URL for sharing with devices on the same network."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.2)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return f"http://{ip}:{port}"
    except Exception:
        return ""


def build_share_url(base_url: str, params: dict) -> str:
    clean_base = base_url.strip().rstrip("/")
    clean_params = {k: v for k, v in params.items() if v not in (None, "", "All")}
    if not clean_params:
        return clean_base
    return f"{clean_base}/?{urlencode(clean_params)}"


def render_copy_button(url: str, key: str = "copy_btn"):
    """Render a one-click Copy Viewable Link button using browser clipboard API."""
    safe_url = url.replace("\\", "\\\\").replace("'", "\\'").replace('"', '\\"')
    components.html(
        f"""
        <div style="display:flex;align-items:center;gap:8px;font-family:Inter,system-ui,sans-serif;">
          <button id="btn_{key}" onclick="copyShareUrl_{key}()" style="
            width:100%;
            padding:9px 14px;
            border-radius:10px;
            border:1px solid rgba(167,139,250,0.45);
            background:linear-gradient(135deg,#7c3aed,#2563eb);
            color:#ffffff;
            font-weight:700;
            font-size:13px;
            cursor:pointer;
            transition:opacity 0.2s ease;
          ">📋 Copy Viewable Link</button>
        </div>
        <script>
          function copyShareUrl_{key}() {{
            const text = "{safe_url}";
            const btn = document.getElementById("btn_{key}");
            const markCopied = () => {{
              btn.innerText = "✅ Link Copied!";
              btn.style.background = "linear-gradient(135deg,#059669,#10b981)";
              setTimeout(() => {{
                btn.innerText = "📋 Copy Viewable Link";
                btn.style.background = "linear-gradient(135deg,#7c3aed,#2563eb)";
              }}, 2200);
            }};
            if (navigator.clipboard && navigator.clipboard.writeText) {{
              navigator.clipboard.writeText(text).then(markCopied).catch(() => fallbackCopy_{key}(text, markCopied));
            }} else {{
              fallbackCopy_{key}(text, markCopied);
            }}
          }}
          function fallbackCopy_{key}(text, cb) {{
            const ta = document.createElement("textarea");
            ta.value = text;
            ta.style.position = "fixed";
            ta.style.opacity = "0";
            document.body.appendChild(ta);
            ta.focus();
            ta.select();
            try {{ document.execCommand("copy"); cb(); }} catch (e) {{}}
            document.body.removeChild(ta);
          }}
        </script>
        """,
        height=46,
    )


# ---------------- READ INITIAL QUERY PARAMS ----------------
qp = st.query_params
qp_page = qp.get("page", "HOME")
if qp_page not in PAGES:
    qp_page = "HOME"

qp_view = qp.get("view", "standard")
is_readonly = qp_view == "readonly"
qp_category = qp.get("category", "All")
qp_search = qp.get("search", "")
qp_level = qp.get("level", "All")

# ---------------- DATA ----------------
@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH, encoding="cp1252")
    df.columns = [str(c).strip() for c in df.columns]
    for c in df.columns:
        if df[c].dtype == "object":
            df[c] = df[c].fillna("Unknown").astype(str).str.strip()
    return df


if not os.path.exists(DATA_PATH):
    st.error(
        f"Dataset not found at `{DATA_PATH}`.\n\n"
        "Please place `CollegeCourseList.csv` inside the `data/` folder and reload the app."
    )
    st.stop()

df = load_data()
college_df = df[df["College Name"].eq(COLLEGE)].copy()

if college_df.empty:
    st.error(f"College '{COLLEGE}' was not found in the supplied dataset.")
    st.stop()

# ---------------- METRICS DERIVED ONLY FROM DATA ----------------
total_courses = len(college_df)
departments = college_df["Course Category"].nunique()
ug = int((college_df["Course Type"] == "Under Graduate Course").sum())
pg = int((college_df["Course Type"] == "Post Graduate Course").sum())
professional = int((college_df["Is Professional"] == "Professional Course").sum())
professional_rate = professional / total_courses * 100
avg_duration = college_df["Course Duration (In months)"].mean()
university = college_df["University"].mode().iloc[0]
district = college_df["District"].mode().iloc[0]
taluka = college_df["Taluka"].mode().iloc[0]

# ---------------- CUSTOM UI ----------------
readonly_css = """
[data-testid="stSidebar"], [data-testid="collapsedControl"] {
    display: none !important;
}
""" if is_readonly else ""

st.markdown(f"""
<style>
{readonly_css}
/* Base */
.stApp {{
    background:
      radial-gradient(circle at 85% 5%, rgba(91,33,182,.22), transparent 28%),
      radial-gradient(circle at 10% 90%, rgba(37,99,235,.15), transparent 30%),
      #050914;
    color: #f8fafc;
}}
[data-testid="stHeader"] {{
    background: rgba(5,9,20,.85);
}}
.block-container {{
    padding: 1.15rem 2rem 2.5rem 2rem;
    max-width: 1600px;
}}
[data-testid="stSidebar"] {{
    background:
      radial-gradient(circle at 20% 85%, rgba(124,58,237,.22), transparent 28%),
      linear-gradient(180deg,#080d21 0%,#0b1230 55%,#090d1e 100%);
    border-right: 1px solid rgba(129,140,248,.18);
}}
[data-testid="stSidebar"] * {{
    color: #e5e7eb;
}}
[data-testid="stSidebar"] .stRadio label {{
    padding: 7px 9px;
    border-radius: 9px;
}}
h1,h2,h3,h4,p,span,label,div {{
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}}
.hero-title {{
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -.7px;
    margin: 0;
}}
.hero-sub {{
    color: #a5b4fc;
    font-size: 13px;
    margin-top: 5px;
}}
.topbar {{
    display:flex;
    justify-content:space-between;
    align-items:center;
    padding: 2px 4px 14px 4px;
    border-bottom: 1px solid rgba(148,163,184,.12);
    margin-bottom: 18px;
}}
.profile {{
    display:flex;
    gap:10px;
    align-items:center;
    color:#cbd5e1;
    font-size:13px;
}}
.avatar {{
    width:34px;height:34px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;
    background:linear-gradient(135deg,#7c3aed,#2563eb);
    color:white;font-weight:800;
}}
.shared-banner {{
    display:flex;
    justify-content:space-between;
    align-items:center;
    flex-wrap:wrap;
    gap:10px;
    padding:10px 16px;
    margin-bottom:14px;
    border-radius:12px;
    background:linear-gradient(90deg,rgba(124,58,237,.22),rgba(37,99,235,.18));
    border:1px solid rgba(167,139,250,.38);
    font-size:13px;
    color:#e2e8f0;
}}
.shared-banner a {{
    color:#93c5fd;
    font-weight:700;
    text-decoration:none;
}}
.college-hero {{
    position:relative;
    overflow:hidden;
    border:1px solid rgba(99,102,241,.42);
    border-radius:20px;
    padding:24px 26px;
    background:
      linear-gradient(105deg,rgba(15,23,42,.96) 0%,rgba(17,24,65,.94) 52%,rgba(30,27,75,.78) 100%),
      radial-gradient(circle at 92% 30%,rgba(124,58,237,.42),transparent 25%);
    box-shadow: 0 18px 55px rgba(0,0,0,.25);
}}
.college-hero:after {{
    content:"";
    position:absolute;
    width:260px;height:260px;
    right:-90px;top:-110px;
    background:radial-gradient(circle,rgba(124,58,237,.5),transparent 65%);
}}
.college-name {{ font-size:25px;font-weight:800;color:#fff;margin:8px 0;max-width:850px; }}
.meta {{ color:#cbd5e1;font-size:13px;margin:4px 0 12px; }}
.pill {{
    display:inline-block;
    padding:5px 11px;
    margin-right:7px;
    border-radius:999px;
    font-size:11px;
    font-weight:700;
    background:rgba(124,58,237,.22);
    border:1px solid rgba(167,139,250,.35);
    color:#ddd6fe;
}}
.pill.blue {{background:rgba(14,165,233,.16);color:#bae6fd;border-color:rgba(56,189,248,.35);}}
.pill.green {{background:rgba(16,185,129,.14);color:#a7f3d0;border-color:rgba(52,211,153,.3);}}
.emblem {{
    width:80px;height:80px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;
    background:linear-gradient(145deg,#f8fafc,#cbd5e1);
    color:#111827;font-size:35px;
    box-shadow:0 8px 25px rgba(0,0,0,.3);
    border:4px solid rgba(255,255,255,.75);
}}
.hero-grid {{display:grid;grid-template-columns:100px 1fr;gap:20px;align-items:center;position:relative;z-index:2;}}
.kpi {{
    border-radius:16px;
    padding:17px 18px;
    min-height:120px;
    border:1px solid rgba(148,163,184,.18);
    box-shadow:0 10px 30px rgba(0,0,0,.2);
    position:relative;
    overflow:hidden;
}}
.kpi:after {{content:"";position:absolute;right:-35px;bottom:-55px;width:130px;height:130px;border-radius:50%;background:rgba(255,255,255,.06);}}
.kpi-purple {{background:linear-gradient(145deg,#1a123c,#251553);}}
.kpi-blue {{background:linear-gradient(145deg,#0c1b3c,#0b2a5a);}}
.kpi-teal {{background:linear-gradient(145deg,#062e32,#073d42);}}
.kpi-orange {{background:linear-gradient(145deg,#3a1f0b,#4b280c);}}
.kpi-gold {{background:linear-gradient(145deg,#322b0c,#443b10);}}
.kpi-label {{font-size:12px;color:#cbd5e1;}}
.kpi-value {{font-size:29px;font-weight:850;color:#fff;margin:7px 0 2px;}}
.kpi-sub {{font-size:11px;color:#94a3b8;}}
.icon-circle {{font-size:24px;float:right;opacity:.9;}}
.section-title {{font-size:19px;font-weight:800;color:#f8fafc;margin:22px 0 10px;}}
.panel {{
    background:linear-gradient(145deg,rgba(11,18,48,.96),rgba(7,12,30,.96));
    border:1px solid rgba(99,102,241,.23);
    border-radius:16px;
    padding:15px 17px;
    box-shadow:0 12px 32px rgba(0,0,0,.2);
}}
.panel-title {{font-size:16px;font-weight:750;color:#f8fafc;margin-bottom:2px;}}
.panel-sub {{font-size:11px;color:#64748b;margin-bottom:8px;}}
.insight {{
    border:1px solid rgba(99,102,241,.20);
    border-radius:12px;
    background:rgba(15,23,42,.65);
    padding:13px 14px;
    margin:8px 0;
}}
.insight strong {{color:#fff;}}
.insight span {{color:#94a3b8;font-size:12px;}}
.rec-high {{border-left:4px solid #f43f5e;}}
.rec-med {{border-left:4px solid #f59e0b;}}
.rec-info {{border-left:4px solid #38bdf8;}}
.home-card {{
    background:linear-gradient(145deg,rgba(30,41,59,.88),rgba(15,23,42,.94));
    border:1px solid rgba(148,163,184,.15);
    border-radius:16px;
    padding:18px;
    height:100%;
}}
.home-icon {{font-size:28px;}}
.home-value {{font-size:23px;font-weight:800;color:#fff;margin-top:8px;}}
.home-label {{font-size:12px;color:#94a3b8;}}
.course-card {{
    background:linear-gradient(145deg,rgba(17,24,39,.95),rgba(23,28,60,.95));
    border:1px solid rgba(99,102,241,.18);
    border-radius:14px;
    padding:14px;
    margin-bottom:10px;
}}
.course-name {{font-weight:700;color:#f8fafc;font-size:14px;}}
.course-meta {{color:#94a3b8;font-size:11px;margin-top:6px;}}
.tag {{padding:3px 7px;border-radius:6px;background:rgba(59,130,246,.13);color:#93c5fd;font-size:10px;margin-right:5px;}}
.share-quick-links {{
    display:flex;
    gap:8px;
    margin-top:8px;
}}
.share-quick-links a {{
    flex:1;
    text-align:center;
    padding:7px 10px;
    border-radius:8px;
    font-size:12px;
    font-weight:600;
    text-decoration:none;
    color:#e2e8f0;
    background:rgba(30,41,59,.9);
    border:1px solid rgba(148,163,184,.25);
}}
.share-quick-links a:hover {{
    border-color:rgba(167,139,250,.6);
    color:#ffffff;
}}
.footer {{color:#64748b;text-align:center;font-size:11px;margin-top:24px;padding:15px;}}
</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
if not is_readonly:
    with st.sidebar:
        st.markdown("### 🎓 UOI Platform")
        st.caption("University Operations Intelligence")
        st.markdown("---")

        page = st.radio(
            "Navigation",
            PAGES,
            index=PAGES.index(qp_page)
        )

        st.markdown("---")
        st.markdown("**COLLEGE PROFILE**")
        st.markdown(f"📍 {district}")
        st.markdown(f"🏛️ {university}")
        st.markdown(f"🎓 {total_courses} course records")

        st.markdown("---")
        st.caption("Dedicated prototype")
        st.caption("Sardar Patel College, Chandrapur")
else:
    page = qp_page

# Keep active page synced in URL query parameters
active_params = {"page": page}
if is_readonly:
    active_params["view"] = "readonly"

# ---------------- SHARED VIEW-ONLY BANNER ----------------
if is_readonly:
    full_mode_url = build_share_url(get_base_url(), {"page": page})
    st.markdown(f"""
    <div class="shared-banner">
      <div>👁️ <b>Shared Viewable Mode</b> · Viewing <b>{page}</b> for {COLLEGE}</div>
      <div><a href="{full_mode_url}" target="_self">🔓 Open Full Interactive Mode</a></div>
    </div>
    """, unsafe_allow_html=True)

# ---------------- TOP BAR WITH SHARE BUTTON ----------------
top_left, top_right = st.columns([4.2, 1.3], vertical_alignment="center")
with top_left:
    st.markdown("""
    <div style="padding: 2px 4px 10px 4px;">
      <div class="hero-title">University Operations Intelligence Platform</div>
      <div class="hero-sub">Smart Insights. Better Decisions. Stronger Institution.</div>
    </div>
    """, unsafe_allow_html=True)

with top_right:
    share_popover_placeholder = st.empty()

st.markdown('<div style="border-bottom: 1px solid rgba(148,163,184,.12); margin-bottom: 18px;"></div>', unsafe_allow_html=True)

# ---------------- COLLEGE HERO ----------------
st.markdown(f"""
<div class="college-hero">
  <div class="hero-grid">
    <div class="emblem">🏛️</div>
    <div>
      <div class="pill">FEATURED COLLEGE</div>
      <div class="college-name">{COLLEGE}</div>
      <div class="meta">📍 {taluka}, {district} &nbsp;&nbsp; | &nbsp;&nbsp; 🏛️ Affiliated to {university}</div>
      <span class="pill">Arts & Science</span>
      <span class="pill blue">UG + PG</span>
      <span class="pill green">Aided Institution</span>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ---------------- KPI ROW ----------------
kpis = [
    ("kpi-purple","📚","Total Courses",f"{total_courses}","Listed programs"),
    ("kpi-blue","🏛️","Academic Areas",f"{departments}","Course categories"),
    ("kpi-teal","🎓","UG Programs",f"{ug}","Undergraduate records"),
    ("kpi-orange","🎯","PG Programs",f"{pg}","Postgraduate records"),
    ("kpi-gold","⭐","Professional Rate",f"{professional_rate:.1f}%","Derived from dataset"),
]
cols = st.columns(5)
for col,(cls,icon,label,value,sub) in zip(cols,kpis):
    with col:
        st.markdown(f"""
        <div class="kpi {cls}">
          <div class="icon-circle">{icon}</div>
          <div class="kpi-label">{label}</div>
          <div class="kpi-value">{value}</div>
          <div class="kpi-sub">{sub}</div>
        </div>
        """, unsafe_allow_html=True)

# Track page-specific filter params so the shareable link captures the exact view
page_filter_params = {}

# ---------------- HOME ----------------
if page == "HOME":
    st.markdown('<div class="section-title">🏠 College Home</div>', unsafe_allow_html=True)

    a,b,c,d = st.columns(4)
    home_cards = [
        ("🧭","Location",f"{taluka}, {district}"),
        ("🏛️","University",university),
        ("🏫","College Type",college_df["College Type"].mode().iloc[0]),
        ("⏱️","Average Duration",f"{avg_duration:.0f} months"),
    ]
    for col,(ic,lab,val) in zip([a,b,c,d],home_cards):
        with col:
            st.markdown(f"""
            <div class="home-card">
              <div class="home-icon">{ic}</div>
              <div class="home-value">{val}</div>
              <div class="home-label">{lab}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">📌 College Intelligence Snapshot</div>', unsafe_allow_html=True)
    left,right = st.columns([1.2,1])

    with left:
        st.markdown('<div class="panel"><div class="panel-title">Academic Profile</div><div class="panel-sub">Derived from the supplied college course records</div>', unsafe_allow_html=True)
        cat = college_df["Course Category"].value_counts().reset_index()
        cat.columns = ["Category","Courses"]
        fig = px.bar(cat, x="Courses", y="Category", orientation="h", template="plotly_dark",
                     text="Courses")
        fig.update_layout(height=360, margin=dict(l=5,r=5,t=10,b=10),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#cbd5e1", yaxis=dict(categoryorder="total ascending"))
        fig.update_traces(marker_color="#7c3aed", textposition="outside")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel"><div class="panel-title">Quick Insights</div><div class="panel-sub">What the current data tells us</div>', unsafe_allow_html=True)
        top_cat = cat.iloc[0]
        st.markdown(f'<div class="insight"><strong>📊 Largest academic area</strong><br><span>{top_cat["Category"]} — {int(top_cat["Courses"])} records</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="insight"><strong>🎓 Program level</strong><br><span>{ug} UG records and {pg} PG records</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="insight"><strong>⏱️ Typical duration</strong><br><span>Average listed course duration is {avg_duration:.0f} months</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="insight"><strong>🏛️ Affiliation</strong><br><span>{university}</span></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">🚀 What this prototype demonstrates</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="panel">
      <div class="insight"><strong>1. Single-college intelligence</strong><br><span>The platform is dedicated to one institution instead of showing statewide data.</span></div>
      <div class="insight"><strong>2. Academic data integration</strong><br><span>The supplied course records are transformed into KPIs, charts and searchable operational views.</span></div>
      <div class="insight"><strong>3. Ready for operations data</strong><br><span>Attendance, timetable, transport, hostel, library, faculty and placement datasets can be connected in the next phase.</span></div>
    </div>
    """, unsafe_allow_html=True)

# ---------------- EXECUTIVE DASHBOARD ----------------
elif page == "Executive Dashboard":
    st.markdown('<div class="section-title">📊 Executive Dashboard</div>', unsafe_allow_html=True)
    c1,c2,c3 = st.columns([1.1,1.1,1])
    with c1:
        st.markdown('<div class="panel"><div class="panel-title">Course Category Distribution</div><div class="panel-sub">Number of listed programs by category</div>', unsafe_allow_html=True)
        x = college_df["Course Category"].value_counts().reset_index()
        x.columns = ["Category","Courses"]
        fig = px.pie(x, names="Category", values="Courses", hole=.58, template="plotly_dark")
        fig.update_layout(height=380, margin=dict(l=5,r=5,t=5,b=5),
                          paper_bgcolor="rgba(0,0,0,0)", font_color="#cbd5e1",
                          legend=dict(orientation="h", y=-.1))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="panel"><div class="panel-title">Course Level Distribution</div><div class="panel-sub">UG vs PG program mix</div>', unsafe_allow_html=True)
        x = college_df["Course Type"].value_counts().reset_index()
        x.columns = ["Level","Courses"]
        fig = px.pie(x, names="Level", values="Courses", hole=.58, template="plotly_dark")
        fig.update_layout(height=380, margin=dict(l=5,r=5,t=5,b=5),
                          paper_bgcolor="rgba(0,0,0,0)", font_color="#cbd5e1",
                          legend=dict(orientation="h", y=-.1))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="panel"><div class="panel-title">Category Strength</div><div class="panel-sub">Relative concentration</div>', unsafe_allow_html=True)
        x = college_df["Course Category"].value_counts().head(6).reset_index()
        x.columns = ["Category","Courses"]
        maxv = max(x["Courses"])
        for _,r in x.iterrows():
            width = int(r["Courses"]/maxv*100)
            st.markdown(f"""
            <div style="margin:14px 0">
              <div style="display:flex;justify-content:space-between;color:#e2e8f0;font-size:12px">
                <span>{r['Category']}</span><b>{int(r['Courses'])}</b>
              </div>
              <div style="height:7px;background:#1e293b;border-radius:8px;margin-top:6px">
                <div style="height:7px;width:{width}%;background:linear-gradient(90deg,#7c3aed,#38bdf8);border-radius:8px"></div>
              </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">📈 Program Duration & Professional Mix</div>', unsafe_allow_html=True)
    a,b = st.columns(2)
    with a:
        dur = college_df["Course Duration (In months)"].value_counts().sort_index().reset_index()
        dur.columns = ["Duration","Courses"]
        fig = px.bar(dur, x="Duration", y="Courses", template="plotly_dark")
        fig.update_layout(height=350, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#cbd5e1", margin=dict(l=5,r=5,t=15,b=5))
        fig.update_traces(marker_color="#2563eb")
        st.plotly_chart(fig, use_container_width=True)
    with b:
        pro = college_df["Is Professional"].value_counts().reset_index()
        pro.columns = ["Type","Courses"]
        fig = px.bar(pro, x="Type", y="Courses", template="plotly_dark", text="Courses")
        fig.update_layout(height=350, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#cbd5e1", margin=dict(l=5,r=5,t=15,b=5))
        fig.update_traces(marker_color=["#10b981" if t=="Professional Course" else "#7c3aed" for t in pro["Type"]])
        st.plotly_chart(fig, use_container_width=True)

# ---------------- ACADEMIC INTELLIGENCE ----------------
elif page == "Academic Intelligence":
    st.markdown('<div class="section-title">🎓 Academic Intelligence</div>', unsafe_allow_html=True)
    cat_options = ["All"] + sorted(college_df["Course Category"].unique().tolist())
    cat_index = cat_options.index(qp_category) if qp_category in cat_options else 0
    category = st.selectbox("Filter academic area", cat_options, index=cat_index)
    if category != "All":
        page_filter_params["category"] = category

    x = college_df.copy()
    if category != "All":
        x = x[x["Course Category"] == category]

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Filtered Programs", len(x))
    c2.metric("UG", int((x["Course Type"]=="Under Graduate Course").sum()))
    c3.metric("PG", int((x["Course Type"]=="Post Graduate Course").sum()))
    c4.metric("Avg Duration", f"{x['Course Duration (In months)'].mean():.0f} mo")

    l,r = st.columns([1.15,1])
    with l:
        st.markdown('<div class="panel"><div class="panel-title">Academic Areas</div><div class="panel-sub">Current college course structure</div>', unsafe_allow_html=True)
        q = x["Course Category"].value_counts().reset_index()
        q.columns = ["Category","Courses"]
        fig = px.bar(q, x="Courses", y="Category", orientation="h", template="plotly_dark", text="Courses")
        fig.update_layout(height=450, margin=dict(l=5,r=5,t=10,b=5),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#cbd5e1", yaxis=dict(categoryorder="total ascending"))
        fig.update_traces(marker_color="#8b5cf6", textposition="outside")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with r:
        st.markdown('<div class="panel"><div class="panel-title">UG / PG Comparison</div><div class="panel-sub">Program-level distribution</div>', unsafe_allow_html=True)
        q = x["Course Type"].value_counts().reset_index()
        q.columns = ["Level","Courses"]
        fig = px.pie(q, names="Level", values="Courses", hole=.55, template="plotly_dark")
        fig.update_layout(height=450, margin=dict(l=5,r=5,t=10,b=5),
                          paper_bgcolor="rgba(0,0,0,0)", font_color="#cbd5e1")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ---------------- COURSE CATALOG ----------------
elif page == "Course Catalog":
    st.markdown('<div class="section-title">📚 Course Catalog</div>', unsafe_allow_html=True)
    search = st.text_input("🔎 Search course", value=qp_search, placeholder="e.g. Computer Science, M.A., B.Sc...")
    level_options = ["All"] + sorted(college_df["Course Type"].unique().tolist())
    level_index = level_options.index(qp_level) if qp_level in level_options else 0
    level = st.selectbox("Course level", level_options, index=level_index)

    if search:
        page_filter_params["search"] = search
    if level != "All":
        page_filter_params["level"] = level

    x = college_df.copy()
    if search:
        x = x[x["Course Name"].str.contains(search, case=False, na=False)]
    if level != "All":
        x = x[x["Course Type"] == level]

    st.markdown(f'<div class="panel"><div class="panel-title">{len(x)} matching course records</div><div class="panel-sub">Search and filter the institution-level academic catalog</div>', unsafe_allow_html=True)
    for _,r in x.head(60).iterrows():
        st.markdown(f"""
        <div class="course-card">
          <div class="course-name">{r['Course Name']}</div>
          <div class="course-meta">
            <span class="tag">{r['Course Category']}</span>
            <span class="tag">{r['Course Type']}</span>
            <span class="tag">{r['Course Duration (In months)']} months</span>
            <span class="tag">{r['Is Professional']}</span>
          </div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- RECOMMENDATIONS ----------------
elif page == "AI Recommendations":
    st.markdown('<div class="section-title">🤖 AI Recommendation Engine</div>', unsafe_allow_html=True)
    st.warning("Prototype mode: the supplied dataset contains course records only. Therefore recommendations below are academic-data recommendations, not claims about real attendance, transport, hostel or placement conditions.")

    top_cat = college_df["Course Category"].value_counts().idxmax()
    top_cat_n = int(college_df["Course Category"].value_counts().max())
    recs = [
        ("rec-high","HIGH PRIORITY","Academic capacity focus",f"{top_cat} is the largest academic area with {top_cat_n} course records. Prioritize this area when adding timetable, faculty workload and classroom datasets."),
        ("rec-med","MEDIUM PRIORITY","Operational data integration",f"Connect attendance + timetable data next. This will allow the proposed platform to move from academic reporting toward classroom utilization prediction."),
        ("rec-med","MEDIUM PRIORITY","Faculty workload model",f"Use the {total_courses} listed programs as the initial academic demand base when building a faculty-allocation model."),
        ("rec-info","NEXT PHASE","Transport intelligence", "Add bus-route and peak-hour demand records to activate the extra-bus recommendation described in the project proposal."),
        ("rec-info","NEXT PHASE","Placement intelligence", "Add student skill, training and placement records to calculate placement-readiness indicators.")
    ]
    for cls,priority,title,text in recs:
        st.markdown(f"""
        <div class="insight {cls}">
          <strong>{priority} · {title}</strong><br>
          <span>{text}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">🔄 Decision-support pipeline</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="panel">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
        <div class="pill">DATA</div><b>→</b>
        <div class="pill blue">CLEAN</div><b>→</b>
        <div class="pill">PREDICT</div><b>→</b>
        <div class="pill green">RECOMMEND</div><b>→</b>
        <div class="pill blue">ACT</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ---------------- METHODOLOGY ----------------
elif page == "Methodology":
    st.markdown('<div class="section-title">⚙️ Methodology</div>', unsafe_allow_html=True)
    steps = [
        ("01","Data Collection","Attendance, timetables, library, hostel, transport, faculty and placement data."),
        ("02","Preprocessing","Clean, normalize and integrate data into a central database."),
        ("03","Predictive Modeling","Regression, time-series and classification models for demand forecasting."),
        ("04","Recommendation Engine","Generate actionable suggestions such as room reassignment, extra buses, faculty allocation and student intervention."),
        ("05","Dashboard","Visual interface for monitoring and decision support.")
    ]
    for n,t,d in steps:
        st.markdown(f"""
        <div class="panel" style="margin-bottom:10px;">
          <span class="pill">{n}</span>
          <b style="font-size:16px;color:#fff">{t}</b>
          <div style="color:#94a3b8;font-size:12px;margin-top:8px">{d}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">🌐 Future Scope</div>', unsafe_allow_html=True)
    fs = [
        "IoT sensors for real-time occupancy tracking",
        "Mobile app for on-the-go access",
        "Advanced AI for improved prediction accuracy",
        "Multi-campus scaling",
        "Energy optimization based on usage patterns",
        "Automated SMS/email alerts",
        "ERP integration for seamless data flow"
    ]
    cols = st.columns(2)
    for i,item in enumerate(fs):
        with cols[i%2]:
            st.markdown(f'<div class="insight"><strong>✦</strong> {item}</div>', unsafe_allow_html=True)

# ---------------- SYNC BROWSER URL & RENDER SHARE POPOVER ----------------
synced_params = {**active_params, **page_filter_params}
if dict(st.query_params) != synced_params:
    st.query_params.clear()
    for k, v in synced_params.items():
        st.query_params[k] = v

with share_popover_placeholder.container():
    with st.popover("🔗 Share Link", use_container_width=True):
        st.markdown("#### 🔗 Share Viewable Link")
        st.caption("Generate a direct link to this dashboard view.")

        detected_base = get_base_url()
        lan_base = get_lan_url()

        url_mode_options = [f"Current URL ({detected_base})"]
        if lan_base and lan_base != detected_base:
            url_mode_options.append(f"Same Wi-Fi / LAN ({lan_base})")
        url_mode_options.append("Custom / Deployed URL")

        url_choice = st.selectbox("Link host", url_mode_options, key="share_host_choice")
        if url_choice.startswith("Current URL"):
            chosen_base = detected_base
        elif url_choice.startswith("Same Wi-Fi"):
            chosen_base = lan_base
        else:
            chosen_base = st.text_input(
                "Enter deployed URL",
                value=detected_base,
                placeholder="https://your-app.streamlit.app",
                key="share_custom_base"
            )

        share_readonly = st.toggle(
            "View-only presentation mode",
            value=True,
            help="Hides the sidebar for recipients so they see a clean viewable report.",
            key="share_readonly_toggle"
        )
        include_filters = st.toggle(
            "Include current page & filters",
            value=True,
            help="Opens the exact page and filters you are currently viewing.",
            key="share_filters_toggle"
        )

        link_params = {}
        if include_filters:
            link_params["page"] = page
            link_params.update(page_filter_params)
        if share_readonly:
            link_params["view"] = "readonly"

        shareable_url = build_share_url(chosen_base or detected_base, link_params)

        st.code(shareable_url, language=None)
        render_copy_button(shareable_url, key="topbar")

        wa_text = quote(f"View UOI Dashboard ({page}) — {COLLEGE}: {shareable_url}")
        mail_subject = quote(f"UOI Dashboard — {COLLEGE} ({page})")
        mail_body = quote(f"Hi,\n\nHere is the viewable link to the University Operations Intelligence dashboard ({page}):\n{shareable_url}\n")
        st.markdown(
            f"""
            <div class="share-quick-links">
              <a href="https://wa.me/?text={wa_text}" target="_blank">💬 WhatsApp</a>
              <a href="mailto:?subject={mail_subject}&body={mail_body}">✉️ Email</a>
              <a href="{shareable_url}" target="_blank">↗️ Preview</a>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if "localhost" in shareable_url or "127.0.0.1" in shareable_url:
            st.caption(
                "Tip: `localhost` only opens on your computer. Select **Same Wi-Fi / LAN** to share on the same network, "
                "or deploy to **Streamlit Community Cloud** for a public link anyone can view."
            )

st.markdown('<div class="footer">UOI Platform · Single-college academic intelligence prototype · Sardar Patel College, Chandrapur</div>', unsafe_allow_html=True)
