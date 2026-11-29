"""Smart Campus Helpdesk: Real-Time Complaint Management and Analytics System
MCA411-2 Python Programming | Component 3 (CIA 3) | CHRIST (Deemed to be University)
Stack: Python, Streamlit, SQLite, pandas, Plotly
"""
import base64
import hashlib
import html
import hmac
import os
import random
import re
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DB = "helpdesk.db"
CATEGORIES = ["Hostel", "Mess/Cafeteria", "Wi-Fi/Network", "Classroom/Infrastructure",
              "Library", "Transport", "Housekeeping", "Electrical/Plumbing", "Administration"]
BLOCKS = ["Main Block", "Block 1", "Block 2", "Central Block", "Library",
          "Hostel", "Cafeteria", "Sports Complex", "Bus Bay"]
SLA_HOURS = {"Critical": 4, "High": 24, "Medium": 48, "Low": 72}  # target resolution time
STATUSES = ["Open", "In Progress", "Resolved"]
STATUS_COLORS = {"Open": "#EF4444", "In Progress": "#F59E0B", "Resolved": "#10B981"}
PALETTE = ["#4F46E5", "#7C3AED", "#06B6D4", "#10B981", "#F59E0B", "#EF4444", "#EC4899", "#64748B", "#0EA5E9"]

try:
    ADMIN_PASSWORD = st.secrets["ADMIN_PASSWORD"]
except Exception:
    ADMIN_PASSWORD = "admin123"

ADMIN_EMAIL = "admin@christuniversity.in"
TEAMS = ["Maintenance Team", "IT Support", "Hostel Warden", "Admin Office", "Housekeeping"]
STAFF_DEMO = {"Maintenance Team": "staff.maintenance@christuniversity.in", "IT Support": "staff.it@christuniversity.in",
              "Hostel Warden": "staff.hostel@christuniversity.in", "Admin Office": "staff.office@christuniversity.in",
              "Housekeeping": "staff.housekeeping@christuniversity.in"}
STAFF_DEMO_PASSWORD = "Staff@123"
DEMO_EMAIL, DEMO_PASSWORD = "student@christuniversity.in", "student123"
HERO_IMG = Path(__file__).parent / "assets" / "christ_campus.jpg"

st.set_page_config(page_title="Smart Campus Helpdesk", page_icon="🎫", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root {
  --primary: #4f46e5;
  --primary-deep: #3730a3;
  --accent: #0891b2;
  --background: #e5eafe;
  --surface: #ffffff;
  --ink: #172033;
  --muted: #68738a;
  --success: #059669;
  --warning: #d97706;
  --danger: #dc4545;
  --line: #e6eaf2;
  --radius: 18px;
  --shadow: 0 8px 24px rgba(23, 32, 51, .055), 0 1px 3px rgba(23, 32, 51, .04);
}
.stApp {background:linear-gradient(125deg,#e3e8ff 0%,#edf2ff 48%,#dcf5fb 100%) !important; color:var(--ink); font-family:"Inter","Segoe UI",sans-serif;}
[data-testid="stAppViewContainer"], [data-testid="stMain"] {background:transparent !important;}
.block-container {padding:2.1rem 2rem 3rem; max-width:1360px;}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stToolbar"] {right:1.5rem;}
.hero {background:linear-gradient(118deg,#312e81 0%,#4f46e5 48%,#0891b2 100%);
  padding:34px 38px; border:1px solid rgba(255,255,255,.26); border-left:5px solid #fbbf24; border-radius:22px; color:#fff;
  margin:0 0 24px; box-shadow:0 18px 38px rgba(79,70,229,.23);}
.hero h1 {margin:0; font-size:2.15rem; line-height:1.2; letter-spacing:-.035em; color:#fff; font-weight:750;}
.hero p {margin:9px 0 0; color:rgba(255,255,255,.9); font-size:.98rem; line-height:1.55;}
[data-testid="stTabs"] [role="tablist"] {display:flex; flex-wrap:wrap; gap:8px; width:fit-content; max-width:100%; padding:6px;
  border:1px solid #dfe5f2; border-radius:16px; background:linear-gradient(135deg,#eef2ff,#ecfeff);}
[data-testid="stTabs"] [role="tab"] {min-height:46px; padding:0 18px; border:0; border-radius:11px; background:transparent;
  color:#536079; font-weight:700; transition:color .16s ease, background .16s ease, box-shadow .16s ease;}
[data-testid="stTabs"] [role="tab"]:hover {color:var(--primary); background:rgba(255,255,255,.78);}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {color:#fff; background:linear-gradient(110deg,#4f46e5,#6559ec 58%,#4f8de8);
  box-shadow:0 5px 14px rgba(79,70,229,.26);}
[data-testid="stTabs"] [role="tabpanel"] {padding-top:16px;}
[data-testid="stForm"], [data-testid="stDataFrame"], [data-testid="stTable"] {border-radius:var(--radius);}
[data-testid="stForm"] {padding:24px 26px; background:linear-gradient(145deg,#fff 0%,#fbfcff 100%);
  border:1px solid #e2e8f4; border-top:4px solid #6366f1; box-shadow:0 14px 34px rgba(48,55,110,.09),0 2px 6px rgba(23,32,51,.035);}
[data-testid="stWidgetLabel"] p, label {color:#344058; font-weight:650; font-size:.88rem;}
[data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"],
[data-testid="stSelectbox"] [role="group"], [data-testid="stMultiSelect"] [role="group"],
[data-testid="stNumberInput"] [data-testid="stNumberInputContainer"] {
  border:1px solid #d5dced !important; border-radius:12px !important; background:#fff !important;
  box-shadow:0 1px 3px rgba(23,32,51,.035),inset 0 1px 2px rgba(23,32,51,.025) !important; transition:border-color .16s ease,box-shadow .16s ease;}
[data-testid="stTextInputRootElement"], [data-testid="stSelectbox"] [role="group"], [data-testid="stMultiSelect"] [role="group"] {min-height:48px;}
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within,
[data-testid="stSelectbox"] [role="group"]:focus-within, [data-testid="stMultiSelect"] [role="group"]:focus-within {
  border-color:#6366f1 !important; box-shadow:0 0 0 3px rgba(99,102,241,.14) !important;}
[data-testid="stTextInputField"], [data-testid="stTextArea"] textarea, [data-testid="stSelectbox"] input, [data-testid="stMultiSelect"] input {
  border:0 !important; background:transparent !important; box-shadow:none !important; color:var(--ink) !important;}
[data-testid="stTextAreaRootElement"] {min-height:128px;}
[data-testid="stTextArea"] textarea {min-height:116px; padding:12px 14px !important;}
[data-testid="stTextInput"] input {padding:0 14px !important;}
[data-testid="stSelectbox"] [role="group"] {padding:0 12px !important;}
[data-testid="stSelectbox"] button {color:#64748b !important;}
[data-testid="stTextInputField"]:focus, [data-testid="stTextArea"] textarea:focus {outline:none !important;}
textarea {min-height:120px;}
button[kind="primary"], [data-testid="stFormSubmitButton"] button, [data-testid="stDownloadButton"] button {
  min-height:44px; border:0; border-radius:11px; padding:.62rem 1.15rem; font-weight:700;
  color:#fff; background:linear-gradient(110deg,var(--primary),#6559ec); box-shadow:0 5px 13px rgba(79,70,229,.2);
  transition:transform .16s ease, box-shadow .16s ease, filter .16s ease;}
button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] button:hover, [data-testid="stDownloadButton"] button:hover {
  color:#fff; filter:brightness(1.04); transform:translateY(-1px); box-shadow:0 8px 18px rgba(79,70,229,.27);}
.kpi {height:100%; min-height:108px; box-sizing:border-box; background:var(--surface); border-radius:15px; padding:17px 17px 15px;
  border:1px solid var(--line); border-left:4px solid var(--c); box-shadow:var(--shadow);}
.kpi .l {font-size:.7rem; color:var(--muted); text-transform:uppercase; letter-spacing:.085em; font-weight:750;}
.kpi .v {font-size:1.8rem; font-weight:780; color:var(--ink); line-height:1.25; letter-spacing:-.035em; margin-top:5px;}
.kpi .s {font-size:.75rem; color:#8992a5; margin-top:3px;}
.card {background:var(--surface); border-radius:var(--radius); padding:23px 25px; border:1px solid var(--line);
  box-shadow:var(--shadow); margin:12px 0; line-height:1.9; color:#344058;}
.card h3 {display:flex; align-items:center; flex-wrap:wrap; gap:10px; color:var(--ink); letter-spacing:-.025em;}
.badge {display:inline-flex; align-items:center; padding:4px 12px; border-radius:999px; color:#fff; font-weight:750; font-size:.74rem; line-height:1.4;}
.steps {display:flex; gap:10px; margin:18px 0 20px;}
.step {flex:1; text-align:center; padding:10px 8px; border-radius:11px; background:#eef1f7; color:#858da0; font-weight:650; font-size:.85rem;}
.step.on {background:#eef0ff; color:var(--primary); box-shadow:inset 0 0 0 1px rgba(79,70,229,.15);}
.step.done {background:#e9f8f1; color:var(--success);}
[data-testid="stPlotlyChart"] {background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:10px 12px 4px; box-shadow:var(--shadow); overflow:hidden;}
[data-testid="stDataFrame"] {background:var(--surface); border:1px solid var(--line); overflow:hidden; box-shadow:var(--shadow);}
[data-testid="stAlert"] {border-radius:12px;}
[data-testid="stCaptionContainer"] {color:var(--muted);}
h1, h2, h3 {letter-spacing:-.025em; color:var(--ink);}
hr {border-color:var(--line);}
@media (max-width: 900px) {
  .block-container {padding:1.3rem 1.15rem 2.5rem;}
  .hero {padding:27px 25px;}
  .hero h1 {font-size:1.85rem;}
  [data-testid="stTabs"] [data-baseweb="tab-list"] {gap:2px;}
  [data-testid="stTabs"] button[data-baseweb="tab"] {padding:0 11px; font-size:.84rem;}
}
@media (max-width: 600px) {
  .block-container {padding:1rem .8rem 2rem;}
  .hero {padding:23px 20px; border-radius:18px; margin-bottom:17px;}
  .hero h1 {font-size:1.6rem;}
  .hero p {font-size:.88rem;}
  [data-testid="stTabs"] [data-baseweb="tab-list"] {overflow-x:auto;}
  [data-testid="stTabs"] button[data-baseweb="tab"] {min-width:max-content; min-height:43px; padding:0 10px; font-size:.78rem;}
  [data-testid="stForm"] {padding:16px 14px;}
  .card {padding:17px 16px;}
  .steps {gap:6px;}
  .step {padding:9px 4px; font-size:.72rem;}
}
</style>
""", unsafe_allow_html=True)


# ---------- Database ----------
def conn():
    return sqlite3.connect(DB, check_same_thread=False)


def init_db():
    with conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS tickets(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT,
            category TEXT, block TEXT, priority TEXT, description TEXT,
            status TEXT, created TEXT, resolved TEXT, remarks TEXT, assigned_to TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE,
            password TEXT, role TEXT, created TEXT, team TEXT)""")
        if "team" not in [r[1] for r in c.execute("PRAGMA table_info(users)")]:
            c.execute("ALTER TABLE users ADD COLUMN team TEXT")
        ensure_users(c)
        if c.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0:
            seed(c)


def seed(c):
    """Demo data so the dashboard is meaningful on first run."""
    random.seed(7)
    now = datetime.now()
    staff = TEAMS
    for i in range(90):
        created = now - timedelta(hours=random.randint(1, 30 * 24))
        pr = random.choices(list(SLA_HOURS), weights=[1, 3, 4, 2])[0]
        status = random.choices(STATUSES, weights=[2, 2, 6])[0]
        resolved = None
        if status == "Resolved":
            resolved = min(created + timedelta(hours=random.randint(1, SLA_HOURS[pr] * 2)), now)
            resolved = resolved.isoformat(timespec="seconds")
        c.execute("INSERT INTO tickets(name,email,category,block,priority,description,status,created,resolved,remarks,assigned_to)"
                  " VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                  (f"Student {i+1}", f"student{i+1}@mca.christuniversity.in", random.choice(CATEGORIES),
                   random.choice(BLOCKS), pr, "Sample complaint (demo data)", status,
                   created.isoformat(timespec="seconds"), resolved,
                   "Issue fixed." if status == "Resolved" else "",
                   "Unassigned" if status == "Open" and random.random() < 0.5 else random.choice(staff)))


def load():
    df = pd.read_sql("SELECT * FROM tickets", conn())
    df["created"] = pd.to_datetime(df["created"])
    df["resolved"] = pd.to_datetime(df["resolved"])
    df["ticket"] = "CHR-" + df["id"].astype(str).str.zfill(4)
    df["sla_hours"] = df["priority"].map(SLA_HOURS)
    df["due"] = df["created"] + pd.to_timedelta(df["sla_hours"], unit="h")
    end = df["resolved"].fillna(pd.Timestamp.now())
    df["sla_breached"] = end > df["due"]
    df["resolution_hrs"] = (df["resolved"] - df["created"]).dt.total_seconds() / 3600
    return df


def kpi(col, label, value, sub, color):
    col.markdown(f'<div class="kpi" style="--c:{color}"><div class="l">{label}</div>'
                 f'<div class="v">{value}</div><div class="s">{sub}</div></div>', unsafe_allow_html=True)


def style(fig, h=330):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", legend_title_text="", font=dict(color="#1E1B4B"))
    return fig


def badge(status):
    return f'<span class="badge" style="background:{STATUS_COLORS[status]}">{status}</span>'


# ---------- Validation ----------
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$")
TICKET_RE = re.compile(r"CHR-\d{4,}")
MAX_ATTEMPTS, LOCK_SECONDS = 5, 60


def valid_email(email):
    return bool(EMAIL_RE.match(email)) and len(email) <= 100 and ".." not in email and not email.startswith(".")


def validate_name(name):
    """Return an error message, or None if the name is fine."""
    n = " ".join(name.split())
    if len(n) < 2 or len(n) > 50:
        return "Name must be between 2 and 50 characters."
    if sum(ch.isalpha() for ch in n) < 2 or any(not (ch.isalpha() or ch in " .'-") for ch in n):
        return "Name can contain only letters, spaces, dots, apostrophes and hyphens."
    return None


def validate_password(pw, email=""):
    """Return the list of rules the password does NOT meet (empty list = strong enough)."""
    missing = []
    if len(pw) < 8:
        missing.append("at least 8 characters")
    if len(pw) > 64:
        missing.append("at most 64 characters")
    if not any(ch.isupper() for ch in pw):
        missing.append("an uppercase letter")
    if not any(ch.islower() for ch in pw):
        missing.append("a lowercase letter")
    if not any(ch.isdigit() for ch in pw):
        missing.append("a number")
    if not any(not ch.isalnum() and not ch.isspace() for ch in pw):
        missing.append("a special character (for example @ # $ !)")
    if any(ch.isspace() for ch in pw):
        missing.append("no spaces")
    local = email.split("@")[0].lower()
    if len(local) >= 3 and local in pw.lower():
        missing.append("no part of your email address")
    return missing


def is_duplicate(email, category, block, description):
    """Block the same complaint being submitted twice within 10 minutes."""
    since = (datetime.now() - timedelta(minutes=10)).isoformat(timespec="seconds")
    row = conn().execute("SELECT 1 FROM tickets WHERE email=? AND category=? AND block=? AND description=? AND created>=?",
                         (email, category, block, description, since)).fetchone()
    return row is not None


# ---------- Authentication ----------
def hash_pw(pw, salt=None):
    """Salted PBKDF2 hash, stored as 'salt$hash' (plain passwords are never stored)."""
    salt = salt or os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 120_000).hex()
    return f"{salt}${h}"


def check_pw(pw, stored):
    salt, h = stored.split("$")
    return hmac.compare_digest(hash_pw(pw, salt).split("$")[1], h)


def ensure_users(c):
    """Create the default admin and a demo student; keep the admin password in sync with ADMIN_PASSWORD."""
    now = datetime.now().isoformat(timespec="seconds")
    row = c.execute("SELECT password FROM users WHERE email=?", (ADMIN_EMAIL,)).fetchone()
    if row is None:
        c.execute("INSERT INTO users(name,email,password,role,created) VALUES(?,?,?,?,?)",
                  ("Helpdesk Admin", ADMIN_EMAIL, hash_pw(ADMIN_PASSWORD), "admin", now))
    elif not check_pw(ADMIN_PASSWORD, row[0]):
        c.execute("UPDATE users SET password=? WHERE email=?", (hash_pw(ADMIN_PASSWORD), ADMIN_EMAIL))
    if c.execute("SELECT 1 FROM users WHERE email=?", (DEMO_EMAIL,)).fetchone() is None:
        c.execute("INSERT INTO users(name,email,password,role,created) VALUES(?,?,?,?,?)",
                  ("Demo Student", DEMO_EMAIL, hash_pw(DEMO_PASSWORD), "student", now))
    for team, em in STAFF_DEMO.items():
        if c.execute("SELECT 1 FROM users WHERE email=?", (em,)).fetchone() is None:
            c.execute("INSERT INTO users(name,email,password,role,created,team) VALUES(?,?,?,?,?,?)",
                      (f"{team} Staff", em, hash_pw(STAFF_DEMO_PASSWORD), "staff", now, team))


def create_user(name, email, pw, role="student", team=None):
    try:
        with conn() as c:
            c.execute("INSERT INTO users(name,email,password,role,created,team) VALUES(?,?,?,?,?,?)",
                      (name, email, hash_pw(pw), role, datetime.now().isoformat(timespec="seconds"), team))
        return None
    except sqlite3.IntegrityError:
        return "An account with this email already exists."


def authenticate(email, pw):
    row = conn().execute("SELECT name,email,password,role,team FROM users WHERE email=?", (email,)).fetchone()
    if row and check_pw(pw, row[2]):
        return {"name": row[0], "email": row[1], "role": row[3], "team": row[4]}
    return None


@st.cache_data
def hero_b64():
    return base64.b64encode(HERO_IMG.read_bytes()).decode() if HERO_IMG.exists() else ""


AUTH_CSS = """
<style>
.stApp {background:linear-gradient(95deg,rgba(23,20,80,.90) 0%,rgba(49,46,129,.70) 40%,rgba(8,145,178,.10) 100%),
  url(data:image/jpeg;base64,__IMG__) center 62%/cover no-repeat fixed !important;}
[data-testid="stAppDeployButton"] {display:none;}
.block-container {padding-top:4vh; max-width:1240px;}
.brand {color:#fff; padding:7vh 0 0;}
.brand .logo {display:inline-flex; align-items:center; gap:10px; padding:8px 16px; border-radius:999px; font-weight:700; font-size:.85rem;
  background:rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.32); backdrop-filter:blur(8px);}
.brand h1 {font-size:3.2rem; line-height:1.07; letter-spacing:-.04em; margin:22px 0 14px; color:#fff; font-weight:800; text-shadow:0 2px 18px rgba(10,10,50,.35);}
.brand h1 span {color:#fbbf24;}
.brand p {font-size:1.06rem; max-width:520px; color:rgba(255,255,255,.94); line-height:1.7; margin:0; text-shadow:0 1px 10px rgba(10,10,50,.35);}
.pills {display:flex; flex-wrap:wrap; gap:10px; margin-top:26px;}
.pill {padding:9px 15px; border-radius:12px; color:#fff; font-weight:600; font-size:.85rem;
  background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.3); backdrop-filter:blur(8px);}
.brand .foot {margin-top:34px; font-size:.82rem; color:rgba(255,255,255,.8);}
[data-testid="stTabs"] [role="tablist"] {width:100%; background:rgba(255,255,255,.96);}
[data-testid="stTabs"] [role="tab"] {flex:1; justify-content:center;}
[data-testid="stForm"] {background:rgba(255,255,255,.97); box-shadow:0 26px 60px rgba(10,10,50,.38);}
.ftitle {font-size:1.45rem; font-weight:800; letter-spacing:-.03em; color:var(--ink);}
.fsub {color:var(--muted); font-size:.9rem; margin:2px 0 8px;}
[data-testid="stExpander"] {background:rgba(255,255,255,.96); border-radius:14px; border:1px solid var(--line);}
@media (max-width:900px) {.brand {padding-top:0;} .brand h1 {font-size:2.15rem;} .brand p {font-size:.95rem;}}
</style>
"""

APP_CSS = """
<style>
[data-testid="stAppDeployButton"], [data-testid="stStatusWidget"] {display:none;}
.block-container {max-width:1280px; padding-top:1.2rem;}
/* navbar */
.st-key-navbar {background:#fff; border:1px solid var(--line); border-radius:18px; padding:10px 20px; box-shadow:var(--shadow); margin-bottom:16px;}
.st-key-navbar [data-testid="stHorizontalBlock"] {align-items:center;}
.nav-brand {display:flex; align-items:center; gap:12px;}
.nb-logo {display:grid; place-items:center; width:44px; height:44px; border-radius:13px; font-size:1.3rem; color:#fff;
  background:linear-gradient(135deg,#4f46e5,#0891b2); box-shadow:0 6px 14px rgba(79,70,229,.3);}
.nav-brand b {display:block; color:var(--ink); font-size:1.05rem; letter-spacing:-.02em;}
.nav-brand small {color:var(--muted); font-size:.74rem;}
.nav-right {text-align:right;}
.userchip {display:inline-flex; align-items:center; gap:10px; padding:8px 16px; border-radius:999px; background:#f5f7ff;
  border:1px solid var(--line); font-weight:650; color:var(--ink);}
.userchip .role {background:#4f46e5; color:#fff; padding:2px 11px; border-radius:999px; font-size:.68rem; font-weight:800; text-transform:uppercase; letter-spacing:.06em;}
.userchip .em {color:var(--muted); font-weight:500; font-size:.82rem;}
button[kind="secondary"] {min-height:44px; border-radius:11px; font-weight:700; border:1px solid #d5dced; background:#fff; color:var(--ink);}
button[kind="secondary"]:hover {border-color:var(--primary); color:var(--primary);}
/* hero banner */
.hero {background:linear-gradient(100deg,rgba(30,27,100,.90) 0%,rgba(49,46,129,.70) 42%,rgba(8,145,178,.08) 100%),
  url(data:image/jpeg;base64,__IMG__) center 74%/cover no-repeat !important; padding:46px 44px !important; min-height:240px;
  border-left:5px solid #fbbf24; box-shadow:0 18px 40px rgba(49,46,129,.25);}
.hero .tag {display:inline-block; margin-bottom:12px; padding:5px 14px; border-radius:999px; font-size:.76rem; font-weight:700; letter-spacing:.04em;
  background:rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.34); backdrop-filter:blur(6px);}
.hero h1 {text-shadow:0 2px 16px rgba(10,10,50,.4); max-width:720px;}
.hero p {max-width:620px; text-shadow:0 1px 8px rgba(10,10,50,.35);}
.hstats {display:flex; flex-wrap:wrap; gap:12px; margin-top:22px;}
.hstat {padding:10px 20px; border-radius:14px; background:rgba(255,255,255,.17); border:1px solid rgba(255,255,255,.34); backdrop-filter:blur(8px); color:#fff;}
.hstat b {display:block; font-size:1.45rem; line-height:1.2;}
.hstat span {font-size:.7rem; text-transform:uppercase; letter-spacing:.09em; opacity:.92;}
/* sections and cards */
.sec {margin:6px 0 14px;}
.sec .stt {font-size:1.4rem; font-weight:800; letter-spacing:-.03em; color:var(--ink);}
.sec .sbt {color:var(--muted); font-size:.92rem; margin-top:2px;}
.infocard {background:#fff; border:1px solid var(--line); border-radius:18px; padding:20px 22px; box-shadow:var(--shadow); margin-bottom:16px;}
.infocard h4 {margin:0 0 6px; font-size:1.02rem; font-weight:800; color:var(--ink); letter-spacing:-.02em;}
.how-step {display:flex; gap:14px; margin:14px 0 0; align-items:flex-start; color:#344058; font-size:.9rem; line-height:1.5;}
.how-step b {color:var(--ink);}
.how-num {flex:0 0 34px; height:34px; border-radius:50%; display:grid; place-items:center; color:#fff; font-weight:800;
  background:linear-gradient(135deg,#4f46e5,#7c3aed);}
.sla {display:flex; justify-content:space-between; align-items:center; padding:10px 0; border-bottom:1px dashed var(--line); color:#344058; font-size:.9rem;}
.sla:last-child {border-bottom:0;}
.sla i {display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:10px;}
.sla b {color:var(--ink);}
.trow {display:flex; align-items:center; gap:16px; padding:16px 20px; background:#fff; border:1px solid var(--line); border-left:5px solid var(--c);
  border-radius:16px; box-shadow:var(--shadow); margin-bottom:12px;}
.trow .tid {font-weight:800; color:var(--primary); min-width:92px;}
.trow .tmain {flex:1; color:#344058; line-height:1.5;}
.trow small {color:var(--muted);}
.st-key-adminbox, .st-key-staffbox, .st-key-staffwork, .st-key-filterbar, .st-key-searchbox {background:#fff; border:1px solid var(--line); border-radius:18px; padding:18px 22px; box-shadow:var(--shadow);}
.st-key-filterbar {margin-bottom:16px;}
.st-key-adminbox, .st-key-staffbox, .st-key-staffwork {margin-top:14px;}
.st-key-searchbox {margin-bottom:14px;}
.footer {text-align:center; color:var(--muted); font-size:.8rem; margin-top:30px;}
@media (max-width:900px) {.hero {padding:34px 24px !important;} .nav-right {text-align:left;}}
</style>
"""


def auth_page():
    st.markdown(AUTH_CSS.replace("__IMG__", hero_b64()), unsafe_allow_html=True)
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        st.markdown(
            '<div class="brand"><span class="logo">🎓 CHRIST (Deemed to be University)</span>'
            '<h1>Smart Campus <span>Helpdesk</span></h1>'
            '<p>Raise a complaint in seconds, track it until it is resolved, and see how your campus is doing, live.</p>'
            '<div class="pills"><span class="pill">📝 Raise &amp; track tickets</span>'
            '<span class="pill">📊 Real-time analytics</span><span class="pill">⏱️ SLA alerts</span></div>'
            '<div class="foot">Built with Python · Streamlit · SQLite</div></div>', unsafe_allow_html=True)
    with right:
        t_login, t_signup = st.tabs(["🔐 Login", "✨ Sign up"])
        with t_login:
            with st.form("login_form"):
                st.markdown('<div class="ftitle">Welcome back 👋</div>'
                            '<div class="fsub">Log in to raise and track your complaints.</div>', unsafe_allow_html=True)
                l_email = st.text_input("Email", key="l_email", placeholder="you@christuniversity.in", max_chars=100)
                l_pw = st.text_input("Password", type="password", key="l_pw", placeholder="Your password")
                l_go = st.form_submit_button("Login", type="primary", key="l_btn", width="stretch")
            if l_go:
                email_in = l_email.strip().lower()
                wait = int(st.session_state.get("locked_until", 0) - time.time())
                if wait > 0:
                    st.error(f"Too many failed attempts. Please try again in {wait} seconds.")
                elif not email_in or not l_pw:
                    st.error("Please enter both your email and password.")
                elif not valid_email(email_in):
                    st.error("Please enter a valid email address.")
                else:
                    user = authenticate(email_in, l_pw)
                    if user:
                        st.session_state["fails"] = 0
                        st.session_state["user"] = user
                        st.rerun()
                    else:
                        fails = st.session_state.get("fails", 0) + 1
                        st.session_state["fails"] = fails
                        if fails >= MAX_ATTEMPTS:
                            st.session_state["locked_until"] = time.time() + LOCK_SECONDS
                            st.session_state["fails"] = 0
                            st.error(f"Too many failed attempts. Login is locked for {LOCK_SECONDS} seconds.")
                        else:
                            st.error(f"Incorrect email or password. {MAX_ATTEMPTS - fails} attempt(s) left.")
        with t_signup:
            with st.form("signup_form"):
                st.markdown('<div class="ftitle">Create your account ✨</div>'
                            '<div class="fsub">Students can sign up in under a minute.</div>', unsafe_allow_html=True)
                s_name = st.text_input("Full name", key="s_name", placeholder="Your full name", max_chars=50)
                s_email = st.text_input("Email", key="s_email", placeholder="you@christuniversity.in", max_chars=100)
                s_pw = st.text_input("Password", type="password", key="s_pw", max_chars=64,
                                     help="At least 8 characters with an uppercase letter, a lowercase letter, a number and a special character.")
                st.caption("Use 8+ characters with uppercase, lowercase, a number and a special character (e.g. @ # $ !).")
                s_pw2 = st.text_input("Confirm password", type="password", key="s_pw2", max_chars=64)
                s_go = st.form_submit_button("Create account", type="primary", key="s_btn", width="stretch")
            if s_go:
                email = s_email.strip().lower()
                name_err = validate_name(s_name)
                pw_missing = validate_password(s_pw, email)
                if not (s_name.strip() and email and s_pw and s_pw2):
                    st.error("Please fill in all the fields.")
                elif name_err:
                    st.error(name_err)
                elif not valid_email(email):
                    st.error("Please enter a valid email address (for example name@christuniversity.in).")
                elif pw_missing:
                    st.error("Password is too weak. It still needs: " + ", ".join(pw_missing) + ".")
                elif s_pw != s_pw2:
                    st.error("Passwords do not match.")
                else:
                    err = create_user(" ".join(s_name.split()), email, s_pw)
                    if err:
                        st.error(err)
                    else:
                        st.session_state["user"] = {"name": " ".join(s_name.split()), "email": email, "role": "student", "team": None}
                        st.rerun()
        with st.expander("Demo accounts (for evaluators)"):
            st.markdown(f"**Student:** `{DEMO_EMAIL}` / `{DEMO_PASSWORD}`")
            st.markdown(f"**Staff (IT Support):** `{STAFF_DEMO['IT Support']}` / `{STAFF_DEMO_PASSWORD}`")
            if ADMIN_PASSWORD == "admin123":
                st.markdown(f"**Admin:** `{ADMIN_EMAIL}` / `admin123`")


# ---------- Page helpers ----------
def section(title, sub=""):
    st.markdown(f'<div class="sec"><div class="stt">{title}</div><div class="sbt">{sub}</div></div>', unsafe_allow_html=True)


def hero(tag, title, text, stats):
    chips = "".join(f'<div class="hstat"><b>{v}</b><span>{l}</span></div>' for l, v in stats)
    st.markdown(f'<div class="hero"><span class="tag">{tag}</span><h1>{title}</h1><p>{text}</p>'
                f'<div class="hstats">{chips}</div></div>', unsafe_allow_html=True)


def ticket_row(r):
    overdue = r.status != "Resolved" and r.sla_breached
    late = ' <span class="badge" style="background:#dc2626">Overdue</span>' if overdue else ""
    return (f'<div class="trow" style="--c:{STATUS_COLORS[r.status]}"><div class="tid">{r.ticket}</div>'
            f'<div class="tmain"><b>{html.escape(r.category)}</b> · {html.escape(r.block)} · {r.priority}<br>'
            f'<small>Raised {r.created:%d %b %Y, %H:%M} · Due {r.due:%d %b, %H:%M}</small></div>'
            f'<div>{badge(r.status)}{late}</div></div>')


# ---------- Student pages ----------
def page_raise():
    left, right = st.columns([1.7, 1], gap="large")
    with left:
        section("Raise a new complaint", "Tell us what is wrong and we will route it to the right team.")
        if "flash_raise" in st.session_state:
            tid_new, hrs = st.session_state.pop("flash_raise")
            st.success(f"Complaint registered! Your ticket ID is **{tid_new}** (target resolution: {hrs} hours).")
            st.balloons()
        fk = st.session_state.get("form_n", 0)  # bumping this gives a fresh, empty description box after a successful submit
        with st.form("new_ticket"):
            c1, c2 = st.columns(2)
            name = c1.text_input("Your name", value=user["name"], key="f_name", max_chars=50)
            email = c2.text_input("Email", value=user["email"], key="f_email", disabled=not is_admin, max_chars=100)
            category = c1.selectbox("Category", CATEGORIES, key="f_cat")
            block = c2.selectbox("Location", BLOCKS, key="f_block")
            priority = c1.selectbox("Priority", list(SLA_HOURS), index=2, key="f_pri",
                                    help="Target resolution: " + ", ".join(f"{k} {v}h" for k, v in SLA_HOURS.items()))
            desc = st.text_area("Describe the issue", key=f"f_desc_{fk}", placeholder="What happened, where, and since when? (10 to 500 characters)",
                                max_chars=500)
            submitted = st.form_submit_button("Submit complaint", type="primary")
        if submitted:
            errs = []
            em_in, d_clean = email.strip().lower(), " ".join(desc.split())
            if not (name.strip() and em_in and desc.strip()):
                errs.append("Please fill in name, email and description.")
            else:
                if validate_name(name):
                    errs.append(validate_name(name))
                if not valid_email(em_in):
                    errs.append("Please enter a valid email address.")
                if len(d_clean) < 10:
                    errs.append("Please describe the issue in at least 10 characters so we can help you faster.")
                elif len(desc.strip()) > 500:
                    errs.append("The description can be at most 500 characters.")
                elif not errs and is_duplicate(em_in, category, block, desc.strip()):
                    errs.append("You already submitted this exact complaint a moment ago. Track it in the Track Ticket tab.")
            if errs:
                for e in errs:
                    st.error(e)
            else:
                with conn() as c:
                    cur = c.execute("INSERT INTO tickets(name,email,category,block,priority,description,status,created,remarks,assigned_to)"
                                    " VALUES(?,?,?,?,?,?,?,?,?,?)",
                                    (name.strip(), email.strip().lower(), category, block, priority, desc.strip(), "Open",
                                     datetime.now().isoformat(timespec="seconds"), "", "Unassigned"))
                st.session_state["flash_raise"] = (f"CHR-{cur.lastrowid:04d}", SLA_HOURS[priority])
                st.session_state["form_n"] = fk + 1
                st.rerun()
    with right:
        st.markdown(
            '<div class="infocard"><h4>How it works</h4>'
            '<div class="how-step"><div class="how-num">1</div><div><b>Submit</b><br>Describe the issue and pick a priority.</div></div>'
            '<div class="how-step"><div class="how-num">2</div><div><b>Assigned</b><br>The admin reviews it and assigns the right staff team.</div></div>'
            '<div class="how-step"><div class="how-num">3</div><div><b>In progress</b><br>The staff team works on it and updates the status.</div></div>'
            '<div class="how-step"><div class="how-num">4</div><div><b>Resolved</b><br>Track every step any time with your ticket ID.</div></div></div>',
            unsafe_allow_html=True)
        dots = {"Critical": "#dc2626", "High": "#f59e0b", "Medium": "#4f46e5", "Low": "#10b981"}
        rows = "".join(f'<div class="sla"><span><i style="background:{dots[k]}"></i>{k}</span><b>within {v} hours</b></div>'
                       for k, v in SLA_HOURS.items())
        st.markdown(f'<div class="infocard"><h4>Target resolution times</h4>{rows}</div>', unsafe_allow_html=True)


def page_track():
    section("Track your tickets", "Check the live status of any complaint, or see everything you have raised.")
    with st.container(key="searchbox"):
        mode = st.radio("Search by", ["Ticket ID", "My tickets"], horizontal=True, key="t_mode")
        tid = ""
        if mode == "Ticket ID":
            tid = st.text_input("Enter ticket ID (e.g. CHR-0042)", key="t_id", placeholder="CHR-0042").strip().upper()
    df = load()
    if mode == "Ticket ID":
        if tid and not TICKET_RE.fullmatch(tid):
            st.error("Ticket ID should look like CHR-0042 (CHR, a hyphen, then the number).")
        elif tid:
            row = df[df["ticket"] == tid]
            if row.empty:
                st.warning("Ticket not found.")
            else:
                r = row.iloc[0]
                cur = 3 if r.status == "Resolved" else 2 if r.status == "In Progress" else 1 if r.assigned_to != "Unassigned" else 0
                steps = "".join(
                    f'<div class="step {"done" if i < cur or cur == 3 else ("on" if i == cur else "")}">{s}</div>'
                    for i, s in enumerate(["Raised", "Assigned", "In Progress", "Resolved"]))
                resolved_txt = f" | <b>Resolved:</b> {r.resolved:%d %b %Y %H:%M}" if pd.notna(r.resolved) else ""
                st.markdown(
                    f'<div class="card"><h3 style="margin:0">{r.ticket} &nbsp;{badge(r.status)}</h3>'
                    f'<div class="steps">{steps}</div>'
                    f'<b>Category:</b> {html.escape(r.category)} | <b>Location:</b> {html.escape(r.block)} | <b>Priority:</b> {r.priority}<br>'
                    f'<b>Raised:</b> {r.created:%d %b %Y %H:%M} | <b>Due by:</b> {r.due:%d %b %Y %H:%M}{resolved_txt}<br>'
                    f'<b>Assigned to:</b> {html.escape(str(r.assigned_to))}<br><b>Issue:</b> {html.escape(str(r.description))}</div>',
                    unsafe_allow_html=True)
                if r.remarks:
                    st.info(f"Staff remarks: {r.remarks}")
                if r.sla_breached and r.status != "Resolved":
                    st.error("This ticket has crossed its target resolution time and is flagged as overdue.")
    else:
        mine = df[df["email"] == user["email"]].sort_values("created", ascending=False)
        if mine.empty:
            st.info("You have not raised any complaints yet. Use the Raise Complaint tab to create your first ticket.")
        else:
            st.caption(f"Showing your {min(len(mine), 25)} most recent tickets ({user['email']})")
            st.markdown("".join(ticket_row(r) for r in mine.head(25).itertuples()), unsafe_allow_html=True)


# ---------- Admin pages ----------
def page_dashboard():
    section("Live analytics", "Real-time view of every complaint on campus. Refreshes automatically.")
    @st.fragment(run_every=10)  # auto-refresh every 10 seconds => real-time
    def dashboard():
        df = load()
        st.caption(f"🟢 Live | last updated {datetime.now():%H:%M:%S} | auto-refreshes every 10 s")
        with st.container(key="filterbar"):
            f1, f2, f3 = st.columns(3)
            cats = f1.multiselect("Category", CATEGORIES, key="d_cat")
            blks = f2.multiselect("Location", BLOCKS, key="d_blk")
            days = f3.selectbox("Period", ["All time", "Last 7 days", "Last 30 days"], key="d_days")
        if cats:
            df = df[df["category"].isin(cats)]
        if blks:
            df = df[df["block"].isin(blks)]
        if days != "All time":
            df = df[df["created"] >= pd.Timestamp.now() - pd.Timedelta(days=7 if "7" in days else 30)]
        if df.empty:
            st.info("No tickets match the filters.")
            return

        k = st.columns(5)
        kpi(k[0], "Total tickets", len(df), "in selection", "#4F46E5")
        kpi(k[1], "Open", int((df.status == "Open").sum()), "awaiting action", "#EF4444")
        kpi(k[2], "In progress", int((df.status == "In Progress").sum()), "being handled", "#F59E0B")
        kpi(k[3], "Resolved", int((df.status == "Resolved").sum()), "closed", "#10B981")
        avg = f"{df.resolution_hrs.mean():.1f} h" if df.resolution_hrs.notna().any() else "-"
        kpi(k[4], "Avg resolution", avg, f"SLA breach {df.sla_breached.mean() * 100:.0f}%", "#06B6D4")
        st.write("")

        a, b = st.columns(2)
        a.subheader("Complaints by category")
        cc = df.groupby("category").size().reset_index(name="count").sort_values("count")
        a.plotly_chart(style(px.bar(cc, x="count", y="category", orientation="h", color="category",
                                    color_discrete_sequence=PALETTE).update_layout(showlegend=False)), width="stretch")
        b.subheader("Status split")
        ss = df.groupby("status").size().reset_index(name="count")
        b.plotly_chart(style(px.pie(ss, names="status", values="count", hole=0.55, color="status",
                                    color_discrete_map=STATUS_COLORS)), width="stretch")

        c, d = st.columns(2)
        c.subheader("Raised vs resolved per day")
        raised = df.set_index("created").resample("D").size().rename("Raised")
        resolved = df.dropna(subset=["resolved"]).set_index("resolved").resample("D").size().rename("Resolved")
        trend = pd.concat([raised, resolved], axis=1).fillna(0).reset_index().rename(columns={"index": "date"})
        trend = trend.melt(id_vars=trend.columns[0], var_name="Type", value_name="Tickets")
        c.plotly_chart(style(px.line(trend, x=trend.columns[0], y="Tickets", color="Type",
                                     color_discrete_map={"Raised": "#4F46E5", "Resolved": "#10B981"}).update_layout(
            xaxis_title="")), width="stretch")
        d.subheader("Avg resolution time by category (hrs)")
        rt = df.groupby("category")["resolution_hrs"].mean().dropna().reset_index().sort_values("resolution_hrs")
        d.plotly_chart(style(px.bar(rt, x="resolution_hrs", y="category", orientation="h",
                                    color_discrete_sequence=["#7C3AED"]).update_layout(xaxis_title="hours", yaxis_title="")),
                       width="stretch")

        st.subheader("🔥 Hotspot heatmap: category × location")
        hm = df.pivot_table(index="category", columns="block", values="id", aggfunc="count", fill_value=0)
        st.plotly_chart(style(px.imshow(hm, color_continuous_scale="Purples", aspect="auto", text_auto=True), 380),
                        width="stretch")

        st.subheader("⚠️ Overdue unresolved tickets")
        overdue = df[(df.status != "Resolved") & df.sla_breached].sort_values("due")
        if overdue.empty:
            st.success("No overdue tickets. Great job!")
        else:
            st.dataframe(overdue[["ticket", "category", "block", "priority", "status", "assigned_to", "created", "due"]],
                         width="stretch", hide_index=True)
        st.download_button("⬇️ Download data (CSV)", df.to_csv(index=False), "helpdesk_tickets.csv", "text/csv")

    dashboard()


def page_admin():
    section("Ticket management", "Review new complaints, assign them to a staff team and monitor progress.")
    df = load()
    pending = df[df.status != "Resolved"].sort_values("due")
    unassigned = pending[pending.assigned_to == "Unassigned"]
    if len(unassigned):
        st.warning(f"{len(unassigned)} ticket(s) are waiting to be assigned to a staff team.")
    else:
        st.success("All unresolved tickets are assigned to a team.")
    st.dataframe(pending[["ticket", "name", "category", "block", "priority", "status", "assigned_to", "due", "description"]],
                 width="stretch", hide_index=True)

    if not pending.empty:
        with st.container(key="adminbox"):
            st.markdown("**Assign a ticket to a staff team**")
            order = list(unassigned["ticket"]) + [t for t in pending["ticket"] if t not in set(unassigned["ticket"])]
            a1_, a2_ = st.columns(2)
            as_sel = a1_.selectbox("Ticket", order, key="as_sel")
            as_team = a2_.selectbox("Assign to team", TEAMS, key="as_team")
            if st.button("Assign ticket", type="primary", key="as_btn"):
                with conn() as c:
                    c.execute("UPDATE tickets SET assigned_to=? WHERE id=?", (as_team, int(as_sel.split("-")[1])))
                st.session_state["flash"] = f"{as_sel} assigned to {as_team}."
                st.rerun()
        with st.expander("Admin override: change a ticket's status directly"):
            o1, o2 = st.columns(2)
            sel = o1.selectbox("Ticket to update", pending["ticket"], key="a_sel")
            status = o2.selectbox("New status", STATUSES, index=1, key="a_status")
            remarks = st.text_input("Remarks to student", key="a_remarks", max_chars=200,
                                    help="Required when you mark a ticket as Resolved.")
            if st.button("Update status", key="a_btn"):
                note = remarks.strip()
                if status == "Resolved" and len(note) < 3:
                    st.error("Please add a short remark for the student before marking the ticket as Resolved.")
                else:
                    resolved = datetime.now().isoformat(timespec="seconds") if status == "Resolved" else None
                    with conn() as c:
                        c.execute("UPDATE tickets SET status=?, resolved=?, remarks=? WHERE id=?",
                                  (status, resolved, note, int(sel.split("-")[1])))
                    st.session_state["flash"] = f"{sel} updated to {status}."
                    st.rerun()

    section("Staff accounts", "Staff cannot sign up themselves. Create an account for each team member here.")
    staff_df = pd.read_sql("SELECT name, email, team FROM users WHERE role='staff' ORDER BY team, name", conn())
    st.dataframe(staff_df.rename(columns={"name": "Name", "email": "Email", "team": "Team"}), width="stretch", hide_index=True)
    with st.container(key="staffbox"):
        st.markdown("**Add a staff member**")
        sn = st.session_state.get("staff_n", 0)  # bumping this empties the boxes after a successful create
        b1, b2 = st.columns(2)
        n_name = b1.text_input("Full name", key=f"n_name_{sn}", max_chars=50)
        n_email = b2.text_input("Email", key=f"n_email_{sn}", max_chars=100)
        n_team = b1.selectbox("Team", TEAMS, key=f"n_team_{sn}")
        n_pw = b2.text_input("Temporary password", type="password", key=f"n_pw_{sn}", max_chars=64,
                             help="8+ characters with uppercase, lowercase, a number and a special character.")
        if st.button("Create staff account", type="primary", key="n_btn"):
            em = n_email.strip().lower()
            if not (n_name.strip() and em and n_pw):
                st.error("Please fill in name, email and password.")
            elif validate_name(n_name):
                st.error(validate_name(n_name))
            elif not valid_email(em):
                st.error("Please enter a valid email address.")
            elif validate_password(n_pw, em):
                st.error("Password is too weak. It still needs: " + ", ".join(validate_password(n_pw, em)) + ".")
            else:
                err = create_user(" ".join(n_name.split()), em, n_pw, role="staff", team=n_team)
                if err:
                    st.error(err)
                else:
                    st.session_state["staff_n"] = sn + 1
                    st.session_state["flash"] = f"Staff account created for {em} ({n_team})."
                    st.rerun()
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))


# ---------- Staff pages ----------
def page_staff_work():
    team = user["team"]
    section(f"Tickets assigned to {team}", "Start work on a ticket, then mark it Resolved with a remark for the student.")
    df = load()
    mine = df[(df.assigned_to == team) & (df.status != "Resolved")].sort_values("due")
    if "flash_staff" in st.session_state:
        st.success(st.session_state.pop("flash_staff"))
    if mine.empty:
        st.info("No active tickets are assigned to your team right now.")
        return
    shown = mine.assign(overdue=mine["sla_breached"].map({True: "Yes", False: "No"}))
    st.dataframe(shown[["ticket", "category", "block", "priority", "status", "created", "due", "overdue", "description"]],
                 width="stretch", hide_index=True)
    with st.container(key="staffwork"):
        st.markdown("**Update a ticket**")
        w1, w2 = st.columns(2)
        sel = w1.selectbox("Ticket", mine["ticket"], key="st_sel")
        new_status = w2.selectbox("New status", ["In Progress", "Resolved"], key="st_status")
        note = st.text_input("Remarks to student", key="st_remarks", max_chars=200,
                             help="Required when you mark a ticket as Resolved.")
        if st.button("Update ticket", type="primary", key="st_btn"):
            note = note.strip()
            if new_status == "Resolved" and len(note) < 3:
                st.error("Please add a short remark for the student before marking the ticket as Resolved.")
            else:
                resolved = datetime.now().isoformat(timespec="seconds") if new_status == "Resolved" else None
                with conn() as c:  # staff can only touch tickets assigned to their own team
                    c.execute("UPDATE tickets SET status=?, resolved=?, remarks=? WHERE id=? AND assigned_to=?",
                              (new_status, resolved, note, int(sel.split("-")[1]), team))
                st.session_state["flash_staff"] = f"{sel} updated to {new_status}."
                st.rerun()


def page_staff_history():
    team = user["team"]
    section("Resolved by your team", "Everything your team has completed.")
    df = load()
    done = df[(df.assigned_to == team) & (df.status == "Resolved")].sort_values("resolved", ascending=False)
    if done.empty:
        st.info("Nothing resolved yet. Completed tickets will appear here.")
        return
    m1, m2, m3 = st.columns(3)
    kpi(m1, "Resolved", len(done), "by your team", "#10B981")
    kpi(m2, "Avg resolution", f"{done.resolution_hrs.mean():.1f} h", "from raised to resolved", "#06B6D4")
    kpi(m3, "Within target", f"{(1 - done.sla_breached.mean()) * 100:.0f}%", "resolved before due time", "#4F46E5")
    st.write("")
    out = done.assign(resolution_hrs=done["resolution_hrs"].round(1))
    st.dataframe(out[["ticket", "category", "block", "priority", "created", "resolved", "resolution_hrs", "remarks"]],
                 width="stretch", hide_index=True)


# ---------- App ----------
init_db()
if "user" not in st.session_state:
    auth_page()
    st.stop()

user = st.session_state["user"]
is_admin = user["role"] == "admin"
is_staff = user["role"] == "staff"
role_label = user["role"] + (f" · {user['team']}" if is_staff and user.get("team") else "")

st.markdown(APP_CSS.replace("__IMG__", hero_b64()), unsafe_allow_html=True)
with st.container(key="navbar"):
    n1, n2, n3 = st.columns([3, 4, 1.2])
    n1.markdown('<div class="nav-brand"><div class="nb-logo">🎫</div><div><b>Smart Campus Helpdesk</b>'
                '<small>CHRIST (Deemed to be University)</small></div></div>', unsafe_allow_html=True)
    n2.markdown(f'<div class="nav-right"><span class="userchip">👤 {html.escape(user["name"])} '
                f'<span class="role">{html.escape(role_label)}</span><span class="em">{html.escape(user["email"])}</span></span></div>',
                unsafe_allow_html=True)
    if n3.button("Logout", key="logout", width="stretch"):
        st.session_state.pop("user", None)
        st.rerun()

all_df = load()
if is_admin:
    open_n = int((all_df.status == "Open").sum())
    prog_n = int((all_df.status == "In Progress").sum())
    late_n = int(((all_df.status != "Resolved") & all_df.sla_breached).sum())
    unas_n = int(((all_df.status != "Resolved") & (all_df.assigned_to == "Unassigned")).sum())
    hero("ADMIN CONSOLE", "Helpdesk control centre",
         "Assign new complaints to staff teams, monitor live analytics and make sure nothing breaches its target time.",
         [("Total tickets", len(all_df)), ("Unassigned", unas_n), ("Open", open_n), ("In progress", prog_n), ("Overdue", late_n)])
    t_dash, t_admin = st.tabs(["📊 Live Dashboard", "🛠️ Admin Panel"])
    with t_dash:
        page_dashboard()
    with t_admin:
        page_admin()
elif is_staff:
    team_df = all_df[all_df["assigned_to"] == user["team"]]
    active = team_df[team_df.status != "Resolved"]
    hero("STAFF PORTAL", f"{html.escape(str(user['team']))}: your work queue",
         "See the complaints the admin has assigned to your team, update their progress and resolve them before the target time.",
         [("Active tickets", len(active)), ("In progress", int((active.status == "In Progress").sum())),
          ("Overdue", int(active.sla_breached.sum())), ("Resolved", int((team_df.status == "Resolved").sum()))])
    t_work, t_hist = st.tabs(["📥 Assigned Tickets", "✅ Resolved History"])
    with t_work:
        page_staff_work()
    with t_hist:
        page_staff_history()
else:
    mine_df = all_df[all_df["email"] == user["email"]]
    first = html.escape(user["name"].split()[0])
    hero("STUDENT PORTAL", f"Hi {first}, how can we help today?",
         "Raise a complaint in seconds and follow it until it is resolved. Every ticket gets a target resolution time.",
         [("My tickets", len(mine_df)), ("Open", int((mine_df.status != "Resolved").sum())),
          ("Resolved", int((mine_df.status == "Resolved").sum()))])
    t_raise, t_track = st.tabs(["📝 Raise Complaint", "🔍 Track Ticket"])
    with t_raise:
        page_raise()
    with t_track:
        page_track()

st.markdown('<div class="footer">© Smart Campus Helpdesk · CHRIST (Deemed to be University) · MCA411-2 Component 3</div>',
            unsafe_allow_html=True)
