import streamlit as st
import pandas as pd
import plotly.express as px
import joblib
from pathlib import Path
from uuid import uuid4
import json
from datetime import datetime

# VEYRA indicative pricing benchmark (SBP KIBOR offer rate snapshot)
KIBOR_1Y_OFFER = 12.95
KIBOR_REFERENCE_DATE = "16 December 2026"
RISK_PREMIUMS = {"A": 3.0, "B": 4.0, "C": 5.0, "D": 7.0, "E": 9.0}
REPAYMENT_TERMS = [3, 6, 12, 18, 24, 36]

# --------------------------------------------------
# VEYRA — P2P FINANCING PLATFORM
# --------------------------------------------------

st.set_page_config(
    page_title="VEYRA | Finance, Reimagined",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- DESIGN SYSTEM -------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');
.stApp {font-family:'DM Sans',sans-serif;}
h1,h2,h3,h4 {font-family:'DM Sans',sans-serif;letter-spacing:-.6px;}
p,li,label,.stMarkdown,[data-testid="stCaptionContainer"] {font-size:1.02rem;line-height:1.6;}
.hero-title {font-family:'Playfair Display',serif;font-size:clamp(42px,5vw,72px);line-height:1.08;text-align:center;background:linear-gradient(100deg,#8372B8,#C58EAA,#78AFA0);-webkit-background-clip:text;-webkit-text-fill-color:transparent;padding:16px 0;}
.hero-subtitle {text-align:center;font-size:19px;line-height:1.6;opacity:.82;margin:0 auto 26px;max-width:850px;}
.section-label {color:#9585C4;font-weight:800;letter-spacing:2px;font-size:13px;text-transform:uppercase;}
.stButton>button {border-radius:12px;min-height:43px;font-size:1rem;font-weight:700;transition:all .2s ease;}
.stButton>button:hover {transform:translateY(-2px);box-shadow:0 7px 20px rgba(131,114,184,.2);}
[data-testid="stSidebar"] {border-right:1px solid rgba(131,114,184,.2);}
div[data-testid="stMetric"] {padding:16px;border-radius:14px;}
div[data-testid="stMetricValue"] {font-size:1.75rem;font-weight:750;}
div[data-testid="stMetricLabel"] {font-size:.98rem;font-weight:600;}
.stTextInput input,.stNumberInput input,.stSelectbox div {font-size:1rem;}
div[data-testid="stExpander"] {border-radius:12px;}
.role-card {padding:18px;border:1px solid rgba(131,114,184,.25);border-radius:16px;background:linear-gradient(135deg,rgba(131,114,184,.10),rgba(166,201,182,.10));}
.small-note {font-size:.9rem;opacity:.8;}
</style>
""", unsafe_allow_html=True)

# ---------------- MODEL LOADING -------------------

@st.cache_resource
def load_credit_model():
    model_path = Path("veyra_credit_model.joblib")
    if model_path.exists():
        return joblib.load(model_path)
    return None

model_bundle = load_credit_model()

# ---------------- SESSION DATA ---------------------

if "applications" not in st.session_state:
    st.session_state.applications = []
if "investments" not in st.session_state:
    st.session_state.investments = []
if "theme" not in st.session_state:
    st.session_state.theme = "Light"
if "role" not in st.session_state:
    st.session_state.role = "Borrower"
if "lender_name" not in st.session_state:
    st.session_state.lender_name = "Lender"
if "lender_id" not in st.session_state:
    st.session_state.lender_id = "LENDER-001"
if "borrower_id" not in st.session_state:
    st.session_state.borrower_id = "BORROWER-001"
if "latest_assessment" not in st.session_state:
    st.session_state.latest_assessment = None
if "resume_application_id" not in st.session_state:
    st.session_state.resume_application_id = None

# ---------------- THEME ----------------------------
# Read the choice before generating the CSS. This prevents the one-rerun theme lag.
st.sidebar.markdown("# ✦ VEYRA")
st.sidebar.caption("FINANCE, REIMAGINED")
st.sidebar.divider()
st.session_state.theme = st.sidebar.selectbox(
    "Theme", ["Light", "Dark"],
    index=0 if st.session_state.theme == "Light" else 1,
    key="veyra_theme_selector"
)

if st.session_state.theme == "Dark":
    theme_css = """
    <style>
    .stApp{background:#09090F;color:#F1ECF7}
    [data-testid="stSidebar"]{background:#15121F}
    [data-testid="stHeader"]{background:rgba(9,9,15,.94)}
    .stApp,.stApp p,.stApp label,.stApp span,.stApp li,[data-testid="stMarkdownContainer"]{color:#F1ECF7}
    [data-testid="stCaptionContainer"]{color:#C7BDD5}
    div[data-testid="stMetric"]{background:#211B2D;border:1px solid #3B2C50}
    div[data-testid="stMetricLabel"]{color:#D0C5DE}
    div[data-testid="stMetricValue"]{color:#F5EFFB}
    .stTextInput input,.stNumberInput input,[data-baseweb="select"]>div{background:#211B2D;color:#F1ECF7}
    div[data-testid="stExpander"]{background:#191522;border-color:#49375F}
    [data-baseweb="popover"],[role="listbox"]{background:#211B2D!important;color:#F1ECF7!important}
    [role="option"],[data-baseweb="menu"] li{color:#F1ECF7!important}
    [role="option"]:hover{background:#49375F!important}
    </style>"""
else:
    theme_css = """
    <style>
    /* LIGHT THEME ONLY: enforce readable dark text on pale surfaces. */
    .stApp{background:#F4F1F8;color:#30283D}
    [data-testid="stSidebar"]{background:#EAE4F1}
    [data-testid="stHeader"]{background:rgba(244,241,248,.96)}
    .stApp,.stApp p,.stApp label,.stApp span,.stApp li,.stApp small,
    [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] *,
    [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *,
    [data-testid="stRadio"] label, [data-testid="stCheckbox"] label,
    [data-testid="stExpander"] summary, [data-testid="stExpander"] summary *,
    [data-testid="stTabs"] button, [data-testid="stTable"] *,
    [data-testid="stDataFrame"] *, .stSelectbox label, .stTextInput label,
    .stNumberInput label, .stSlider label, .stDateInput label {color:#30283D!important}
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] *{color:#62586F!important}
    div[data-testid="stMetric"]{background:#FFFFFF;border:1px solid #E2DAEB}
    div[data-testid="stMetricLabel"],div[data-testid="stMetricLabel"] *{color:#62586F!important}
    div[data-testid="stMetricValue"],div[data-testid="stMetricValue"] *{color:#30283D!important}
    .stTextInput input,.stNumberInput input,.stTextArea textarea,
    [data-baseweb="select"]>div,[data-baseweb="input"]>div,
    [data-baseweb="textarea"]>div{background:#FFFFFF!important;color:#30283D!important;-webkit-text-fill-color:#30283D!important}
    .stTextInput input::placeholder,.stNumberInput input::placeholder,
    .stTextArea textarea::placeholder{color:#776D82!important;opacity:1!important}
    div[data-testid="stExpander"]{background:#FFFFFF;border-color:#E2DAEB}
    [data-baseweb="popover"],[role="listbox"],[data-baseweb="menu"]{background:#FFFFFF!important;color:#30283D!important}
    [role="option"], [data-baseweb="menu"] li, [role="option"] *, [data-baseweb="menu"] li *{color:#30283D!important}
    [role="option"]:hover{background:#EEE8F5!important}
    .stButton>button,.stDownloadButton>button{color:#30283D!important}
    [data-testid="stAlert"] *, [data-testid="stNotification"] *{color:inherit}
    [data-testid="stStatusWidget"] *{color:#30283D!important}
    </style>"""
st.markdown(theme_css, unsafe_allow_html=True)

# ---------------- HELPERS --------------------------

def get_grade(pd_value):
    if pd_value <= 0.03:
        return "A"
    elif pd_value <= 0.07:
        return "B"
    elif pd_value <= 0.15:
        return "C"
    elif pd_value <= 0.25:
        return "D"
    return "E"

def money(value):
    return f"Rs. {value:,.0f}"

def annual_rate_for_grade(grade):
    """Indicative fixed annual rate: 1Y KIBOR offer + VEYRA risk premium."""
    return KIBOR_1Y_OFFER + RISK_PREMIUMS.get(grade, RISK_PREMIUMS["E"])

def monthly_installment(principal, annual_rate, months):
    """Reducing-balance EMI calculation."""
    if months <= 0:
        return 0.0
    monthly_rate = annual_rate / 1200
    if monthly_rate == 0:
        return principal / months
    factor = (1 + monthly_rate) ** months
    return principal * monthly_rate * factor / (factor - 1)

def lender_owns_allocation(item):
    if item.get("lender_id") is not None:
        return item.get("lender_id") == st.session_state.lender_id
    # Backward compatibility for allocations created before lender IDs were added.
    return item.get("lender", "Lender") == st.session_state.lender_name

def borrower_owns_application(app):
    return app.get("borrower_id", "BORROWER-001") == st.session_state.borrower_id

def heading(label, title, description=""):
    st.markdown(f'<p class="section-label">{label}</p>', unsafe_allow_html=True)
    st.title(title)
    if description:
        st.caption(description)

def total_allocated(application_id):
    return sum(
        item["amount"] for item in st.session_state.investments
        if item["application_id"] == application_id
    )

def application_status_label(application):
    return application.get("status", "Submitted")

def applications_df(applications):
    if not applications:
        return pd.DataFrame()
    rows = []
    for a in applications:
        allocated = total_allocated(a["id"])
        rows.append({
            "Business": a["business"],
            "Legal structure": a["legal_structure"],
            "Industry": a["category"],
            "Location": a["city"],
            "Requested": a["amount"],
            "Allocated": allocated,
            "Remaining": max(a["amount"] - allocated, 0),
            "Risk grade": a.get("grade") or "Pending",
            "Default probability": f"{a['pd']:.1%}" if a.get("pd") is not None else "Pending",
            "Status": a["status"]
        })
    return pd.DataFrame(rows)

def show_business_financials(application):
    c1, c2, c3 = st.columns(3)
    c1.metric("Monthly revenue", money(application["revenue"]))
    c2.metric("Monthly operating expenses", money(application["expenses"]))
    c3.metric("Cash available after commitments", money(application["cash_flow"]))
    if application.get("dscr") is not None:
        st.metric("Debt service coverage ratio", f"{application['dscr']:.2f}x")
    else:
        st.metric("Debt service coverage ratio", "Not applicable")
    st.caption(
        "Financial figures are applicant-provided. The cash-availability calculation "
        "deducts operating expenses, existing debt payments and the relevant owner, "
        "partner or company distributions entered in the application."
    )

# ---------------- SIDEBAR / ROLE -------------------

with st.sidebar:
    st.markdown("**Choose your experience**")
    role = st.radio(
        "I am using VEYRA as a",
        ["Borrower", "Lender", "Platform Administration"],
        index=["Borrower", "Lender", "Platform Administration"].index(st.session_state.role),
        key="role_selector",
        label_visibility="collapsed"
    )
    st.session_state.role = role

    if role == "Borrower":
        pages = ["Dashboard", "Apply for Financing", "My Financing", "Credit Intelligence"]
    elif role == "Lender":
        pages = ["Dashboard", "Marketplace", "My Portfolio", "Risk Insights"]
    else:
        pages = ["Platform Overview", "Applications", "Marketplace Monitoring", "Credit Intelligence", "Analytics"]

    page = st.radio("NAVIGATION", pages, key=f"nav_{role}")

    st.divider()
    if role == "Borrower":
        st.session_state.borrower_id = st.text_input(
            "Demo borrower account ID", value=st.session_state.borrower_id,
            help="Prototype account identifier used to keep borrower applications separate in this session. This is not secure login authentication."
        ).strip() or "BORROWER-001"
    elif role == "Lender":
        st.session_state.lender_name = st.text_input(
            "Lender display name", value=st.session_state.lender_name,
            help="Display name for this lender profile."
        )
        st.session_state.lender_id = st.text_input(
            "Demo lender account ID", value=st.session_state.lender_id,
            help="Use a different account ID for each demo lender to keep portfolios separate. This is not secure login authentication."
        ).strip() or "LENDER-001"

    st.divider()
    with st.expander("Backup & Restore", expanded=False):
        backup_payload = {
            "format": "veyra_backup", "version": 1,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "applications": st.session_state.applications,
            "investments": st.session_state.investments,
            "lender_name": st.session_state.lender_name,
            "lender_id": st.session_state.lender_id,
            "borrower_id": st.session_state.borrower_id
        }
        backup_bytes = json.dumps(backup_payload, indent=2, ensure_ascii=False).encode("utf-8")
        st.download_button(
            "Download platform backup", backup_bytes,
            file_name=f"veyra_backup_{datetime.now():%Y%m%d_%H%M%S}.json",
            mime="application/json", use_container_width=True,
            help="Saves applications and allocation records from this session to a JSON file."
        )
        restore_file = st.file_uploader("Restore from backup", type=["json"], key="veyra_restore_upload",
                                        help="Choose a JSON backup previously exported from VEYRA.")
        confirm_restore = st.checkbox("I understand this will replace current session data.", key="veyra_confirm_restore")
        if st.button("Restore backup", disabled=(restore_file is None or not confirm_restore), use_container_width=True):
            try:
                payload = json.loads(restore_file.getvalue().decode("utf-8"))
                if not isinstance(payload, dict):
                    raise ValueError("The backup file must contain a JSON object.")
                if payload.get("format") != "veyra_backup" or payload.get("version") != 1:
                    raise ValueError("This file is not a supported VEYRA backup.")
                apps = payload.get("applications")
                investments = payload.get("investments")
                if not isinstance(apps, list) or not isinstance(investments, list):
                    raise ValueError("The backup is missing application or allocation records.")
                app_ids = [a.get("id") for a in apps if isinstance(a, dict)]
                if len(app_ids) != len(apps) or len(app_ids) != len(set(app_ids)) or any(not x for x in app_ids):
                    raise ValueError("The backup contains invalid or duplicate application IDs.")
                if any(not isinstance(i, dict) or i.get("application_id") not in app_ids or
                       not isinstance(i.get("amount"), (int, float)) or i.get("amount") < 0
                       for i in investments):
                    raise ValueError("The backup contains invalid allocation records.")
                required = {"business", "amount", "status", "legal_structure", "category", "city"}
                if any(not required.issubset(a.keys()) or not isinstance(a.get("amount"), (int, float)) or a.get("amount") < 0 for a in apps):
                    raise ValueError("One or more applications are missing required fields or contain an invalid amount.")
                st.session_state.applications = apps
                st.session_state.investments = investments
                st.session_state.lender_name = str(payload.get("lender_name", "Lender"))
                st.session_state.lender_id = str(payload.get("lender_id", "LENDER-001"))
                st.session_state.borrower_id = str(payload.get("borrower_id", "BORROWER-001"))
                st.session_state.latest_assessment = None
                st.success("Backup restored successfully.")
                st.rerun()
            except (json.JSONDecodeError, UnicodeDecodeError, ValueError, TypeError, KeyError, AttributeError) as exc:
                st.error(f"Could not restore backup: {exc}")
        st.caption("Backups contain business and financial information. Store them securely. Data is not automatically saved between sessions.")

    st.caption("SMARTER FINANCIAL CONNECTIONS")
    st.caption("© 2026 VEYRA")

# ==================================================
# BORROWER EXPERIENCE
# ==================================================

if role == "Borrower":
    st.caption(f"Demo borrower account: {st.session_state.borrower_id}. Only applications assigned to this demo ID are shown in Borrower Space.")

    if page == "Dashboard":
        st.markdown('<div class="hero-title">Your ambition.<br>Our intelligence.</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-subtitle">A financing experience designed around your business, its needs and its financial profile.</div>', unsafe_allow_html=True)

        mine = [a for a in st.session_state.applications if borrower_owns_application(a)]
        st.markdown("### Your financing overview")
        c1, c2, c3 = st.columns(3)
        c1.metric("Applications submitted", len(mine))
        c2.metric("Funding requested", money(sum(a["amount"] for a in mine)))
        c3.metric("Funding received through allocations", money(sum(total_allocated(a["id"]) for a in mine)))

        st.divider()
        st.subheader("Your next steps")
        st.markdown("""
        1. **Apply:** Tell us about your business, legal structure and financing needs.
        2. **Review:** VEYRA creates a credit-risk profile and financial summary.
        3. **Marketplace:** Applications that meet listing criteria can be reviewed by lenders.
        4. **Track:** Follow funding progress and financing details from My Financing.
        """)
        st.info("Use **Apply for Financing** in the sidebar to submit a business application.")
        if mine:
            st.subheader("Your applications")
            for a in mine:
                allocated = total_allocated(a["id"])
                st.markdown(f"**{a['business']}** · {a['legal_structure']} · {a['status']}")
                st.progress(min(allocated / a["amount"], 1.0) if a["amount"] else 0)
                st.caption(f"{money(allocated)} allocated of {money(a['amount'])} requested")

    elif page == "Apply for Financing":
        heading("BORROWER SPACE", "Apply for business financing",
                "Provide accurate business and financial information so your request can be assessed.")

        if model_bundle is None:
            st.error("The credit model file is missing. Check that veyra_credit_model.joblib is in the repository.")
        else:
            resume_app = next((a for a in st.session_state.applications if a["id"] == st.session_state.resume_application_id), None)
            if resume_app:
                st.info(f"Completing the credit profile for **{resume_app['business']}**. Your saved business details will be carried forward.")
                if st.button("Start a new application instead"):
                    st.session_state.resume_application_id = None
                    st.rerun()
                application_mode = "Advanced application"
            else:
                application_mode = st.radio(
                    "Choose application path", ["Easy application", "Advanced application"],
                    horizontal=True, help="Easy saves your business and financial details first. Advanced also collects the full credit-model profile required for a risk assessment."
                )
            st.info("The credit model requires all 20 profile fields before it can calculate a risk result. Easy applications are saved as drafts until those details are completed.")
            with st.form("borrower_form", clear_on_submit=False):
                st.subheader("1. Business identity")

                business_name = st.text_input("Business / trading name", value=resume_app.get("business", "") if resume_app else "")
                legal_structure = st.selectbox(
                    "Legal business structure",
                    ["Sole proprietorship", "Partnership", "Private limited company", "Single-member company"],
                    index=["Sole proprietorship", "Partnership", "Private limited company", "Single-member company"].index(resume_app["legal_structure"]) if resume_app and resume_app.get("legal_structure") in ["Sole proprietorship", "Partnership", "Private limited company", "Single-member company"] else 0,
                    help="Choose the legal form under which the business operates."
                )
                category = st.selectbox(
                    "Industry / business category",
                    ["Retail", "Online business", "Food", "Services", "Manufacturing", "Clothing", "Agriculture", "Other"],
                    index=["Retail", "Online business", "Food", "Services", "Manufacturing", "Clothing", "Agriculture", "Other"].index(resume_app["category"]) if resume_app and resume_app.get("category") in ["Retail", "Online business", "Food", "Services", "Manufacturing", "Clothing", "Agriculture", "Other"] else 0,
                    help="Select the main activity that generates business revenue."
                )
                city = st.selectbox("Business location", ["Lahore", "Karachi", "Islamabad", "Faisalabad", "Other"], index=["Lahore", "Karachi", "Islamabad", "Faisalabad", "Other"].index(resume_app["city"]) if resume_app and resume_app.get("city") in ["Lahore", "Karachi", "Islamabad", "Faisalabad", "Other"] else 0)
                business_age = st.number_input("Years in operation", 0, 100, int(resume_app.get("business_age", 2)) if resume_app else 2, help="How long the business has been operating.")
                registration_status = st.selectbox(
                    "Business registration status",
                    ["Registered", "Not registered", "Registration in process", "Not sure"],
                    index=["Registered", "Not registered", "Registration in process", "Not sure"].index(resume_app["registration_status"]) if resume_app and resume_app.get("registration_status") in ["Registered", "Not registered", "Registration in process", "Not sure"] else 0
                )

                if legal_structure == "Sole proprietorship":
                    owner_count = 1
                    st.caption("Sole proprietorship: the business is owned by one individual. Business and personal finances should be clearly distinguished.")
                    owner_drawings = st.number_input("Owner's monthly drawings from the business (Rs.)", min_value=0, value=int(resume_app.get("owner_drawings", 0)) if resume_app else 0, step=1000, help="Money regularly withdrawn by the owner for personal use. Keep this separate from operating expenses.")
                    structure_detail = "One owner"
                elif legal_structure == "Partnership":
                    owner_count = st.number_input("Number of partners", min_value=2, max_value=50, value=int(resume_app.get("owner_count", 2)) if resume_app else 2)
                    st.caption("Partnership: enter total regular partner drawings or distributions paid from business funds.")
                    owner_drawings = st.number_input("Combined monthly partner drawings (Rs.)", min_value=0, value=int(resume_app.get("owner_drawings", 0)) if resume_app else 0, step=1000, help="Total regular drawings or distributions paid to all partners each month.")
                    structure_detail = f"{owner_count} partners"
                else:
                    owner_count = st.number_input("Number of shareholders / members", min_value=1, max_value=500, value=int(resume_app.get("owner_count", 1)) if resume_app else 1)
                    st.caption("Company: enter regular distributions to shareholders or members separately from operating expenses.")
                    owner_drawings = st.number_input("Monthly shareholder / member distributions (Rs.)", min_value=0, value=int(resume_app.get("owner_drawings", 0)) if resume_app else 0, step=1000, help="Regular distributions paid to shareholders or members, separate from operating expenses.")
                    structure_detail = f"{owner_count} shareholders / members"

                st.divider()
                st.subheader("2. Business financial information")
                c1, c2 = st.columns(2)
                with c1:
                    monthly_revenue = st.number_input("Average monthly business revenue (Rs.)", min_value=0, value=int(resume_app.get("revenue", 180000)) if resume_app else 180000, step=5000, help="Total average sales or service income per month, before expenses.")
                    monthly_expenses = st.number_input("Monthly operating expenses (excluding debt payments and distributions) (Rs.)", min_value=0, value=int(resume_app.get("expenses", 115000)) if resume_app else 115000, step=5000, help="Regular running costs such as rent, salaries, utilities and supplies. Do not include loan payments or owner distributions here.")
                with c2:
                    existing_debt = st.number_input("Monthly existing business debt payments (Rs.)", min_value=0, value=int(resume_app.get("debt", 10000)) if resume_app else 10000, step=1000, help="Total monthly repayments on existing business loans or financing.")
                    loan_amount = st.number_input("Requested financing amount (Rs.)", min_value=1000, value=int(resume_app.get("amount", 100000)) if resume_app else 100000, step=5000, help="The total amount your business is requesting through VEYRA.")

                loan_purpose = st.selectbox("Purpose of financing", ["Inventory", "Equipment", "Business expansion", "Working capital", "Technology", "Other"], index=["Inventory", "Equipment", "Business expansion", "Working capital", "Technology", "Other"].index(resume_app["purpose"]) if resume_app and resume_app.get("purpose") in ["Inventory", "Equipment", "Business expansion", "Working capital", "Technology", "Other"] else 0)
                preferred_term_months = st.selectbox(
                    "Preferred repayment duration", REPAYMENT_TERMS,
                    index=REPAYMENT_TERMS.index(resume_app.get("preferred_term_months", 12)) if resume_app and resume_app.get("preferred_term_months", 12) in REPAYMENT_TERMS else 2,
                    format_func=lambda x: f"{x} months",
                    help="Your preferred repayment period. The lender can review and agree on the final duration."
                )

                if application_mode == "Advanced application":
                    st.divider()
                    st.subheader("3. Applicant credit profile")
                    st.caption("These fields are inputs to VEYRA's current credit model. They are based on the model's original consumer-credit dataset and are not a substitute for verified SME credit records.")

                    c1, c2 = st.columns(2)
                    with c1:
                        checking_status = st.selectbox("Checking account status", ["<0", "0<=X<200", ">=200", "no checking"], format_func=lambda x: {"<0": "Overdrawn (below 0)", "0<=X<200": "Low balance (0 to 199)", ">=200": "Balance of 200 or more", "no checking": "No checking account"}[x], help="Choose the category that best matches the applicant's checking account in the source credit profile.")
                        duration = st.number_input("Previous credit duration (months)", 4, 72, 12)
                        credit_history = st.selectbox("Credit history", ["critical/other existing credit", "existing paid", "delayed previously", "all paid", "no credits/all paid"], format_func=lambda x: {"critical/other existing credit": "Problematic or other existing credit", "existing paid": "Existing credit repaid", "delayed previously": "Payments delayed in the past", "all paid": "All previous credits repaid", "no credits/all paid": "No previous credit / all paid"}[x], help="Choose the closest description of the applicant's past credit repayment record.")
                        purpose = st.selectbox("Previous credit purpose", ["radio/tv", "education", "furniture/equipment", "new car", "used car", "domestic appliance", "repairs", "business", "vacation/others", "retraining"], format_func=lambda x: {"radio/tv": "Electronics", "education": "Education", "furniture/equipment": "Furniture or equipment", "new car": "New car", "used car": "Used car", "domestic appliance": "Home appliance", "repairs": "Repairs", "business": "Business", "vacation/others": "Travel or other", "retraining": "Professional training"}[x])
                        credit_amount = st.number_input("Previous credit amount", 250, 20000, 3000)
                        savings_status = st.selectbox("Savings category", ["no known savings", "<100", "100<=X<500", "500<=X<1000", ">=1000"], format_func=lambda x: {"no known savings": "No known savings", "<100": "Below 100", "100<=X<500": "100 to 499", "500<=X<1000": "500 to 999", ">=1000": "1,000 or more"}[x], help="Select the savings band that matches the applicant's available savings.")
                        employment = st.selectbox("Employment duration", ["unemployed", "<1", "1<=X<4", "4<=X<7", ">=7"], format_func=lambda x: {"unemployed": "Currently unemployed", "<1": "Less than 1 year", "1<=X<4": "1 to 3 years", "4<=X<7": "4 to 6 years", ">=7": "7 years or more"}[x], help="Select how long the applicant has been in their current employment.")
                        installment_commitment = st.selectbox("Monthly instalment level (1–4)", [1, 2, 3, 4], format_func=lambda x: {1: "Level 1 — lower", 2: "Level 2", 3: "Level 3", 4: "Level 4 — higher"}[x], help="This is the original model's 1–4 category, not a rupee amount.")
                        personal_status = st.selectbox("Personal status", ["male single", "female div/dep/mar", "male div/sep", "male mar/wid"], format_func=lambda x: {"male single": "Single", "female div/dep/mar": "Female — divorced / dependent / married", "male div/sep": "Male — divorced / separated", "male mar/wid": "Male — married / widowed"}[x], help="This is a legacy demographic category in the source dataset; it is not a business characteristic.")
                        other_parties = st.selectbox("Other parties", ["none", "co applicant", "guarantor"])
                    with c2:
                        residence_since = st.selectbox("Years at current residence", [1, 2, 3, 4], format_func=lambda x: {1: "Less than 1 year", 2: "1 to 3 years", 3: "4 to 6 years", 4: "7 years or more"}[x])
                        property_magnitude = st.selectbox("Property category", ["real estate", "life insurance", "car", "no known property"])
                        age = st.number_input("Applicant age", 18, 100, 30)
                        other_payment_plans = st.selectbox("Other payment plans", ["none", "bank", "stores"])
                        housing = st.selectbox("Housing", ["own", "rent", "for free"])
                        existing_credits = st.selectbox("Existing credit accounts", [1, 2, 3, 4], format_func=lambda x: "4 or more accounts" if x == 4 else f"{x} account" if x == 1 else f"{x} accounts")
                        job = st.selectbox("Employment category", ["skilled", "unskilled resident", "unskilled non-resident", "high qualif/self emp"], format_func=lambda x: {"skilled": "Skilled employee", "unskilled resident": "General / unskilled employee", "unskilled non-resident": "Non-resident worker", "high qualif/self emp": "Highly qualified / self-employed"}[x], help="These are the original employment groups used by the model. Select the closest matching category.")
                        num_dependents = st.selectbox("Number of dependents", [1, 2], format_func=lambda x: "1 dependent" if x == 1 else "2 or more dependents", help="The source model groups dependents into these two categories.")
                        own_telephone = st.selectbox("Telephone", ["yes", "none"])
                        foreign_worker = st.selectbox("Foreign worker category", ["yes", "no"], format_func=lambda x: "Yes" if x == "yes" else "No", help="This field comes from the original consumer-credit dataset and may not map cleanly to SME assessment.")

                submit_label = "Save application and continue later" if application_mode == "Easy application" else "Submit application and assess"
                submitted = st.form_submit_button(submit_label, use_container_width=True)

            if submitted:
                operating_surplus = monthly_revenue - monthly_expenses
                cash_flow = operating_surplus - existing_debt - owner_drawings
                if not business_name.strip():
                    st.error("Please enter your business name.")
                elif monthly_expenses + existing_debt + owner_drawings > monthly_revenue:
                    st.error("Your entered expenses, debt payments and drawings/distributions exceed monthly revenue. Please review the figures.")
                else:
                    dscr = (operating_surplus / existing_debt) if existing_debt > 0 else None
                    base_app = {
                        "id": resume_app["id"] if resume_app else str(uuid4())[:8],
                        "borrower_id": resume_app.get("borrower_id", st.session_state.borrower_id) if resume_app else st.session_state.borrower_id,
                        "business": business_name.strip(), "legal_structure": legal_structure,
                        "structure_detail": structure_detail, "owner_count": int(owner_count), "registration_status": registration_status,
                        "category": category, "city": city, "business_age": int(business_age),
                        "owner_drawings": int(owner_drawings), "amount": int(loan_amount),
                        "purpose": loan_purpose, "preferred_term_months": int(preferred_term_months), "revenue": int(monthly_revenue),
                        "expenses": int(monthly_expenses), "debt": int(existing_debt),
                        "cash_flow": int(cash_flow), "operating_surplus": int(operating_surplus),
                        "dscr": dscr
                    }
                    if application_mode == "Easy application":
                        base_app.update({"pd": None, "grade": None, "status": "Awaiting credit profile", "model_inputs": None})
                        if resume_app:
                            resume_app.update(base_app)
                            app = resume_app
                        else:
                            app = base_app
                            st.session_state.applications.append(app)
                        st.session_state.resume_application_id = app["id"]
                        st.success("Your application details have been saved.")
                        st.info("Next, choose **Advanced application** to complete the credit profile. No risk grade or marketplace listing is created until all required model fields are provided.")
                        st.write(f"**Application status:** {app['status']}")
                    else:
                        model_input = pd.DataFrame([{
                            "checking_status": checking_status, "duration": duration,
                            "credit_history": credit_history, "purpose": purpose,
                            "credit_amount": credit_amount, "savings_status": savings_status,
                            "employment": employment, "installment_commitment": installment_commitment,
                            "personal_status": personal_status, "other_parties": other_parties,
                            "residence_since": residence_since, "property_magnitude": property_magnitude,
                            "age": age, "other_payment_plans": other_payment_plans,
                            "housing": housing, "existing_credits": existing_credits,
                            "job": job, "num_dependents": num_dependents,
                            "own_telephone": own_telephone, "foreign_worker": foreign_worker
                        }])[model_bundle["features"]]
                        probability = float(model_bundle["model"].predict_proba(model_input)[0][1])
                        grade = get_grade(probability)
                        base_app.update({
                            "pd": probability, "grade": grade,
                            "status": "Listed" if grade in ["A", "B", "C", "D"] else "Additional review",
                            "model_inputs": model_input.iloc[0].to_dict()
                        })
                        if resume_app:
                            resume_app.update(base_app)
                            app = resume_app
                            st.session_state.resume_application_id = None
                        else:
                            app = base_app
                            st.session_state.applications.append(app)
                        st.session_state.latest_assessment = app
                        st.success("Your application has been submitted and assessed.")
                        st.subheader("Your application summary")
                        a1, a2, a3 = st.columns(3)
                        a1.metric("Default probability", f"{probability:.1%}")
                        a2.metric("Risk grade", grade)
                        a3.metric("Cash available after commitments", money(cash_flow))
                        st.write(f"**Application status:** {app['status']}")
                        st.caption("The credit result is a risk indicator, not a financing approval. Marketplace listing remains subject to platform review.")

    elif page == "My Financing":
        heading("BORROWER SPACE", "My financing", "Follow the progress of your financing requests.")
        borrower_apps = [a for a in st.session_state.applications if borrower_owns_application(a)]
        if not borrower_apps:
            st.info("You have not submitted an application yet. Start from Apply for Financing.")
        else:
            for app in borrower_apps:
                allocated = total_allocated(app["id"])
                remaining = max(app["amount"] - allocated, 0)
                with st.expander(f"{app['business']} · {app['status']}", expanded=True):
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Requested", money(app["amount"]))
                    c2.metric("Allocated", money(allocated))
                    c3.metric("Still to fund", money(remaining))
                    st.progress(min(allocated / app["amount"], 1.0))
                    st.write(f"**Legal structure:** {app['legal_structure']} · **Purpose:** {app['purpose']}")
                    st.write(f"**Preferred repayment duration:** {app.get('preferred_term_months', 12)} months (subject to lender agreement)")
                    if app.get("pd") is not None:
                        st.write(f"**Risk grade:** {app['grade']} · **Default probability:** {app['pd']:.1%}")
                    else:
                        st.write("**Credit assessment:** Pending completion of the applicant credit profile.")
                        if st.button("Complete credit profile", key=f"resume_{app['id']}"):
                            st.session_state.resume_application_id = app["id"]
                            st.session_state["nav_Borrower"] = "Apply for Financing"
                            st.rerun()
                    st.write(f"**Application status:** {app['status']}")
                    related_allocations = [i for i in st.session_state.investments if i["application_id"] == app["id"]]
                    if related_allocations:
                        st.subheader("Lender allocations and proposed repayment terms")
                        repayment_rows = [{
                            "Lender": i.get("lender", "Lender"),
                            "Allocated (Rs.)": i["amount"],
                            "Annual rate": f"{i.get('annual_rate', annual_rate_for_grade(i.get('grade', app.get('grade', 'E')))):.2f}%",
                            "Duration": f"{i.get('term_months', 12)} months",
                            "Estimated monthly instalment": money(i.get("monthly_installment", monthly_installment(i["amount"], annual_rate_for_grade(i.get('grade', app.get('grade', 'E'))), i.get('term_months', 12))))
                        } for i in related_allocations]
                        st.dataframe(pd.DataFrame(repayment_rows), hide_index=True, use_container_width=True)
                    st.caption("Allocation records in this prototype do not represent a transfer of money or a binding financing agreement.")

    elif page == "Credit Intelligence":
        heading("BORROWER CREDIT PROFILE", "Understand your credit assessment",
                "Review your risk result and the factors VEYRA currently records.")
        borrower_apps = [a for a in st.session_state.applications if borrower_owns_application(a)]
        if not borrower_apps:
            st.info("Submit a financing application to view its assessment.")
        else:
            for app in reversed(borrower_apps):
                label = f"{app['business']} · Grade {app['grade']}" if app.get("pd") is not None else f"{app['business']} · Assessment pending"
                with st.expander(label, expanded=(app == st.session_state.applications[-1])):
                    if app.get("pd") is None:
                        st.info("Complete the credit profile in Apply for Financing to generate a risk assessment.")
                    else:
                        st.metric("Default probability", f"{app['pd']:.2%}")
                        st.metric("Risk grade", app["grade"])
                        st.write("Risk bands: A 0–3%, B 3–7%, C 7–15%, D 15–25%, E above 25%.")
                    st.caption("Risk grades group the model probability. They are separate from the model's 40% classification threshold.")
        with st.expander("Credit model methodology and important information"):
            st.write("The current model was trained on 1,000 historical consumer-credit records. This dataset is not a verified sample of Pakistani SMEs, so its probability outputs are not validated predictions for Pakistani businesses. A real credit system would require local data validation, fairness testing and human review.")

# ==================================================
# LENDER EXPERIENCE
# ==================================================

elif role == "Lender":
    st.caption(f"Demo lender account: {st.session_state.lender_id}. My Portfolio shows allocations recorded under this account ID.")

    if page == "Dashboard":
        st.markdown('<div class="hero-title">Make informed<br>funding decisions.</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-subtitle">Explore business financing requests, understand borrower risk and monitor your allocations.</div>', unsafe_allow_html=True)
        lender_allocations = [i for i in st.session_state.investments if lender_owns_allocation(i)]
        total = sum(i["amount"] for i in lender_allocations)
        c1, c2, c3 = st.columns(3)
        c1.metric("Your total allocations", money(total))
        c2.metric("Businesses supported", len(set(i["business"] for i in lender_allocations)))
        c3.metric("Available listings", sum(1 for a in st.session_state.applications if a["status"] == "Listed" and total_allocated(a["id"]) < a["amount"]))
        st.divider()
        st.subheader("How lending works on VEYRA")
        st.markdown("""
        1. **Explore:** Review businesses requesting financing.
        2. **Evaluate:** Compare business details, legal structure, financial information and risk indicators.
        3. **Allocate:** Choose an amount within the remaining funding requirement.
        4. **Monitor:** Follow your allocations from My Portfolio.
        """)
        st.info("Open Marketplace to review current financing requests.")

    elif page == "Marketplace":
        heading("LENDER MARKETPLACE", "Explore financing opportunities",
                "Review business information and risk indicators before deciding whether to allocate funds.")
        st.info(
            f"VEYRA sets indicative annual pricing using the 1-year KIBOR offer rate of {KIBOR_1Y_OFFER:.2f}% "
            f"(SBP fixing dated {KIBOR_REFERENCE_DATE}) plus a grade-based risk premium. "
            "Borrowers state a preferred duration; lenders can review and propose the final duration. "
            "The platform calculates the instalment."
        )
        st.markdown("Source: [State Bank of Pakistan — KIBOR fixing, 16 December 2026](https://www.sbp.org.pk/assets/document/kibor-rates-16-december-2026.pdf)")
        with st.expander("VEYRA indicative rate schedule"):
            pricing_df = pd.DataFrame([
                {"Risk grade": g, "Risk premium": f"+{RISK_PREMIUMS[g]:.2f}%", "Indicative annual rate": f"{annual_rate_for_grade(g):.2f}%"}
                for g in ["A", "B", "C", "D", "E"]
            ])
            st.dataframe(pricing_df, hide_index=True, use_container_width=True)
        listings = [a for a in st.session_state.applications if a["status"] == "Listed"]
        if not listings:
            st.info("There are no active listings yet. A business application must be submitted and listed before it appears here.")
        for app in listings:
            allocated = total_allocated(app["id"])
            remaining = max(app["amount"] - allocated, 0)
            if remaining <= 0:
                continue
            with st.container(border=True):
                top1, top2, top3 = st.columns([2, 1, 1])
                with top1:
                    st.subheader(app["business"])
                    st.caption(f"{app['category']} · {app['city']} · {app['legal_structure']}")
                    st.write(f"**Financing purpose:** {app['purpose']}")
                    st.write(f"**Registration:** {app['registration_status']} · **Operating history:** {app['business_age']} years")
                with top2:
                    st.metric("Requested", money(app["amount"]))
                    st.metric("Still required", money(remaining))
                with top3:
                    st.metric("Risk grade", app["grade"])
                    st.metric("Default probability", f"{app['pd']:.1%}")
                st.progress(min(allocated / app["amount"], 1.0))
                with st.expander("Review business financial information"):
                    show_business_financials(app)
                    st.write(f"**Monthly owner / partner / company distributions:** {money(app['owner_drawings'])}")
                st.caption("The credit model has not been validated for Pakistani SMEs. Use the displayed risk result as a prototype indicator, not a guarantee of repayment.")
                annual_rate = annual_rate_for_grade(app["grade"])
                allocation = st.number_input(
                    f"Your allocation (Rs.) — {app['business']}",
                    min_value=1,
                    max_value=int(remaining),
                    value=min(10000, int(remaining)),
                    step=1000,
                    key=f"allocate_{app['id']}"
                )
                st.markdown("**VEYRA indicative financing terms**")
                rate_col, term_col, emi_col = st.columns(3)
                rate_col.metric("Indicative annual rate", f"{annual_rate:.2f}%")
                preferred_term = app.get("preferred_term_months", 12)
                term_months = term_col.selectbox(
                    "Proposed repayment duration", REPAYMENT_TERMS,
                    index=REPAYMENT_TERMS.index(preferred_term) if preferred_term in REPAYMENT_TERMS else 2,
                    format_func=lambda x: f"{x} months", key=f"term_{app['id']}"
                )
                estimated_emi = monthly_installment(allocation, annual_rate, term_months)
                emi_col.metric("Estimated monthly instalment", money(estimated_emi))
                st.caption(
                    f"Rate = 1-year KIBOR offer ({KIBOR_1Y_OFFER:.2f}%, {KIBOR_REFERENCE_DATE}) + "
                    f"Grade {app['grade']} risk premium ({RISK_PREMIUMS[app['grade']]:.2f}%). "
                    "The benchmark and risk premium are fixed for this project snapshot. The repayment duration is agreed between borrower and lender."
                )
                if st.button("Allocate funds", key=f"allocate_btn_{app['id']}"):
                    st.session_state.investments.append({
                        "id": str(uuid4())[:8],
                        "application_id": app["id"],
                        "business": app["business"],
                        "lender": st.session_state.lender_name.strip() or "Lender",
                        "lender_id": st.session_state.lender_id.strip() or "LENDER-001",
                        "amount": int(allocation),
                        "grade": app["grade"],
                        "annual_rate": float(annual_rate),
                        "term_months": int(term_months),
                        "monthly_installment": float(monthly_installment(int(allocation), annual_rate, int(term_months))),
                        "kibor_offer": KIBOR_1Y_OFFER,
                        "kibor_reference_date": KIBOR_REFERENCE_DATE
                    })
                    st.success("Allocation recorded in your portfolio.")
                    st.rerun()

    elif page == "My Portfolio":
        heading("LENDER SPACE", "My portfolio", "Track the businesses you have chosen to support.")
        mine = [i for i in st.session_state.investments if lender_owns_allocation(i)]
        total = sum(i["amount"] for i in mine)
        c1, c2, c3 = st.columns(3)
        c1.metric("Total allocated", money(total))
        c2.metric("Allocations", len(mine))
        c3.metric("Businesses supported", len(set(i["business"] for i in mine)))
        if mine:
            portfolio_rows = [{
                "Business": i["business"],
                "Allocated (Rs.)": i["amount"],
                "Risk grade": i.get("grade", "—"),
                "Annual rate": f"{i.get('annual_rate', annual_rate_for_grade(i.get('grade', 'E'))):.2f}%",
                "Duration": f"{i.get('term_months', 12)} months",
                "Estimated monthly repayment (Rs.)": round(i.get("monthly_installment", monthly_installment(i["amount"], annual_rate_for_grade(i.get("grade", "E")), i.get("term_months", 12))))
            } for i in mine]
            df = pd.DataFrame(portfolio_rows)
            st.subheader("Your allocations and indicative repayment terms")
            st.dataframe(df, hide_index=True, use_container_width=True)
            fig = px.pie(df, values="Allocated (Rs.)", names="Business", hole=0.55, title="Portfolio allocation distribution")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Your portfolio is empty. Visit Marketplace to review businesses and record an allocation.")
        st.divider()
        st.subheader("VEYRA repayment calculator")
        principal = st.number_input("Financing amount (Rs.)", min_value=1000, value=20000, step=1000)
        calculator_grade = st.selectbox("Borrower risk grade", ["A", "B", "C", "D", "E"], index=2, key="calculator_grade")
        annual_rate = annual_rate_for_grade(calculator_grade)
        months = st.select_slider("Repayment duration (months)", options=REPAYMENT_TERMS, value=12, key="calculator_months")
        payment = monthly_installment(principal, annual_rate, months)
        total_repayment = payment * months
        c1, c2, c3 = st.columns(3)
        c1.metric("VEYRA annual rate", f"{annual_rate:.2f}%")
        c2.metric("Monthly instalment", money(payment))
        c3.metric("Total repayment", money(total_repayment))
        st.caption(
            f"Rate = 1-year KIBOR offer ({KIBOR_1Y_OFFER:.2f}%, {KIBOR_REFERENCE_DATE}) + "
            f"Grade {calculator_grade} premium ({RISK_PREMIUMS[calculator_grade]:.2f}%). "
            "Reducing-balance estimate with equal monthly instalments. The rate is fixed for this project snapshot; this is an illustration, not a binding offer."
        )

    elif page == "Risk Insights":
        heading("LENDER INTELLIGENCE", "Compare borrower risk",
                "Use business information and model outputs as part of a broader review.")
        if not st.session_state.applications:
            st.info("No borrower assessments are available yet.")
        else:
            assessed_apps = [a for a in st.session_state.applications if a.get("pd") is not None]
            if assessed_apps:
                risk_df = pd.DataFrame([{
                    "Business": a["business"], "Legal structure": a["legal_structure"],
                    "Requested (Rs.)": a["amount"], "Cash available (Rs.)": a["cash_flow"],
                    "DSCR": a["dscr"] if a["dscr"] is not None else "N/A",
                    "Risk grade": a["grade"], "Default probability": f"{a['pd']:.1%}",
                    "Listing status": a["status"]
                } for a in assessed_apps])
                st.dataframe(risk_df, hide_index=True, use_container_width=True)
            else:
                st.info("Applications are awaiting completion of their credit profiles.")
        with st.expander("How to interpret the credit information"):
            st.write("Risk grades group the model's estimated probability into bands: A 0–3%, B 3–7%, C 7–15%, D 15–25%, E above 25%. The model uses historical consumer-credit records and has not been validated on Pakistani SMEs. It should not be used as the sole basis for a lending decision.")

# ==================================================
# PLATFORM ADMINISTRATION EXPERIENCE
# ==================================================

elif role == "Platform Administration":

    if page == "Platform Overview":
        heading("PLATFORM OPERATIONS", "VEYRA at a glance",
                "Monitor the overall financing network across borrowers, lenders and marketplace activity.")
        apps = st.session_state.applications
        allocations = st.session_state.investments
        requested = sum(a["amount"] for a in apps)
        allocated = sum(i["amount"] for i in allocations)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Borrower applications", len(apps))
        c2.metric("Funding requested", money(requested))
        c3.metric("Funds allocated", money(allocated))
        c4.metric("Lender accounts represented", len(set(i.get("lender_id", i.get("lender", "Lender")) for i in allocations)))
        st.divider()
        st.subheader("Financing lifecycle")
        st.markdown("""
        **Application submitted → Credit assessment → Platform review → Marketplace listing → Lender allocation → Repayment monitoring**
        """)
        if apps:
            st.subheader("Recent applications")
            st.dataframe(applications_df(apps), hide_index=True, use_container_width=True)
        else:
            st.info("No applications have been submitted in this session.")

    elif page == "Applications":
        heading("APPLICATION MANAGEMENT", "Review borrower applications",
                "Monitor submitted applications and control whether they appear in the lender marketplace.")
        if not st.session_state.applications:
            st.info("No borrower applications are available.")
        else:
            for app in st.session_state.applications:
                with st.container(border=True):
                    st.subheader(app["business"])
                    st.caption(f"{app['legal_structure']} · {app['category']} · {app['city']}")
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Requested", money(app["amount"]))
                    c2.metric("Risk grade", app.get("grade") or "Pending")
                    c3.metric("Default probability", f"{app['pd']:.1%}" if app.get("pd") is not None else "Pending")
                    st.write(f"**Cash available after commitments:** {money(app['cash_flow'])}")
                    st.write(f"**Registration status:** {app['registration_status']}")
                    status_options = ["Submitted", "Under review", "Listed", "Additional review", "Declined", "Completed"]
                    if app.get("pd") is None:
                        status_options = ["Awaiting credit profile", "Submitted", "Under review", "Declined"]
                    current_status = app["status"] if app["status"] in status_options else status_options[0]
                    selected_status = st.selectbox("Application status", status_options, index=status_options.index(current_status), key=f"status_{app['id']}")
                    if st.button("Update application status", key=f"update_status_{app['id']}"):
                        app["status"] = selected_status
                        st.success(f"Status updated to {selected_status}.")
                        st.rerun()

    elif page == "Marketplace Monitoring":
        heading("MARKETPLACE OPERATIONS", "Monitor funding activity",
                "Review listings, funding progress and allocations made by lenders.")
        if not st.session_state.applications:
            st.info("No marketplace activity is available.")
        else:
            for app in st.session_state.applications:
                allocated = total_allocated(app["id"])
                remaining = max(app["amount"] - allocated, 0)
                with st.expander(f"{app['business']} · {app['status']}"):
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Requested", money(app["amount"]))
                    c2.metric("Allocated", money(allocated))
                    c3.metric("Remaining", money(remaining))
                    st.progress(min(allocated / app["amount"], 1.0))
                    related = [i for i in st.session_state.investments if i["application_id"] == app["id"]]
                    if related:
                        st.dataframe(pd.DataFrame(related)[["lender", "amount"]].rename(columns={"lender": "Lender", "amount": "Allocation (Rs.)"}), hide_index=True, use_container_width=True)
                    else:
                        st.caption("No lender allocations recorded.")

    elif page == "Credit Intelligence":
        heading("RISK MANAGEMENT", "Credit intelligence overview",
                "Monitor assessed risk grades and understand the limits of the current model.")
        assessed_apps = [a for a in st.session_state.applications if a.get("pd") is not None]
        if assessed_apps:
            risk_counts = pd.DataFrame([{"Business": a["business"], "Risk grade": a["grade"], "Probability": a["pd"]} for a in assessed_apps])
            counts = risk_counts["Risk grade"].value_counts().reindex(["A", "B", "C", "D", "E"], fill_value=0).rename_axis("Grade").reset_index(name="Applications")
            fig = px.bar(counts, x="Grade", y="Applications", title="Applications by risk grade")
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(risk_counts, hide_index=True, use_container_width=True)
        else:
            st.info("Risk information will appear after borrower applications are assessed.")
        with st.expander("Model methodology and validation requirements"):
            st.write("The current model was trained on 1,000 historical consumer-credit records, not a verified sample of Pakistani SMEs. It is not locally validated. A production model requires representative local data, independent validation, fairness testing, monitoring and human review.")

    elif page == "Analytics":
        heading("PLATFORM ANALYTICS", "The numbers behind the network",
                "Review funding activity, lender participation and the platform's fee assumptions.")
        apps = st.session_state.applications
        allocations = st.session_state.investments
        requested = sum(a["amount"] for a in apps)
        allocated = sum(i["amount"] for i in allocations)
        fee_rate = st.slider("Illustrative origination fee (%)", 0.0, 5.0, 2.0)
        gross_revenue = allocated * fee_rate / 100
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total requested", money(requested))
        c2.metric("Total allocated", money(allocated))
        c3.metric("Unfunded amount", money(max(requested - allocated, 0)))
        c4.metric("Gross fee revenue", money(gross_revenue))
        st.divider()
        chart_data = pd.DataFrame({"Funding type": ["Requested", "Allocated"], "Amount (Rs.)": [requested, allocated]})
        fig = px.bar(chart_data, x="Funding type", y="Amount (Rs.)", color="Funding type", title="Funding activity")
        st.plotly_chart(fig, use_container_width=True)
        if allocations:
            lender_df = pd.DataFrame(allocations).groupby(["lender_id", "lender"], as_index=False)["amount"].sum() if "lender_id" in pd.DataFrame(allocations).columns else pd.DataFrame(allocations).groupby("lender", as_index=False)["amount"].sum()
            lender_df = lender_df.rename(columns={"lender_id": "Lender account ID", "lender": "Lender", "amount": "Allocated (Rs.)"})
            st.subheader("Lender participation")
            st.dataframe(lender_df, hide_index=True, use_container_width=True)
        st.subheader("Platform revenue model")
        st.markdown("""
        - **Origination fees:** charged when financing is successfully arranged.
        - **Servicing fees:** charged for administering financing and repayments.
        - **Platform services:** additional tools and services for businesses and lenders.
        """)
        st.caption("Gross fee revenue is calculated from recorded allocations and the selected fee rate. It is not net profit.")

# ---------------- FOOTER / DISCLOSURES ----------------

st.divider()
st.markdown("<center><b>VEYRA</b> · Finance, reimagined.</center>", unsafe_allow_html=True)
with st.expander("Platform information"):
    st.caption(
        "This is a role-based platform prototype. Demo borrower and lender account IDs separate records within the current session, but they are not secure login authentication or production access controls. "
        "Data is held in the current app session and may reset; use Backup & Restore to save and reload a JSON backup. Recorded allocations do not move real money, verify identity or create legally binding financing agreements. "
        "The current credit model uses historical consumer-credit data and has not been validated for Pakistani SMEs. A real-world launch would require local validation, "
        "secure user accounts, operational controls, legal agreements and regulatory authorization."
    )
