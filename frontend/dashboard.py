from pathlib import Path
import requests
import streamlit as st
from datetime import datetime
from html import escape


st.set_page_config(
    page_title="OpsPilot",
    page_icon="🚀",
    layout="wide",
)

API_URL = "http://127.0.0.1:8000"
ASSET_DIR = Path(__file__).resolve().parent / "assets"
SHIELD_IMAGE = ASSET_DIR / "opspilot-shield.svg"
ROBOT_IMAGE = ASSET_DIR / "support-robot.svg"

if "form_reset" not in st.session_state:
    st.session_state.form_reset = 0
if "active_section" not in st.session_state:
    st.session_state.active_section = "dashboard"


def select_section(section):
    st.session_state.active_section = section
    st.session_state.nav_scroll_target = section


st.markdown(
    """
    <style>
    :root {
        --ink: #111827;
        --muted: #475569;
        --line: #dde5ef;
        --page: #f5f7fb;
        --navy: #173454;
        --blue: #2563eb;
    }

    .stApp {
        background: var(--page);
        color: var(--ink);
    }
    header[data-testid="stHeader"] {
        background: transparent;
        height: 0;
    }
    [data-testid="stToolbar"] { display: none; }
    [data-testid="stDecoration"] { display: none; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #173b67 0%, #122a43 100%);
        width: 148px !important;
        min-width: 148px;
        border-right: 1px solid #0d2036;
    }
    [data-testid="stSidebar"] > div {
        padding-top: 18px;
    }
    [data-testid="stSidebar"] * {
        color: #f8fbff !important;
    }
    section[data-testid="stMain"] {
        background: #fff;
    }
    section[data-testid="stMain"] > div {
        max-width: 100%;
        padding: 12px 24px 8px;
    }
    section[data-testid="stMain"] p,
    section[data-testid="stMain"] span,
    section[data-testid="stMain"] label {
        color: var(--ink);
    }
    div[data-testid="stVerticalBlock"] {
        gap: 0.3rem;
    }
    [data-testid="stMainBlockContainer"] {
        padding-top: 10px;
        padding-bottom: 8px;
    }
    [data-testid="column"] { min-width: 0; }

    .st-key-sidebar_brand {
        text-align: center;
        margin: 4px 0 18px;
    }
    .st-key-sidebar_brand [data-testid="stVerticalBlock"] {
        gap: 0 !important;
    }
    .st-key-sidebar_brand [data-testid="stImage"] {
        display: flex;
        justify-content: center;
        margin-bottom: 3px;
    }
    .st-key-sidebar_brand img {
        width: 50px;
        height: 50px;
        object-fit: contain;
    }
    .sidebar-brand-name {
        font-size: 22px;
        font-weight: 800;
        line-height: 1.2;
        text-align: center;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] > button {
        justify-content: flex-start;
        min-height: 40px;
        margin: 4px 0;
        padding: 0 12px;
        border: 0 !important;
        border-radius: 7px;
        background: transparent !important;
        color: #f8fbff !important;
        font-size: 12px;
        font-weight: 600;
        text-align: left;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] > button:hover {
        background: rgba(47, 102, 197, .72) !important;
        border: 0 !important;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] > button[data-testid^="stBaseButton-primary"] {
        background: #0d6efd !important;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] > button[data-testid^="stBaseButton-primary"]:hover {
        background: #0b5ed7 !important;
    }
    .st-key-sidebar_support {
        margin: 95px 0 0;
        padding: 10px 8px;
        border: 1px solid rgba(148, 181, 222, .18);
        border-radius: 9px;
        background: rgba(36, 76, 125, .42);
        text-align: center;
        font-size: 11px;
        color: #dbe8f8 !important;
        line-height: 1.25;
    }
    .st-key-sidebar_support [data-testid="stVerticalBlock"] {
        gap: 0 !important;
    }
    .sidebar-support-title {
        color: #dbe8f8 !important;
        text-align: center;
        font-size: 11px;
        line-height: 1.25;
    }
    .st-key-sidebar_support img {
        display: block;
        width: 110px;
        max-width: 100%;
        object-fit: contain;
        margin: 6px auto 0;
    }

    .page-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 8px;
    }
    .page-header > div:first-child { min-width: 0; }
    .brand-row {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .brand-mark { font-size: 42px; }
    .brand-name {
        font-size: 40px;
        line-height: 42px;
        font-weight: 800;
        letter-spacing: -1.5px;
        color: #0e1530;
    }
    .title {
        font-size: 21px;
        font-weight: 700;
        color: #172554;
        margin: 4px 0 2px;
    }
    .subtitle {
        font-size: 12px;
        color: #334155;
        margin: 0;
    }
    .header-status {
        text-align: right;
        margin-top: 2px;
    }
    .online-pill {
        display: inline-block;
        background: #e8f7ed;
        border: 1px solid #a7e3b8;
        color: #18733d;
        border-radius: 18px;
        padding: 8px 15px;
        font-size: 11px;
        font-weight: 700;
    }
    .date-pill {
        background: #edf3fc;
        color: #4a5f80;
        border-radius: 12px;
        padding: 7px 11px;
        font-size: 10px;
        margin-left: 7px;
    }

    .metric-card {
        height: 90px;
        border: 1px solid #dbe3ee;
        border-radius: 9px;
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 12px 20px;
        margin-bottom: 9px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, .02);
    }
    .metric-card.blue { background: #edf4ff; border-color: #cbdaf3; }
    .metric-card.green { background: #ecfbf1; border-color: #bfe8cc; }
    .metric-card.orange { background: #fff5ed; border-color: #f8d7bc; }
    .metric-icon { font-size: 42px; width: 50px; text-align: center; }
    .metric-value { font-size: 34px; line-height: 34px; font-weight: 800; }
    .metric-label { font-size: 14px; line-height: 17px; color: #263552; }

    .st-key-create_panel,
    .st-key-analysis_panel,
    .st-key-history_panel,
    .st-key-ticket_panel {
        background: #fff;
        border: 1px solid #dde4ee;
        border-radius: 9px;
        padding: 11px 12px;
        height: 100%;
        box-sizing: border-box;
        box-shadow: 0 1px 2px rgba(15, 23, 42, .03);
    }
    .st-key-create_panel {
        border-left: 4px solid #3b82f6;
    }
    .st-key-analysis_panel {
        border-left: 4px solid #22c55e;
    }
    .st-key-history_panel {
        border-left: 4px solid #a855f7;
    }
    .st-key-ticket_panel {
        border-left: 4px solid #22c55e;
    }
    .panel-title {
        display: flex;
        align-items: center;
        gap: 9px;
        font-size: 17px;
        font-weight: 800;
        color: #111827;
        margin-bottom: 8px;
    }
    .create-description {
        margin: 0 0 8px 34px;
        color: #475569;
        font-size: 10px;
        line-height: 1.4;
    }
    .step-icon {
        width: 25px;
        height: 25px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        background: #3b82f6;
        font-size: 14px;
    }
    .step-icon.green { background: #22c55e; }
    .complete-pill {
        margin-left: auto;
        background: #dff8e7;
        color: #1d7a45;
        border: 1px solid #b9e7c8;
        border-radius: 14px;
        padding: 5px 9px;
        font-size: 9px;
    }

    .field-label {
        font-size: 11px;
        font-weight: 800;
        margin: 7px 0 4px;
        color: #172554;
    }
    .required { color: #ef4444; }

    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stNumberInput"] input,
    [data-testid="stSelectbox"] div[role="combobox"] {
        background: #fff !important;
        color: #111827 !important;
        border-color: #cbd5e1 !important;
        min-height: 31px;
        border-radius: 7px;
        font-size: 12px;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background-color: #fff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 7px !important;
        color: #000 !important;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] * {
        color: #000 !important;
    }
    [data-testid="stSelectbox"] div[role="combobox"] {
        background: transparent !important;
        color: #000 !important;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] svg {
        fill: #111827 !important;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"]:hover > div {
        border-color: #b7c8df !important;
    }
    [data-testid="stWidgetLabel"] p {
        color: #172554 !important;
        font-size: 11px;
        font-weight: 800;
    }
    [data-testid="stTextInput"], [data-testid="stTextArea"],
    [data-testid="stNumberInput"], [data-testid="stSelectbox"] {
        margin-bottom: 2px;
    }
    [data-testid="stButton"] button,
    [data-testid="stFormSubmitButton"] button {
        min-height: 31px;
        border-radius: 7px;
        border: 1px solid #dbe3ee !important;
        background-color: #f1f4f9 !important;
        color: #1e293b !important;
        font-size: 12px;
        font-weight: 700;
        box-shadow: none !important;
    }
    button[data-testid^="stBaseButton-primary"],
    button[kind^="primary"] {
        background-color: #0d6efd !important;
        color: #fff !important;
        border: 1px solid #0d6efd !important;
    }
    button[data-testid^="stBaseButton-primary"]:hover,
    button[kind^="primary"]:hover {
        background-color: #0b5ed7 !important;
        border-color: #0b5ed7 !important;
        color: #fff !important;
    }
    button[data-testid^="stBaseButton-secondary"],
    button[kind^="secondary"] {
        background-color: #f1f4f9 !important;
        color: #1e293b !important;
        border: 1px solid #dbe3ee !important;
    }

    .info-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 8px;
        margin: 5px 0 8px;
    }
    .info-chip {
        min-width: 0;
        overflow: hidden;
        background: #eaf2ff;
        border: 1px solid #edf0f5;
        border-radius: 7px;
        min-height: 44px;
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 7px 9px;
    }
    .info-chip:nth-child(2) { background: #f1efff; }
    .info-chip:nth-child(3) { background: #fff3e9; }
    .info-chip:nth-child(4) { background: #eaf8ef; }
    .chip-icon { font-size: 20px; }
    .chip-label { font-size: 10px; line-height: 13px; color: #64748b; }
    .chip-value {
        min-width: 0;
        overflow-wrap: anywhere;
        font-size: 11px;
        font-weight: 700;
        color: #1e293b;
    }

    .subpanel {
        border: 1px solid #dfe7f1;
        border-radius: 7px;
        margin-top: 5px;
        padding: 7px 9px;
        background: #fff;
    }
    .subpanel.blue { background: #f5f8fd; }
    .subpanel.yellow { background: #fffdf5; }
    .subpanel-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 11px;
        font-weight: 800;
        margin-bottom: 5px;
    }
    .subpanel-text {
        font-size: 10px;
        line-height: 14px;
        color: #334155;
        padding-left: 27px;
    }
    .subpanel-text ul { margin: 2px 0 0; padding-left: 16px; }

    .st-key-incident_view_all button,
    .st-key-ticket_view_all button {
        min-height: 28px !important;
        padding: 3px 6px !important;
        font-size: 10px !important;
        white-space: nowrap;
    }
    .history-table {
        width: 100%;
        border-collapse: collapse;
        table-layout: fixed;
        font-size: 10px;
        color: #172554;
    }
    .history-table th {
        padding: 5px 5px;
        background: #f7f9fc;
        border-bottom: 1px solid #e5eaf2;
        text-align: left;
        font-size: 9px;
        font-weight: 800;
        white-space: normal;
        overflow-wrap: anywhere;
    }
    .history-table td {
        min-width: 0;
        padding: 6px 5px;
        border-bottom: 1px solid #e5eaf2;
        vertical-align: middle;
        line-height: 1.2;
        white-space: normal;
        overflow-wrap: anywhere;
        word-break: normal;
    }
    .history-table tr:last-child td { border-bottom: 0; }
    .st-key-history_panel, .st-key-ticket_panel { min-width: 0; }
    .st-key-history_panel [data-testid="stVerticalBlock"],
    .st-key-ticket_panel [data-testid="stVerticalBlock"] {
        min-width: 0;
        width: 100%;
    }
    .empty-state {
        min-height: 65px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #64748b;
        font-size: 11px;
    }

    .report-bars {
        display: grid;
        gap: 12px;
        padding: 8px 0;
    }
    .report-row-label {
        display: flex;
        justify-content: space-between;
        gap: 12px;
        margin-bottom: 4px;
        font-size: 11px;
    }
    .report-track {
        height: 9px;
        overflow: hidden;
        border-radius: 6px;
        background: #e8edf5;
    }
    .report-track span {
        display: block;
        height: 100%;
        border-radius: inherit;
    }

    .notice {
        background: #edf4ff;
        border: 1px solid #d6e4fa;
        border-radius: 7px;
        color: #355b93;
        font-size: 10px;
        padding: 6px 9px;
        margin-top: 7px;
    }
    @media (max-height: 800px) {
        [data-testid="stSidebar"] > div { padding-top: 10px; }
        .st-key-sidebar_brand { margin-bottom: 12px; }
        [data-testid="stSidebar"] [data-testid="stButton"] > button {
            min-height: 34px;
            margin: 2px 0;
        }
        .st-key-sidebar_support { margin-top: 28px; }
    }
    @media (max-width: 900px) {
        section[data-testid="stMain"] > div { padding: 10px 12px; }
        .brand-name { font-size: 29px; }
        .title { font-size: 15px; }
        .subtitle { font-size: 10px; }
        .metric-card { padding: 8px; gap: 8px; }
        .metric-icon { width: 32px; font-size: 27px; }
        .metric-label { font-size: 10px; }
        .history-table { font-size: 9px; }
        .history-table th { font-size: 8px; padding: 4px 3px; }
        .history-table td { padding: 5px 3px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def fetch_json(path):
    try:
        response = requests.get(f"{API_URL}{path}", timeout=20)
        if response.ok:
            return response.json()
    except requests.exceptions.RequestException:
        pass
    return []


def format_date(value):
    if not value:
        return "-"
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return parsed.strftime("%b %d, %Y")
    except ValueError:
        return str(value)[:10]


def badge(value):
    priority = str(value or "")
    colors = {
        "P1": ("#ef4444", "#fff"),
        "P2": ("#f97316", "#fff"),
        "P3": ("#eab308", "#fff"),
        "P4": ("#22c55e", "#fff"),
        "Open": ("#3b82f6", "#fff"),
        "Resolved": ("#22c55e", "#fff"),
        "Closed": ("#64748b", "#fff"),
        "Investigating": ("#eab308", "#fff"),
    }
    background, text = colors.get(priority, ("#e2e8f0", "#334155"))
    return (
        f'<span style="display:inline-block;padding:3px 8px;border-radius:10px;'
        f'background:{background};color:{text};font-size:10px;font-weight:800">'
        f"{escape(priority)}</span>"
    )


def render_table(headers, rows, widths, badge_columns=()):
    columns = "".join(f'<col style="width:{width}">' for width in widths)
    header_html = "".join(f"<th>{escape(header)}</th>" for header in headers)
    body_rows = []
    for row in rows:
        cells = []
        for index, value in enumerate(row):
            cell = badge(value) if index in badge_columns else escape(str(value or "-"))
            cells.append(f"<td>{cell}</td>")
        body_rows.append(f"<tr>{''.join(cells)}</tr>")
    return (
        '<table class="history-table">'
        f"<colgroup>{columns}</colgroup>"
        f"<thead><tr>{header_html}</tr></thead>"
        f"<tbody>{''.join(body_rows)}</tbody>"
        "</table>"
    )


def render_breakdown(counts, color):
    maximum = max(counts.values(), default=0)
    rows = []
    for label, count in counts.items():
        width = count / maximum * 100 if maximum else 0
        rows.append(
            '<div><div class="report-row-label">'
            f"<span>{escape(str(label))}</span><strong>{count}</strong></div>"
            f'<div class="report-track"><span style="width:{width:.1f}%;'
            f'background:{color}"></span></div></div>'
        )
    return f'<div class="report-bars">{"".join(rows)}</div>'


with st.sidebar:
    with st.container(key="sidebar_brand"):
        st.image(str(SHIELD_IMAGE), width=50)
        st.markdown(
            '<div class="sidebar-brand-name">OpsPilot</div>',
            unsafe_allow_html=True,
        )
    for label, icon, section in (
        ("Dashboard", "⌂", "dashboard"),
        ("Create Incident", "＋", "create_panel"),
        ("Incident History", "◷", "history_panel"),
        ("Ticket History", "▣", "ticket_panel"),
        ("Reports", "▥", "reports"),
    ):
        st.button(
            f"{icon}  {label}",
            key=f"nav_{section}",
            type=(
                "primary"
                if st.session_state.active_section == section
                else "secondary"
            ),
            use_container_width=True,
            on_click=select_section,
            args=(section,),
        )
    with st.container(key="sidebar_support"):
        st.markdown(
            '<div class="sidebar-support-title">Smarter IT Support<br>'
            'with GenAI ✨</div>',
            unsafe_allow_html=True,
        )
        st.image(str(ROBOT_IMAGE), width=110)


st.markdown('<div id="dashboard"></div>', unsafe_allow_html=True)
st.markdown(
    f"""
    <div class="page-header">
      <div>
        <div class="brand-row"><span class="brand-mark">🚀</span><span class="brand-name">OpsPilot</span></div>
        <div class="title">AI-Powered IT Incident Triage &amp; Resolution Copilot</div>
        <div class="subtitle">Analyze IT incidents, investigate possible causes using diagnostic evidence, and generate simulated support tickets.</div>
      </div>
      <div class="header-status">
        <span class="online-pill">● System Online</span>
        <span class="date-pill">{datetime.now().strftime("%b %d, %Y")}</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

incidents = fetch_json("/incidents")
tickets = fetch_json("/tickets")
selected_incident_id = st.session_state.get("history_incident_select")
selected_incident = next(
    (
        incident for incident in incidents
        if incident.get("incident_id") == selected_incident_id
    ),
    None,
)
total_incidents = len(incidents)
total_tickets = len(tickets)
high_priority = sum(
    1 for incident in incidents
    if str(incident.get("priority", "")).upper() in {"P1", "P2"}
)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(
        f'<div class="metric-card blue"><div class="metric-icon">⚠️</div>'
        f'<div><div class="metric-value">{total_incidents}</div>'
        f'<div class="metric-label">Total Incidents</div></div></div>',
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        f'<div class="metric-card green"><div class="metric-icon">🎟️</div>'
        f'<div><div class="metric-value">{total_tickets}</div>'
        f'<div class="metric-label">Total Tickets</div></div></div>',
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        f'<div class="metric-card orange"><div class="metric-icon">⭐</div>'
        f'<div><div class="metric-value">{high_priority}</div>'
        f'<div class="metric-label">High-Priority Incidents<br>(P1 &amp; P2)</div></div></div>',
        unsafe_allow_html=True,
    )

left, right = st.columns([1, 1], gap="small")

with left:
    st.markdown('<div id="create_panel"></div>', unsafe_allow_html=True)
    with st.container(key="create_panel"):
        st.markdown(
            '<div class="panel-title"><span class="step-icon">1</span>Create Incident</div>'
            '<div class="create-description">'
            'Describe the IT issue and let OpsPilot analyze it.</div>',
            unsafe_allow_html=True,
        )

        with st.form("incident_form", clear_on_submit=False, border=False):
            is_reset = st.session_state.form_reset > 0
            title = st.text_input(
                "Incident Title *",
                value="" if is_reset else "VPN connection failure",
                key=f"title_{st.session_state.form_reset}",
            )
            description = st.text_area(
                "Description *",
                value=(
                    ""
                    if is_reset
                    else "Employees cannot connect to the company VPN."
                ),
                height=54,
                key=f"description_{st.session_state.form_reset}",
            )
            service_col, users_col, reported_col = st.columns([1.2, 0.8, 1])
            with service_col:
                service = st.selectbox(
                    "Service",
                    ["Corporate VPN", "Email Service", "Database", "Application", "Authentication", "API", "Network"],
                    index=None if is_reset else 0,
                    placeholder="Select a service",
                    format_func=lambda value: f"🛡️ {value}",
                    key=f"service_{st.session_state.form_reset}",
                )
            with users_col:
                affected_users = st.number_input(
                    "Affected Users",
                    min_value=1,
                    value=1 if is_reset else 25,
                    step=1,
                    format="%d",
                    help="Enter the number of affected users. The minimum is 1.",
                    key=f"users_{st.session_state.form_reset}",
                )
            with reported_col:
                reported_by = st.selectbox(
                    "Reported By",
                    ["Support Team", "IT Operations", "Security Team", "Employee"],
                    index=None if is_reset else 0,
                    placeholder="Select a reporter",
                    format_func=lambda value: f"👤 {value}",
                    key=f"reported_{st.session_state.form_reset}",
                )
            submit_col, clear_col = st.columns([1, 1])
            with submit_col:
                submitted = st.form_submit_button(
                    "▶  Analyze Incident",
                    use_container_width=True,
                    type="primary",
                )
            with clear_col:
                clear = st.form_submit_button(
                    "↻  Clear",
                    key="clear_incident_form",
                    use_container_width=True,
                    type="secondary",
                )

        if clear:
            st.session_state.form_reset += 1
            st.session_state.pop("incident_result", None)
            st.session_state.pop("approval_result", None)
            st.rerun()

        if submitted:
            if not title.strip() or not description.strip() or not service or not reported_by:
                st.error("Complete the incident details before analyzing.")
            else:
                incident = {
                    "title": title,
                    "description": description,
                    "service": service,
                    "affected_users": affected_users,
                    "reported_by": reported_by,
                }
                try:
                    with st.spinner("Analyzing incident..."):
                        response = requests.post(
                            f"{API_URL}/incidents",
                            json=incident,
                            timeout=120,
                        )
                    if response.ok:
                        st.session_state["incident_result"] = response.json()
                        st.session_state.pop("approval_result", None)
                        st.session_state.pop("history_incident_select", None)
                    else:
                        st.error(response.text)
                except requests.exceptions.RequestException as exc:
                    st.error(f"API connection failed: {exc}")

with right:
    with st.container(key="analysis_panel"):
        analysis_title = "Incident Analysis"
        if selected_incident:
            analysis_title += (
                f" — {escape(str(selected_incident.get('incident_id', '')))}"
            )
        st.markdown(
            f'<div class="panel-title"><span class="step-icon green">✓</span>'
            f'{analysis_title}<span class="complete-pill">'
            f'{"Selected Incident" if selected_incident else "Analysis Complete ✓"}'
            "</span></div>",
            unsafe_allow_html=True,
        )

        result = (
            None
            if selected_incident
            else st.session_state.get("incident_result")
        )
        if selected_incident:
            classification = {
                "category": selected_incident.get("category"),
                "impact": selected_incident.get("impact"),
                "urgency": selected_incident.get("urgency"),
                "calculated_priority": selected_incident.get("priority"),
            }
            diagnosis = {}
            final_response = {}
        else:
            classification = result.get("classification", {}) if result else {}
            diagnosis = result.get("diagnosis", {}) if result else {}
            final_response = result.get("final_response", {}) if result else {}

        category_name = classification.get("category")
        subcategory = classification.get("subcategory")
        category = escape(
            " / ".join(
                str(part)
                for part in (category_name, subcategory)
                if part
            )
            or "Network / VPN"
        )
        if selected_incident and not category_name:
            category = "Not classified"
        impact = escape(
            str(classification.get("impact") or (
                "Not available" if selected_incident else "Medium"
            ))
        )
        urgency = escape(
            str(classification.get("urgency") or (
                "Not available" if selected_incident else "High"
            ))
        )
        priority = escape(
            str(classification.get("calculated_priority") or (
                "Unassigned" if selected_incident else "P2"
            ))
        )

        st.markdown(
            f"""
        <div class="info-grid">
          <div class="info-chip"><span class="chip-icon">🏢</span><div><div class="chip-label">Category</div><div class="chip-value">{category}</div></div></div>
          <div class="info-chip"><span class="chip-icon">⚡</span><div><div class="chip-label">Impact</div><div class="chip-value">{impact}</div></div></div>
          <div class="info-chip"><span class="chip-icon">🔥</span><div><div class="chip-label">Urgency</div><div class="chip-value">{urgency}</div></div></div>
          <div class="info-chip"><span class="chip-icon">🏷️</span><div><div class="chip-label">Priority</div><div class="chip-value">{priority}</div></div></div>
        </div>
        """,
            unsafe_allow_html=True,
        )

        summary_title = (
            "Incident Description" if selected_incident else "Diagnosis Summary"
        )
        summary = (
            selected_incident.get("description")
            if selected_incident
            else (
                diagnosis.get("summary")
                or final_response.get("incident_summary")
                or "VPN service degradation is contributing to connection failures."
                "<br>Possible causes: Network issues, service load, or configuration problems."
            )
        )
        summary_html = escape(str(summary)).replace("\n", "<br>")
        st.markdown(
            f'<div class="subpanel blue"><div class="subpanel-title"><span>🔍</span>'
            f'{summary_title}</div>'
            f'<div class="subpanel-text">{summary_html}</div></div>',
            unsafe_allow_html=True,
        )

        if selected_incident:
            incident_details = (
                ("Service", selected_incident.get("service")),
                ("Affected users", selected_incident.get("affected_users")),
                ("Reported by", selected_incident.get("reported_by")),
                ("Created", format_date(selected_incident.get("created_at"))),
            )
            detail_html = "".join(
                f"<li><strong>{escape(label)}:</strong> "
                f"{escape(str(value if value is not None else '-'))}</li>"
                for label, value in incident_details
            )
            st.markdown(
                '<div class="subpanel yellow"><div class="subpanel-title">'
                '<span>📋</span>Incident Details</div>'
                f'<div class="subpanel-text"><ul>{detail_html}</ul></div></div>',
                unsafe_allow_html=True,
            )
        else:
            actions = final_response.get("recommended_actions") or diagnosis.get("recommended_next_steps") or [
                "VPN service health and network connectivity",
                "Review recent changes or configuration updates",
                "Contact infrastructure team if issue persists",
            ]
            action_html = "".join(
                f"<li>{escape(str(action))}</li>" for action in actions
            )
            st.markdown(
                f'<div class="subpanel yellow"><div class="subpanel-title"><span>💡</span>Recommended Actions</div>'
                f'<div class="subpanel-text"><ul>{action_html}</ul></div></div>',
                unsafe_allow_html=True,
            )

        if result and result.get("status") == "awaiting_approval":
            approve, reject = st.columns(2)
            if approve.button(
                "Approve Ticket",
                use_container_width=True,
                type="primary",
            ):
                decision = "Approved"
            elif reject.button(
                "Reject",
                use_container_width=True,
                type="secondary",
            ):
                decision = "Rejected"
            else:
                decision = None
            if decision:
                try:
                    approval_response = requests.post(
                        f"{API_URL}/approvals/{result['incident_id']}",
                        json={"thread_id": result["thread_id"], "decision": decision},
                        timeout=120,
                    )
                    if approval_response.ok:
                        st.session_state["approval_result"] = approval_response.json()
                        st.rerun()
                    else:
                        st.error(approval_response.text)
                except requests.exceptions.RequestException as exc:
                    st.error(f"Approval failed: {exc}")

        if "approval_result" in st.session_state and not selected_incident:
            approval_result = st.session_state["approval_result"]
            st.success(f"Incident {approval_result.get('approval_status', 'processed')}")

history_left, history_right = st.columns([1, 1], gap="small")

with history_left:
    st.markdown('<div id="history_panel"></div>', unsafe_allow_html=True)
    with st.container(key="history_panel"):
        history_title, history_action = st.columns([4, 1], gap="small")
        with history_title:
            st.markdown(
                '<div class="panel-title"><span>◷</span>Incident History</div>',
                unsafe_allow_html=True,
            )
        show_all_incidents = st.session_state.get("show_all_incidents", False)
        with history_action:
            if st.button(
                "Show Less ↑" if show_all_incidents else "View All →",
                key="incident_view_all",
                type="secondary",
                use_container_width=True,
            ):
                st.session_state["show_all_incidents"] = not show_all_incidents
        show_all_incidents = st.session_state.get("show_all_incidents", False)

        if incidents:
            rows = []
            visible_incidents = incidents if show_all_incidents else incidents[:3]
            for incident in visible_incidents:
                rows.append(
                    [
                        incident.get("incident_id", "-"),
                        incident.get("title", "-"),
                        incident.get("service", "-"),
                        incident.get("priority", "-"),
                        "Resolved" if incident.get("priority") else "Investigating",
                        format_date(incident.get("created_at")),
                    ]
                )
            st.markdown(
                render_table(
                    ["ID", "Title", "Service", "Priority", "Status", "Date"],
                    rows,
                    ["12%", "26%", "18%", "11%", "15%", "18%"],
                    badge_columns=(3, 4),
                ),
                unsafe_allow_html=True,
            )
            st.selectbox(
                "View incident analysis",
                options=[
                    incident.get("incident_id")
                    for incident in incidents
                    if incident.get("incident_id")
                ],
                index=None,
                placeholder="Select an incident to see its details",
                format_func=lambda incident_id: (
                    f"{incident_id} — "
                    f"{next((item.get('title', '') for item in incidents if item.get('incident_id') == incident_id), '')}"
                ),
                key="history_incident_select",
            )
        else:
            st.markdown('<div class="empty-state">No incidents found</div>', unsafe_allow_html=True)

with history_right:
    st.markdown('<div id="ticket_panel"></div>', unsafe_allow_html=True)
    with st.container(key="ticket_panel"):
        ticket_title, ticket_action = st.columns([4, 1], gap="small")
        with ticket_title:
            st.markdown(
                '<div class="panel-title"><span>🎟️</span>Ticket History</div>',
                unsafe_allow_html=True,
            )
        show_all_tickets = st.session_state.get("show_all_tickets", False)
        with ticket_action:
            if st.button(
                "Show Less ↑" if show_all_tickets else "View All →",
                key="ticket_view_all",
                type="secondary",
                use_container_width=True,
            ):
                st.session_state["show_all_tickets"] = not show_all_tickets
        show_all_tickets = st.session_state.get("show_all_tickets", False)

        if tickets:
            rows = []
            incident_dates = {
                incident.get("incident_id"): incident.get("created_at")
                for incident in incidents
            }
            visible_tickets = tickets if show_all_tickets else tickets[:3]
            for ticket in visible_tickets:
                rows.append(
                    [
                        ticket.get("ticket_id", "-"),
                        ticket.get("incident_id", "-"),
                        ticket.get("priority", "-"),
                        ticket.get("status", "-"),
                        format_date(
                            ticket.get("created_at")
                            or incident_dates.get(ticket.get("incident_id"))
                        ),
                    ]
                )
            st.markdown(
                render_table(
                    ["Ticket ID", "Incident ID", "Priority", "Status", "Created On"],
                    rows,
                    ["25%", "22%", "13%", "15%", "25%"],
                    badge_columns=(2, 3),
                ),
                unsafe_allow_html=True,
            )
        else:
            st.markdown('<div class="empty-state">No tickets found</div>', unsafe_allow_html=True)

st.markdown('<div id="reports"></div>', unsafe_allow_html=True)
st.markdown('<div class="panel-title">▥ Incident Reports</div>', unsafe_allow_html=True)
report_left, report_right = st.columns(2)
priority_counts = {
    priority: sum(
        1 for incident in incidents
        if str(incident.get("priority") or "").upper() == priority
    )
    for priority in ("P1", "P2", "P3", "P4")
}
service_counts = {}
for incident in incidents:
    service_name = str(incident.get("service") or "Unspecified")
    service_counts[service_name] = service_counts.get(service_name, 0) + 1

with report_left:
    st.markdown("**Incidents by priority**")
    if incidents:
        st.markdown(
            render_breakdown(priority_counts, "#2563eb"),
            unsafe_allow_html=True,
        )
    else:
        st.info("Incident priority reports will appear here when incidents are created.")

with report_right:
    st.markdown("**Incidents by service**")
    if service_counts:
        sorted_services = dict(
            sorted(
                service_counts.items(),
                key=lambda item: (-item[1], item[0].lower()),
            )
        )
        st.markdown(
            render_breakdown(sorted_services, "#22c55e"),
            unsafe_allow_html=True,
        )
    else:
        st.info("Service reports will appear here when incidents are created.")

st.markdown(
    '<div class="notice">ⓘ &nbsp; OpsPilot is a portfolio demonstration project. '
    'All diagnostic tools and ticket creation operations are simulated. '
    'No production infrastructure is modified.</div>',
    unsafe_allow_html=True,
)

if "nav_scroll_target" in st.session_state:
    target = st.session_state.pop("nav_scroll_target")
    st.html(
        f"""
        <script>
        const targetId = "{target}";
        const scrollToSection = () => {{
            const target = document.getElementById(targetId);
            if (target) {{
                target.scrollIntoView({{ behavior: "smooth", block: "start" }});
            }} else {{
                window.setTimeout(scrollToSection, 50);
            }}
        }};
        scrollToSection();
        </script>
        """,
        unsafe_allow_javascript=True,
    )
