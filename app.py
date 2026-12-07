import streamlit as st
import pandas as pd
import plotly.express as px
import joblib
from pathlib import Path
from uuid import uuid4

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
if "latest_assessment" not in st.session_state:
    st.session_state.latest_assessment = None

# ---------------- THEME ----------------------------

if st.session_state.theme == "Dark":
    theme_css = """
    <style>
    .stApp{background:#211D2C;color:#F1ECF7}
    [data-testid="stSidebar"]{background:#292336}
    [data-testid="stHeader"]{background:rgba(33,29,44,.92)}
    .stApp,.stApp p,.stApp label,.stApp span,.stApp li,[data-testid="stMarkdownContainer"]{color:#F1ECF7}
    [data-testid="stCaptionContainer"]{color:#C7BDD5}
    div[data-testid="stMetric"]{background:#302A3D;border:1px solid #443957}
    div[data-testid="stMetricLabel"]{color:#D0C5DE}
    div[data-testid="stMetricValue"]{color:#F5EFFB}
    .stTextInput input,.stNumberInput input,[data-baseweb="select"]>div{background:#302A3D;color:#F1ECF7}
    div[data-testid="stExpander"]{background:#2B2538;border-color:#514565}
    </style>"""
else:
    theme_css = """
    <style>
    .stApp{background:#F4F1F8;color:#352D43}
    [data-testid="stSidebar"]{background:#EAE4F1}
    [data-testid="stHeader"]{background:rgba(244,241,248,.92)}
    .stApp,.stApp p,.stApp label,.stApp span,.stApp li,[data-testid="stMarkdownContainer"]{color:#352D43}
    [data-testid="stCaptionContainer"]{color:#716780}
    div[data-testid="stMetric"]{background:#FFFFFF;border:1px solid #E2DAEB}
    div[data-testid="stMetricLabel"]{color:#716780}
    div[data-testid="stMetricValue"]{color:#352D43}
    .stTextInput input,.stNumberInput input,[data-baseweb="select"]>div{background:#FFFFFF;color:#352D43}
    div[data-testid="stExpander"]{background:#FFFFFF;border-color:#E2DAEB}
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
            "Risk grade": a["grade"],
            "Default probability": f"{a['pd']:.1%}",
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
    st.markdown("# ✦ VEYRA")
    st.caption("FINANCE, REIMAGINED")
    st.divider()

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
    if role == "Lender":
        st.session_state.lender_name = st.text_input(
            "Lender display name", value=st.session_state.lender_name,
            help="A display name for allocations in this prototype."
        )
    st.session_state.theme = st.selectbox(
        "Theme", ["Light", "Dark"],
        index=0 if st.session_state.theme == "Light" else 1
    )
    st.caption("SMARTER FINANCIAL CONNECTIONS")
    st.caption("© 2026 VEYRA")

# ==================================================
# BORROWER EXPERIENCE
# ==================================================

if role == "Borrower":

    if page == "Dashboard":
        st.markdown('<div class="hero-title">Your ambition.<br>Our intelligence.</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-subtitle">A financing experience designed around your business, its needs and its financial profile.</div>', unsafe_allow_html=True)

        mine = st.session_state.applications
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
            st.info("First select your legal structure. The financial information requested below will reflect that structure.")
            with st.form("borrower_form", clear_on_submit=False):
                st.subheader("1. Business identity")

                business_name = st.text_input("Business / trading name")
                legal_structure = st.selectbox(
                    "Legal business structure",
                    ["Sole proprietorship", "Partnership", "Private limited company", "Single-member company"],
                    help="Choose the legal form under which the business operates."
                )
                category = st.selectbox(
                    "Industry / business category",
                    ["Retail", "Online business", "Food", "Services", "Manufacturing", "Clothing", "Agriculture", "Other"]
                )
                city = st.selectbox("Business location", ["Lahore", "Karachi", "Islamabad", "Faisalabad", "Other"])
                business_age = st.number_input("Years in operation", 0, 100, 2)
                registration_status = st.selectbox(
                    "Business registration status",
                    ["Registered", "Not registered", "Registration in process", "Not sure"]
                )

                if legal_structure == "Sole proprietorship":
                    owner_count = 1
                    st.caption("Sole proprietorship: the business is owned by one individual. Business and personal finances should be clearly distinguished.")
                    owner_drawings = st.number_input("Owner's monthly drawings from the business (Rs.)", min_value=0, value=0, step=1000)
                    structure_detail = "One owner"
                elif legal_structure == "Partnership":
                    owner_count = st.number_input("Number of partners", min_value=2, max_value=50, value=2)
                    st.caption("Partnership: enter total regular partner drawings or distributions paid from business funds.")
                    owner_drawings = st.number_input("Combined monthly partner drawings (Rs.)", min_value=0, value=0, step=1000)
                    structure_detail = f"{owner_count} partners"
                else:
                    owner_count = st.number_input("Number of shareholders / members", min_value=1, max_value=500, value=1)
                    st.caption("Company: enter regular distributions to shareholders or members separately from operating expenses.")
                    owner_drawings = st.number_input("Monthly shareholder / member distributions (Rs.)", min_value=0, value=0, step=1000)
                    structure_detail = f"{owner_count} shareholders / members"

                st.divider()
                st.subheader("2. Business financial information")
                c1, c2 = st.columns(2)
                with c1:
                    monthly_revenue = st.number_input("Average monthly business revenue (Rs.)", min_value=0, value=180000, step=5000)
                    monthly_expenses = st.number_input("Monthly operating expenses (excluding debt payments and distributions) (Rs.)", min_value=0, value=115000, step=5000)
                with c2:
                    existing_debt = st.number_input("Monthly existing business debt payments (Rs.)", min_value=0, value=10000, step=1000)
                    loan_amount = st.number_input("Requested financing amount (Rs.)", min_value=1000, value=100000, step=5000)

                loan_purpose = st.selectbox("Purpose of financing", ["Inventory", "Equipment", "Business expansion", "Working capital", "Technology", "Other"])

                st.divider()
                st.subheader("3. Applicant credit profile")
                st.caption("These fields are inputs to VEYRA's current credit model. They are based on the model's original consumer-credit dataset and are not a substitute for verified SME credit records.")

                c1, c2 = st.columns(2)
                with c1:
                    checking_status = st.selectbox("Checking account status", ["<0", "0<=X<200", ">=200", "no checking"])
                    duration = st.number_input("Previous credit duration (months)", 4, 72, 12)
                    credit_history = st.selectbox("Credit history", ["critical/other existing credit", "existing paid", "delayed previously", "all paid", "no credits/all paid"])
                    purpose = st.selectbox("Previous credit purpose", ["radio/tv", "education", "furniture/equipment", "new car", "used car", "domestic appliance", "repairs", "business", "vacation/others", "retraining"])
                    credit_amount = st.number_input("Previous credit amount", 250, 20000, 3000)
                    savings_status = st.selectbox("Savings category", ["no known savings", "<100", "100<=X<500", "500<=X<1000", ">=1000"])
                    employment = st.selectbox("Employment duration", ["unemployed", "<1", "1<=X<4", "4<=X<7", ">=7"])
                    installment_commitment = st.selectbox("Monthly instalment level (1–4)", [1, 2, 3, 4])
                    personal_status = st.selectbox("Personal status", ["male single", "female div/dep/mar", "male div/sep", "male mar/wid"])
                    other_parties = st.selectbox("Other parties", ["none", "co applicant", "guarantor"])
                with c2:
                    residence_since = st.selectbox("Years at current residence", [1, 2, 3, 4])
                    property_magnitude = st.selectbox("Property category", ["real estate", "life insurance", "car", "no known property"])
                    age = st.number_input("Applicant age", 18, 100, 30)
                    other_payment_plans = st.selectbox("Other payment plans", ["none", "bank", "stores"])
                    housing = st.selectbox("Housing", ["own", "rent", "for free"])
                    existing_credits = st.selectbox("Existing credit accounts", [1, 2, 3, 4])
                    job = st.selectbox("Employment category", ["skilled", "unskilled resident", "unskilled non-resident", "high qualif/self emp"])
                    num_dependents = st.selectbox("Number of dependents", [1, 2])
                    own_telephone = st.selectbox("Telephone", ["yes", "none"])
                    foreign_worker = st.selectbox("Foreign worker category", ["yes", "no"])

                submitted = st.form_submit_button("Submit application and assess", use_container_width=True)

            if submitted:
                operating_surplus = monthly_revenue - monthly_expenses
                cash_flow = operating_surplus - existing_debt - owner_drawings
                if not business_name.strip():
                    st.error("Please enter your business name.")
                elif monthly_expenses + existing_debt + owner_drawings > monthly_revenue:
                    st.error("Your entered expenses, debt payments and drawings/distributions exceed monthly revenue. Please review the figures.")
                else:
                    model_input = pd.DataFrame([{
                        "checking_status": checking_status,
                        "duration": duration,
                        "credit_history": credit_history,
                        "purpose": purpose,
                        "credit_amount": credit_amount,
                        "savings_status": savings_status,
                        "employment": employment,
                        "installment_commitment": installment_commitment,
                        "personal_status": personal_status,
                        "other_parties": other_parties,
                        "residence_since": residence_since,
                        "property_magnitude": property_magnitude,
                        "age": age,
                        "other_payment_plans": other_payment_plans,
                        "housing": housing,
                        "existing_credits": existing_credits,
                        "job": job,
                        "num_dependents": num_dependents,
                        "own_telephone": own_telephone,
                        "foreign_worker": foreign_worker
                    }])[model_bundle["features"]]

                    probability = float(model_bundle["model"].predict_proba(model_input)[0][1])
                    grade = get_grade(probability)
                    dscr = (operating_surplus / existing_debt) if existing_debt > 0 else None
                    app = {
                        "id": str(uuid4())[:8],
                        "business": business_name.strip(),
                        "legal_structure": legal_structure,
                        "structure_detail": structure_detail,
                        "registration_status": registration_status,
                        "category": category,
                        "city": city,
                        "business_age": business_age,
                        "owner_drawings": owner_drawings,
                        "amount": int(loan_amount),
                        "purpose": loan_purpose,
                        "revenue": int(monthly_revenue),
                        "expenses": int(monthly_expenses),
                        "debt": int(existing_debt),
                        "cash_flow": int(cash_flow),
                        "operating_surplus": int(operating_surplus),
                        "dscr": dscr,
                        "pd": probability,
                        "grade": grade,
                        "status": "Listed" if grade in ["A", "B", "C", "D"] else "Additional review",
                        "model_inputs": model_input.iloc[0].to_dict()
                    }
                    st.session_state.applications.append(app)
                    st.session_state.latest_assessment = app
                    st.success("Your application has been submitted.")
                    st.subheader("Your application summary")
                    a1, a2, a3 = st.columns(3)
                    a1.metric("Default probability", f"{probability:.1%}")
                    a2.metric("Risk grade", grade)
                    a3.metric("Cash available after commitments", money(cash_flow))
                    st.write(f"**Application status:** {app['status']}")
                    st.caption("The credit result is a risk indicator, not a financing approval. Marketplace listing remains subject to platform review.")

    elif page == "My Financing":
        heading("BORROWER SPACE", "My financing", "Follow the progress of your financing requests.")
        if not st.session_state.applications:
            st.info("You have not submitted an application yet. Start from Apply for Financing.")
        else:
            for app in st.session_state.applications:
                allocated = total_allocated(app["id"])
                remaining = max(app["amount"] - allocated, 0)
                with st.expander(f"{app['business']} · {app['status']}", expanded=True):
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Requested", money(app["amount"]))
                    c2.metric("Allocated", money(allocated))
                    c3.metric("Still to fund", money(remaining))
                    st.progress(min(allocated / app["amount"], 1.0))
                    st.write(f"**Legal structure:** {app['legal_structure']} · **Purpose:** {app['purpose']}")
                    st.write(f"**Risk grade:** {app['grade']} · **Default probability:** {app['pd']:.1%}")
                    st.write(f"**Application status:** {app['status']}")
                    st.caption("Allocation records in this prototype do not represent a transfer of money or a binding financing agreement.")

    elif page == "Credit Intelligence":
        heading("BORROWER CREDIT PROFILE", "Understand your credit assessment",
                "Review your risk result and the factors VEYRA currently records.")
        if not st.session_state.applications:
            st.info("Submit a financing application to view its assessment.")
        else:
            for app in reversed(st.session_state.applications):
                with st.expander(f"{app['business']} · Grade {app['grade']}", expanded=(app == st.session_state.applications[-1])):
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

    if page == "Dashboard":
        st.markdown('<div class="hero-title">Make informed<br>funding decisions.</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-subtitle">Explore business financing requests, understand borrower risk and monitor your allocations.</div>', unsafe_allow_html=True)
        lender_allocations = [i for i in st.session_state.investments if i["lender"] == st.session_state.lender_name]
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
                allocation = st.number_input(
                    f"Your allocation (Rs.) — {app['business']}",
                    min_value=1,
                    max_value=int(remaining),
                    value=min(10000, int(remaining)),
                    step=1000,
                    key=f"allocate_{app['id']}"
                )
                if st.button("Allocate funds", key=f"allocate_btn_{app['id']}"):
                    st.session_state.investments.append({
                        "id": str(uuid4())[:8],
                        "application_id": app["id"],
                        "business": app["business"],
                        "lender": st.session_state.lender_name.strip() or "Lender",
                        "amount": int(allocation),
                        "grade": app["grade"]
                    })
                    st.success("Allocation recorded in your portfolio.")
                    st.rerun()

    elif page == "My Portfolio":
        heading("LENDER SPACE", "My portfolio", "Track the businesses you have chosen to support.")
        mine = [i for i in st.session_state.investments if i["lender"] == st.session_state.lender_name]
        total = sum(i["amount"] for i in mine)
        c1, c2, c3 = st.columns(3)
        c1.metric("Total allocated", money(total))
        c2.metric("Allocations", len(mine))
        c3.metric("Businesses supported", len(set(i["business"] for i in mine)))
        if mine:
            df = pd.DataFrame(mine)[["business", "amount", "grade"]].rename(columns={"business": "Business", "amount": "Allocated (Rs.)", "grade": "Risk grade"})
            st.subheader("Your allocations")
            st.dataframe(df, hide_index=True, use_container_width=True)
            fig = px.pie(df, values="Allocated (Rs.)", names="Business", hole=0.55, title="Portfolio allocation distribution")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Your portfolio is empty. Visit Marketplace to review businesses and record an allocation.")
        st.divider()
        st.subheader("Repayment calculator")
        principal = st.number_input("Financing amount (Rs.)", min_value=1000, value=20000, step=1000)
        annual_rate = st.slider("Annual rate (%)", 0.0, 30.0, 15.0)
        months = st.slider("Repayment duration (months)", 3, 36, 12)
        monthly_rate = annual_rate / 1200
        if monthly_rate > 0:
            payment = principal * monthly_rate * (1 + monthly_rate) ** months / ((1 + monthly_rate) ** months - 1)
        else:
            payment = principal / months
        st.metric("Indicative monthly instalment", money(payment))
        st.caption("This calculator uses fixed monthly instalments. It is a planning tool, not a quoted financing offer or guaranteed lender return.")

    elif page == "Risk Insights":
        heading("LENDER INTELLIGENCE", "Compare borrower risk",
                "Use business information and model outputs as part of a broader review.")
        if not st.session_state.applications:
            st.info("No borrower assessments are available yet.")
        else:
            risk_df = pd.DataFrame([{
                "Business": a["business"],
                "Legal structure": a["legal_structure"],
                "Requested (Rs.)": a["amount"],
                "Cash available (Rs.)": a["cash_flow"],
                "DSCR": a["dscr"] if a["dscr"] is not None else "N/A",
                "Risk grade": a["grade"],
                "Default probability": f"{a['pd']:.1%}",
                "Listing status": a["status"]
            } for a in st.session_state.applications])
            st.dataframe(risk_df, hide_index=True, use_container_width=True)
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
        c4.metric("Lender accounts represented", len(set(i["lender"] for i in allocations)))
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
                    c2.metric("Risk grade", app["grade"])
                    c3.metric("Default probability", f"{app['pd']:.1%}")
                    st.write(f"**Cash available after commitments:** {money(app['cash_flow'])}")
                    st.write(f"**Registration status:** {app['registration_status']}")
                    status_options = ["Submitted", "Under review", "Listed", "Additional review", "Declined", "Completed"]
                    current_status = app["status"] if app["status"] in status_options else "Submitted"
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
        if st.session_state.applications:
            risk_counts = pd.DataFrame([{"Business": a["business"], "Risk grade": a["grade"], "Probability": a["pd"]} for a in st.session_state.applications])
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
            lender_df = pd.DataFrame(allocations).groupby("lender", as_index=False)["amount"].sum()
            lender_df = lender_df.rename(columns={"lender": "Lender", "amount": "Allocated (Rs.)"})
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
        "This is a role-based platform prototype. Role selection is for demonstration and does not provide real account authentication or access control. "
        "Data is held in the current app session and may reset. Recorded allocations do not move real money, verify identity or create legally binding financing agreements. "
        "The current credit model uses historical consumer-credit data and has not been validated for Pakistani SMEs. A real-world launch would require local validation, "
        "secure user accounts, operational controls, legal agreements and regulatory authorization."
    )
