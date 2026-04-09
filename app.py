# =============================================================================
# app.py — Main entry point for the Student Attendance & Engagement Tracker
#
# Run with:
#   streamlit run app.py
#
# Dependencies:
#   pip install streamlit pandas plotly
# =============================================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date

# ── Local modules ─────────────────────────────────────────────────────────────
from database import initialize_database, get_all_students, get_all_attendance, get_all_engagement
from database import add_attendance, add_engagement
from database import get_attendance_for_student, get_attendance_summary
from database import get_engagement_for_student, get_engagement_trend
from auth     import login_user, signup_user, is_logged_in, get_current_user, logout
from utils    import SUBJECTS, ENGAGEMENT_FLAGS, STATUS_OPTIONS, today_str
from utils    import attendance_csv, engagement_csv, attendance_color

# ── App-wide configuration ────────────────────────────────────────────────────
st.set_page_config(
    page_title  = "AttendIQ — Student Tracker",
    page_icon   = "🎓",
    layout      = "wide",
    initial_sidebar_state = "expanded",
)

# ── Initialize DB on first run ────────────────────────────────────────────────
initialize_database()

# ─────────────────────────────────────────────────────────────────────────────
#  GLOBAL CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Base & font ── */
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Sora', sans-serif;
    color: #ffffff !important;
}

/* ── Page background ── */
.stApp {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #0f172a 100%);
    color: #ffffff !important;
}

/* ── Force all text white ── */
p, span, label, div, h1, h2, h3, h4, h5, h6,
.stMarkdown, .stText, [data-testid="stMarkdownContainer"],
[data-testid="metric-container"], .stSelectbox label,
.stTextInput label, .stDateInput label, .stTextArea label,
.stRadio label, .stCheckbox label, [data-testid="stMetricLabel"],
[data-testid="stMetricValue"], [data-testid="stMetricDelta"] {
    color: #ffffff !important;
}

/* ── Dataframe text ── */
.stDataFrame, .dataframe, [data-testid="stDataFrame"] {
    color: #ffffff !important;
}

/* ── Input fields ── */
.stTextInput input, .stSelectbox select, .stTextArea textarea {
    color: #ffffff !important;
    background-color: #1e293b !important;
    border: 1px solid #475569 !important;
}

/* ── Tab text ── */
[data-testid="stTab"] button, button[role="tab"] {
    color: #ffffff !important;
}

/* ── Caption text ── */
.stCaption, small {
    color: #cbd5e1 !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #1e293b;
    border-right: 1px solid #334155;
}

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 16px 20px;
}

/* ── Tabs ── */
[data-testid="stTab"] {
    font-family: 'Sora', sans-serif;
    font-weight: 600;
}

/* ── Buttons ── */
.stButton > button {
    font-family: 'Sora', sans-serif !important;
    font-weight: 600;
    border-radius: 8px;
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: white;
    border: none;
    padding: 0.5rem 1.5rem;
    transition: opacity 0.2s;
}
.stButton > button:hover { opacity: 0.85; }

/* ── Status badge ── */
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}
.badge-present { background:#14532d; color:#4ade80; }
.badge-absent  { background:#450a0a; color:#f87171; }
.badge-flag    { background:#1e1b4b; color:#a5b4fc; }

/* ── Section header ── */
.section-header {
    font-size: 1.4rem;
    font-weight: 700;
    color: #a5b4fc;
    margin-bottom: 0.5rem;
    letter-spacing: -0.02em;
}

/* ── Login card ── */
.login-card {
    max-width: 420px;
    margin: 0 auto;
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 20px;
    padding: 2.5rem;
    box-shadow: 0 25px 50px rgba(0,0,0,0.5);
}

/* ── Dropdown / Selectbox selected value ── */
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
div[data-baseweb="select"] input {
    color: #000000 !important;
    background-color: #ffffff !important;
}

/* ── Dropdown options list ── */
div[data-baseweb="popover"] *,
div[data-baseweb="menu"] *,
ul[role="listbox"] *,
li[role="option"] {
    color: #000000 !important;
    background-color: #ffffff !important;
}

/* ── Date input ── */
div[data-baseweb="input"] input,
.stDateInput input {
    color: #000000 !important;
    background-color: #ffffff !important;
}

/* ── Text input ── */
.stTextInput input {
    color: #000000 !important;
    background-color: #ffffff !important;
}

/* ── Text area ── */
.stTextArea textarea {
    color: #000000 !important;
    background-color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  AUTH SCREENS  (shown when not logged in)
# ─────────────────────────────────────────────────────────────────────────────

def render_auth():
    """Render the Login / Signup screen."""

    # Hero header
    st.markdown("""
    <div style='text-align:center; padding: 2rem 0 1rem;'>
        <div style='font-size:3.5rem'>🎓</div>
        <h1 style='font-size:2.6rem; font-weight:700; color:#a5b4fc; margin:0;'>AttendIQ</h1>
        <p style='color:#94a3b8; font-size:1.05rem; margin-top:0.3rem;'>
            Student Attendance &amp; Engagement Tracker
        </p>
    </div>
    """, unsafe_allow_html=True)

    col = st.columns([1, 1.4, 1])[1]  # centre column

    with col:
        tab_login, tab_signup = st.tabs(["🔐  Log In", "📝  Sign Up"])

        # ── Login ────────────────────────────────────────────────────────────
        with tab_login:
            st.write("")
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="your_username")
                password = st.text_input("Password", type="password", placeholder="••••••••")
                submitted = st.form_submit_button("Log In", use_container_width=True)

            if submitted:
                user = login_user(username, password)
                if user:
                    st.session_state["logged_in"]    = True
                    st.session_state["current_user"] = user
                    st.success(f"Welcome back, **{user['full_name']}**! 🎉")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

        # ── Signup ───────────────────────────────────────────────────────────
        with tab_signup:
            st.write("")
            with st.form("signup_form"):
                full_name = st.text_input("Full Name",  placeholder="Ada Lovelace")
                username  = st.text_input("Username",   placeholder="ada_lovelace")
                role      = st.selectbox("Role",        ["student", "faculty"])
                password  = st.text_input("Password",  type="password", placeholder="Min. 6 chars")
                confirm   = st.text_input("Confirm",    type="password", placeholder="Repeat password")
                submitted = st.form_submit_button("Create Account", use_container_width=True)

            if submitted:
                if password != confirm:
                    st.error("Passwords do not match.")
                else:
                    ok, msg = signup_user(username, password, role, full_name)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)


# ─────────────────────────────────────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────

def render_sidebar(user: dict) -> str:
    """Render sidebar navigation. Returns the selected page name."""
    with st.sidebar:
        st.markdown(f"""
        <div style='padding:1rem 0; border-bottom:1px solid #334155; margin-bottom:1rem;'>
            <div style='font-size:1.8rem; text-align:center;'>🎓</div>
            <div style='text-align:center; font-weight:700; font-size:1.15rem; color:#a5b4fc;'>
                AttendIQ
            </div>
            <div style='text-align:center; color:#64748b; font-size:0.8rem;'>
                Attendance & Engagement
            </div>
        </div>
        <div style='background:#0f172a; border-radius:10px; padding:10px 14px; margin-bottom:1.2rem;'>
            <div style='color:#94a3b8; font-size:0.75rem; text-transform:uppercase; letter-spacing:0.08em;'>
                Logged in as
            </div>
            <div style='font-weight:600; color:#e2e8f0;'>{user['full_name']}</div>
            <div style='color:#6366f1; font-size:0.8rem; font-family:"JetBrains Mono",monospace;'>
                {user['role'].capitalize()}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Navigation options differ by role
        if user["role"] == "faculty":
            pages = {
                "📊 Dashboard":       "Dashboard",
                "✅ Mark Attendance": "Mark Attendance",
                "🚩 Log Engagement":  "Log Engagement",
                "📋 All Records":     "All Records",
                "📥 Export Data":     "Export Data",
            }
        else:
            pages = {
                "📊 My Dashboard":   "Dashboard",
                "📋 My Records":     "My Records",
                "📥 Export My Data": "Export Data",
            }

        selected = st.radio("Navigation", list(pages.keys()), label_visibility="collapsed")

        st.write("")
        if st.button("🚪 Log Out", use_container_width=True):
            logout()
            st.rerun()

    return pages[selected]


# ─────────────────────────────────────────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────

def render_dashboard(user: dict):
    st.markdown('<div class="section-header">📊 Dashboard</div>', unsafe_allow_html=True)

    if user["role"] == "faculty":
        _faculty_dashboard()
    else:
        _student_dashboard(user)


def _student_dashboard(user: dict):
    """Personal dashboard for a student."""
    sid     = user["id"]
    summary = get_attendance_summary(sid)
    records = get_attendance_for_student(sid)
    eng     = get_engagement_for_student(sid)
    trend   = get_engagement_trend(sid)

    # ── Top KPIs ─────────────────────────────────────────────────────────────
    total_classes  = sum(s["total"]   for s in summary)
    total_present  = sum(s["present"] for s in summary)
    overall_pct    = round((total_present / total_classes) * 100, 1) if total_classes else 0
    total_flags    = len(eng)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Classes",    total_classes)
    k2.metric("Classes Attended", total_present)
    k3.metric("Overall Attendance", f"{overall_pct}%",
              delta="✅ Good" if overall_pct >= 75 else "⚠️ Low",
              delta_color="normal" if overall_pct >= 75 else "inverse")
    k4.metric("Engagement Flags", total_flags)

    st.divider()

    # ── Attendance per subject – bar chart ────────────────────────────────────
    if summary:
        col1, col2 = st.columns([1.6, 1])

        with col1:
            st.subheader("Attendance % by Subject")
            df_sum = pd.DataFrame(summary)
            colors = [attendance_color(p) for p in df_sum["percentage"]]
            fig = go.Figure(go.Bar(
                x            = df_sum["subject"],
                y            = df_sum["percentage"],
                marker_color = colors,
                text         = df_sum["percentage"].astype(str) + "%",
                textposition = "outside",
            ))
            fig.update_layout(
                paper_bgcolor = "rgba(0,0,0,0)",
                plot_bgcolor  = "rgba(0,0,0,0)",
                font          = dict(color="#e2e8f0"),
                yaxis         = dict(range=[0, 110], gridcolor="#334155"),
                xaxis         = dict(gridcolor="#334155"),
                margin        = dict(t=20, b=60),
                height        = 340,
            )
            fig.add_hline(y=75, line_dash="dot", line_color="#f59e0b",
                          annotation_text="75% threshold")
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("Present vs Absent")
            total_absent = total_classes - total_present
            fig2 = go.Figure(go.Pie(
                labels       = ["Present", "Absent"],
                values       = [total_present, total_absent],
                hole         = 0.55,
                marker_colors= ["#22c55e", "#ef4444"],
            ))
            fig2.update_layout(
                paper_bgcolor = "rgba(0,0,0,0)",
                font          = dict(color="#e2e8f0"),
                margin        = dict(t=20, b=20, l=20, r=20),
                height        = 340,
                showlegend    = True,
                legend        = dict(x=0.3, y=-0.1, orientation="h"),
            )
            st.plotly_chart(fig2, use_container_width=True)

    # ── Engagement trend – line chart ─────────────────────────────────────────
    if trend:
        st.subheader("Engagement Activity Over Time")
        df_trend = pd.DataFrame(trend)
        fig3 = px.line(
            df_trend, x="date", y="count",
            markers    = True,
            line_shape = "spline",
            color_discrete_sequence=["#6366f1"],
        )
        fig3.update_layout(
            paper_bgcolor = "rgba(0,0,0,0)",
            plot_bgcolor  = "rgba(0,0,0,0)",
            font          = dict(color="#e2e8f0"),
            xaxis         = dict(gridcolor="#334155"),
            yaxis         = dict(gridcolor="#334155", title="Flags Logged"),
            margin        = dict(t=20, b=40),
            height        = 260,
        )
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("No engagement data yet.")

    # ── Recent records ────────────────────────────────────────────────────────
    if records:
        st.subheader("Recent Attendance")
        df_rec = pd.DataFrame(records).head(10)[["date","subject","status","marked_by_name"]]
        df_rec.columns = ["Date", "Subject", "Status", "Marked By"]
        st.dataframe(df_rec, use_container_width=True, hide_index=True)


def _faculty_dashboard():
    """Overview dashboard for a faculty member."""
    att_records = get_all_attendance()
    eng_records = get_all_engagement()
    students    = get_all_students()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Students",    len(students))
    k2.metric("Attendance Records", len(att_records))
    k3.metric("Engagement Flags",   len(eng_records))

    present = sum(1 for r in att_records if r["status"] == "Present")
    pct = round((present / len(att_records)) * 100, 1) if att_records else 0
    k4.metric("Overall Class Attendance", f"{pct}%")

    st.divider()

    if att_records:
        col1, col2 = st.columns(2)

        # ── Attendance per subject ──────────────────────────────────────────
        df_att = pd.DataFrame(att_records)
        with col1:
            st.subheader("Attendance by Subject")
            subj_grp = df_att.groupby(["subject", "status"]).size().reset_index(name="count")
            fig = px.bar(subj_grp, x="subject", y="count", color="status",
                         color_discrete_map={"Present":"#22c55e","Absent":"#ef4444"},
                         barmode="group")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                               font=dict(color="#e2e8f0"), height=340,
                               xaxis=dict(gridcolor="#334155"),
                               yaxis=dict(gridcolor="#334155"),
                               margin=dict(t=20,b=60))
            st.plotly_chart(fig, use_container_width=True)

        # ── Attendance over time ────────────────────────────────────────────
        with col2:
            st.subheader("Daily Attendance Trend")
            day_grp = df_att.groupby(["date", "status"]).size().reset_index(name="count")
            fig2 = px.line(day_grp, x="date", y="count", color="status",
                           markers=True, line_shape="spline",
                           color_discrete_map={"Present":"#22c55e","Absent":"#ef4444"})
            fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                font=dict(color="#e2e8f0"), height=340,
                                xaxis=dict(gridcolor="#334155"),
                                yaxis=dict(gridcolor="#334155"),
                                margin=dict(t=20,b=60))
            st.plotly_chart(fig2, use_container_width=True)

    # ── Engagement flag distribution ──────────────────────────────────────────
    if eng_records:
        st.subheader("Engagement Flag Distribution")
        df_eng = pd.DataFrame(eng_records)
        flag_cnt = df_eng["flag"].value_counts().reset_index()
        flag_cnt.columns = ["Flag", "Count"]
        fig3 = px.bar(flag_cnt, x="Count", y="Flag", orientation="h",
                      color="Count", color_continuous_scale="Viridis")
        fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#e2e8f0"), height=380,
                            xaxis=dict(gridcolor="#334155"),
                            yaxis=dict(gridcolor="#334155"),
                            margin=dict(t=20,b=40))
        st.plotly_chart(fig3, use_container_width=True)


# ─────────────────────────────────────────────────────────────────────────────
#  MARK ATTENDANCE  (faculty only)
# ─────────────────────────────────────────────────────────────────────────────

def render_mark_attendance(user: dict):
    st.markdown('<div class="section-header">✅ Mark Attendance</div>', unsafe_allow_html=True)

    students = get_all_students()
    if not students:
        st.warning("No student accounts found. Ask students to sign up first.")
        return

    with st.form("attendance_form"):
        col1, col2 = st.columns(2)
        with col1:
            subject = st.selectbox("Subject", SUBJECTS)
            att_date = st.date_input("Date", value=date.today())

        with col2:
            student_options = {s["full_name"]: s["id"] for s in students}
            student_name    = st.selectbox("Student", list(student_options.keys()))
            status          = st.selectbox("Status", STATUS_OPTIONS)

        submitted = st.form_submit_button("💾 Save Attendance", use_container_width=True)

    if submitted:
        sid = student_options[student_name]
        add_attendance(sid, subject, str(att_date), status, user["id"])
        icon = "✅" if status == "Present" else "❌"
        st.success(f"{icon} Marked **{student_name}** as **{status}** for {subject} on {att_date}.")

    # ── Quick bulk entry ──────────────────────────────────────────────────────
    with st.expander("📋 Quick Bulk Attendance for an Entire Class"):
        col_a, col_b = st.columns(2)
        with col_a:
            bulk_subject = st.selectbox("Subject ", SUBJECTS, key="bulk_subj")
            bulk_date    = st.date_input("Date ",    value=date.today(), key="bulk_date")
        with col_b:
            default_status = st.selectbox("Default Status", STATUS_OPTIONS, key="bulk_def")

        overrides = {}
        for s in students:
            overrides[s["id"]] = st.selectbox(
                s["full_name"], STATUS_OPTIONS,
                index=STATUS_OPTIONS.index(default_status),
                key=f"bulk_{s['id']}"
            )

        if st.button("💾 Save All"):
            for sid, st_status in overrides.items():
                add_attendance(sid, bulk_subject, str(bulk_date), st_status, user["id"])
            st.success(f"Bulk attendance saved for {len(students)} students.")


# ─────────────────────────────────────────────────────────────────────────────
#  LOG ENGAGEMENT  (faculty only)
# ─────────────────────────────────────────────────────────────────────────────

def render_log_engagement(user: dict):
    st.markdown('<div class="section-header">🚩 Log Engagement</div>', unsafe_allow_html=True)

    students = get_all_students()
    if not students:
        st.warning("No student accounts found.")
        return

    with st.form("engagement_form"):
        col1, col2 = st.columns(2)
        with col1:
            student_options = {s["full_name"]: s["id"] for s in students}
            student_name    = st.selectbox("Student",   list(student_options.keys()))
            subject         = st.selectbox("Subject",   SUBJECTS)
        with col2:
            eng_date = st.date_input("Date",    value=date.today())
            flag     = st.selectbox("Flag",     ENGAGEMENT_FLAGS)

        notes = st.text_area("Notes (optional)",
                             placeholder="Add any additional observations here…",
                             height=100)
        submitted = st.form_submit_button("🚩 Log Flag", use_container_width=True)

    if submitted:
        sid = student_options[student_name]
        add_engagement(sid, subject, str(eng_date), flag, notes, user["id"])
        st.success(f"Logged **'{flag}'** for **{student_name}** in {subject}.")

    # ── Recent flags table ────────────────────────────────────────────────────
    st.subheader("Recent Engagement Logs")
    records = get_all_engagement()
    if records:
        df = pd.DataFrame(records).head(20)
        df = df[["student_name","subject","date","flag","notes","faculty_name"]]
        df.columns = ["Student","Subject","Date","Flag","Notes","Faculty"]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No engagement records yet.")


# ─────────────────────────────────────────────────────────────────────────────
#  ALL RECORDS  (faculty only)
# ─────────────────────────────────────────────────────────────────────────────

def render_all_records():
    st.markdown('<div class="section-header">📋 All Records</div>', unsafe_allow_html=True)

    tab_att, tab_eng = st.tabs(["✅ Attendance Records", "🚩 Engagement Records"])

    with tab_att:
        records = get_all_attendance()
        if records:
            df = pd.DataFrame(records)
            # ── Filters ──────────────────────────────────────────────────────
            c1, c2 = st.columns(2)
            with c1:
                f_subj = st.multiselect("Filter by Subject", df["subject"].unique())
            with c2:
                f_status = st.multiselect("Filter by Status", ["Present","Absent"])

            if f_subj:
                df = df[df["subject"].isin(f_subj)]
            if f_status:
                df = df[df["status"].isin(f_status)]

            st.dataframe(
                df[["student_name","subject","date","status","marked_by_name"]].rename(
                    columns={"student_name":"Student","subject":"Subject",
                             "date":"Date","status":"Status",
                             "marked_by_name":"Marked By"}),
                use_container_width=True, hide_index=True
            )
            st.caption(f"Showing {len(df)} records")
        else:
            st.info("No attendance records yet.")

    with tab_eng:
        records = get_all_engagement()
        if records:
            df = pd.DataFrame(records)
            st.dataframe(
                df[["student_name","subject","date","flag","notes","faculty_name"]].rename(
                    columns={"student_name":"Student","subject":"Subject",
                             "date":"Date","flag":"Flag","notes":"Notes",
                             "faculty_name":"Faculty"}),
                use_container_width=True, hide_index=True
            )
        else:
            st.info("No engagement records yet.")


# ─────────────────────────────────────────────────────────────────────────────
#  MY RECORDS  (student only)
# ─────────────────────────────────────────────────────────────────────────────

def render_my_records(user: dict):
    st.markdown('<div class="section-header">📋 My Records</div>', unsafe_allow_html=True)

    tab_att, tab_eng = st.tabs(["✅ Attendance", "🚩 Engagement Flags"])

    with tab_att:
        records = get_attendance_for_student(user["id"])
        if records:
            df = pd.DataFrame(records)[["date","subject","status","marked_by_name"]]
            df.columns = ["Date","Subject","Status","Marked By"]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No attendance records for you yet.")

    with tab_eng:
        records = get_engagement_for_student(user["id"])
        if records:
            df = pd.DataFrame(records)[["date","subject","flag","notes","faculty_name"]]
            df.columns = ["Date","Subject","Flag","Notes","Faculty"]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No engagement flags for you yet.")


# ─────────────────────────────────────────────────────────────────────────────
#  EXPORT DATA
# ─────────────────────────────────────────────────────────────────────────────

def render_export(user: dict):
    st.markdown('<div class="section-header">📥 Export Data</div>', unsafe_allow_html=True)
    st.write("Download your records as CSV files for offline analysis.")

    col1, col2 = st.columns(2)

    # ── Attendance CSV ────────────────────────────────────────────────────────
    with col1:
        st.subheader("📄 Attendance Data")
        if user["role"] == "faculty":
            records = get_all_attendance()
        else:
            records = get_attendance_for_student(user["id"])

        if records:
            csv_bytes = attendance_csv(records)
            st.download_button(
                label     = "⬇️ Download Attendance CSV",
                data      = csv_bytes,
                file_name = "attendance_records.csv",
                mime      = "text/csv",
                use_container_width=True,
            )
            st.caption(f"{len(records)} records ready to export")
        else:
            st.info("No attendance data to export.")

    # ── Engagement CSV ────────────────────────────────────────────────────────
    with col2:
        st.subheader("🚩 Engagement Data")
        if user["role"] == "faculty":
            records = get_all_engagement()
        else:
            records = get_engagement_for_student(user["id"])

        if records:
            csv_bytes = engagement_csv(records)
            st.download_button(
                label     = "⬇️ Download Engagement CSV",
                data      = csv_bytes,
                file_name = "engagement_records.csv",
                mime      = "text/csv",
                use_container_width=True,
            )
            st.caption(f"{len(records)} records ready to export")
        else:
            st.info("No engagement data to export.")

    # ── Combined summary (faculty only) ───────────────────────────────────────
    if user["role"] == "faculty":
        st.divider()
        st.subheader("📊 Per-Student Summary")
        students = get_all_students()
        summary_rows = []
        for s in students:
            subj_summary = get_attendance_summary(s["id"])
            eng_count    = len(get_engagement_for_student(s["id"]))
            total_cls    = sum(x["total"]   for x in subj_summary)
            total_pres   = sum(x["present"] for x in subj_summary)
            pct          = round((total_pres/total_cls)*100,1) if total_cls else 0
            summary_rows.append({
                "Student":              s["full_name"],
                "Total Classes":        total_cls,
                "Present":              total_pres,
                "Absent":               total_cls - total_pres,
                "Overall Attendance %": pct,
                "Engagement Flags":     eng_count,
            })

        if summary_rows:
            df_sum = pd.DataFrame(summary_rows)
            st.dataframe(df_sum, use_container_width=True, hide_index=True)
            csv_sum = df_sum.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Download Summary CSV", csv_sum,
                "student_summary.csv", "text/csv"
            )


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN ROUTER
# ─────────────────────────────────────────────────────────────────────────────

def main():
    if not is_logged_in():
        render_auth()
        return

    user = get_current_user()
    page = render_sidebar(user)

    # ── Route to the correct page ─────────────────────────────────────────────
    if page == "Dashboard":
        render_dashboard(user)
    elif page == "Mark Attendance":
        render_mark_attendance(user)
    elif page == "Log Engagement":
        render_log_engagement(user)
    elif page == "All Records":
        render_all_records()
    elif page == "My Records":
        render_my_records(user)
    elif page == "Export Data":
        render_export(user)


if __name__ == "__main__":
    main()
