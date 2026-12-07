
import streamlit as st
import pandas as pd
import plotly.express as px
import joblib
from pathlib import Path

# --------------------------------------------------
# VEYRA — FINTECH LENDING PLATFORM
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
p,li,label,.stMarkdown,[data-testid="stCaptionContainer"] {font-size:1.02rem;line-height:1.65;}
.hero-title {font-family:'Playfair Display',serif;font-size:clamp(44px,6vw,78px);line-height:1.08;text-align:center;background:linear-gradient(100deg,#8372B8,#C58EAA,#78AFA0);-webkit-background-clip:text;-webkit-text-fill-color:transparent;padding:18px 0;}
.hero-subtitle {text-align:center;font-size:19px;line-height:1.6;opacity:.82;margin:0 auto 30px;max-width:850px;}
.metric-panel {padding:22px;border-radius:18px;background:linear-gradient(135deg,rgba(131,114,184,.13),rgba(166,201,182,.13));border:1px solid rgba(131,114,184,.18);}
.section-label {color:#9585C4;font-weight:800;letter-spacing:2px;font-size:13px;text-transform:uppercase;}
.stButton>button {border-radius:12px;min-height:44px;font-size:1rem;font-weight:700;transition:all .25s ease;}
.stButton>button:hover {transform:translateY(-2px);box-shadow:0 7px 20px rgba(131,114,184,.2);}
[data-testid="stSidebar"] {border-right:1px solid rgba(131,114,184,.2);}
div[data-testid="stMetric"] {padding:17px;border-radius:14px;}
div[data-testid="stMetricValue"] {font-size:1.8rem;font-weight:750;}
div[data-testid="stMetricLabel"] {font-size:.98rem;font-weight:600;}
.stTextInput input,.stNumberInput input,.stSelectbox div {font-size:1rem;}
div[data-testid="stExpander"] {border-radius:12px;}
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

# ---------------- SIDEBAR -------------------------

with st.sidebar:
    st.markdown("# ✦ VEYRA")
    st.caption("FINANCE, REIMAGINED")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Home",
            "Borrow",
            "Credit Intelligence",
            "Marketplace",
            "Portfolio",
            "Analytics"
        ]
    )

    st.divider()

    st.session_state.theme = st.selectbox(
        "Theme",
        ["Light", "Dark"],
        index=0 if st.session_state.theme == "Light" else 1
    )

    st.caption("SMARTER FINANCIAL CONNECTIONS")
    st.caption("© 2026 VEYRA")

# ---------------- THEME PALETTES --------------------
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
    .metric-panel{background:linear-gradient(135deg,rgba(131,114,184,.25),rgba(166,201,182,.14))}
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
    .metric-panel{background:linear-gradient(135deg,rgba(131,114,184,.12),rgba(166,201,182,.15))}
    </style>"""
st.markdown(theme_css, unsafe_allow_html=True)

# ---------------- HELPER FUNCTIONS ----------------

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
    st.markdown(f'<p class="section-label">{label}</p>',
                unsafe_allow_html=True)
    st.title(title)
    if description:
        st.caption(description)

# ==================================================
# PAGE 1 — HOME
# ==================================================

if page == "Home":

    st.markdown(
        '<div class="hero-title">Your ambition.<br>Our intelligence.</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hero-subtitle">'
        'A smarter connection between growing businesses '
        'and people ready to invest.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### ✧ Borrow")
        st.write("Access funding opportunities for your business.")

    with col2:
        st.markdown("### ◈ Invest")
        st.write("Explore businesses seeking financing and review their funding needs.")

    with col3:
        st.markdown("### ✦ Understand")
        st.write("Understand borrower profiles through credit risk analysis.")

    st.divider()

    heading("PLATFORM OVERVIEW", "A clearer picture of VEYRA")

    total_applications = len(st.session_state.applications)
    total_requested = sum(
        a["amount"] for a in st.session_state.applications
    )
    total_invested = sum(
        i["amount"] for i in st.session_state.investments
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Applications", total_applications)
    c2.metric("Funding requested", money(total_requested))
    c3.metric("Funds allocated", money(total_invested))

    st.divider()

    st.subheader("How VEYRA works")

    st.markdown("""
    **01 — Apply:** A business submits its funding requirements.

    **02 — Assess:** Credit Intelligence assesses default risk
    using a trained machine-learning model.

    **03 — Connect:** Businesses seeking funding appear in the
    Marketplace for lenders to review.

    **04 — Track:** Lenders follow their allocations and repayment
    scenarios through the Portfolio.
    """)

    st.info(
        "Start with a business application, review its credit profile, explore "
        "the Marketplace and track allocations in your Portfolio."
    )

# ==================================================
# PAGE 2 — BORROW
# ==================================================

elif page == "Borrow":

    heading(
        "BUSINESS FINANCING",
        "Give your business room to grow.",
        "Share your business details and financing requirements to begin your application."
    )

    if model_bundle is None:
        st.error("Credit model file is missing. Check your GitHub repository.")
    else:
        st.info(
            "Complete the business details, add the credit profile, then select "
            "Assess application. Your results will appear below the form."
        )

        with st.form("borrower_form"):

            st.subheader("Business information")

            col1, col2 = st.columns(2)

            with col1:
                business_name = st.text_input("Business name")
                business_type = st.selectbox(
                    "Business category",
                    ["Retail", "Online business", "Food",
                     "Services", "Clothing", "Other"]
                )
                city = st.selectbox(
                    "Business location",
                    ["Lahore", "Karachi", "Islamabad",
                     "Faisalabad", "Other"]
                )
                business_age = st.number_input(
                    "Years in operation", 0, 50, 2
                )

            with col2:
                monthly_revenue = st.number_input(
                    "Monthly revenue (Rs.)",
                    min_value=0, value=180000, step=5000
                )
                monthly_expenses = st.number_input(
                    "Monthly expenses (Rs.)",
                    min_value=0, value=115000, step=5000
                )
                existing_debt = st.number_input(
                    "Monthly existing debt payments (Rs.)",
                    min_value=0, value=10000, step=1000
                )
                loan_amount = st.number_input(
                    "Requested loan amount (Rs.)",
                    min_value=1000, value=100000, step=5000
                )

            loan_purpose = st.selectbox(
                "Purpose of financing",
                ["Inventory", "Equipment", "Business expansion",
                 "Working capital", "Other"]
            )

            st.divider()
            st.subheader("Credit profile")

            st.caption(
                "Provide the applicant's credit-history details. Use consistent "
                "information across the form and check each field's help text."
            )

            col1, col2 = st.columns(2)

            with col1:
                checking_status = st.selectbox(
                    "Checking account status",
                    ["<0", "0<=X<200", ">=200", "no checking"]
                )

                duration = st.number_input(
                    "Previous credit duration (months)",
                    4, 72, 12
                )

                credit_history = st.selectbox(
                    "Credit history",
                    [
                        "critical/other existing credit",
                        "existing paid",
                        "delayed previously",
                        "all paid",
                        "no credits/all paid"
                    ]
                )

                purpose = st.selectbox(
                    "Previous credit purpose",
                    [
                        "radio/tv", "education", "furniture/equipment",
                        "new car", "used car", "domestic appliance",
                        "repairs", "business", "vacation/others",
                        "retraining"
                    ]
                )

                credit_amount = st.number_input(
                    "Previous credit amount",
                    250, 20000, 3000
                )

                savings_status = st.selectbox(
                    "Savings category",
                    [
                        "no known savings", "<100",
                        "100<=X<500", "500<=X<1000", ">=1000"
                    ]
                )

                employment = st.selectbox(
                    "Employment duration",
                    ["unemployed", "<1", "1<=X<4", "4<=X<7", ">=7"]
                )

                installment_commitment = st.selectbox(
                    "Monthly instalment level (1–4)",
                    [1, 2, 3, 4]
                )

                personal_status = st.selectbox(
                    "Personal status",
                    [
                        "male single", "female div/dep/mar",
                        "male div/sep", "male mar/wid"
                    ]
                )

                other_parties = st.selectbox(
                    "Other parties",
                    ["none", "co applicant", "guarantor"]
                )

            with col2:
                residence_since = st.selectbox(
                    "Years at current residence",
                    [1, 2, 3, 4]
                )

                property_magnitude = st.selectbox(
                    "Property category",
                    [
                        "real estate", "life insurance",
                        "car", "no known property"
                    ]
                )

                age = st.number_input("Applicant age", 18, 100, 30)

                other_payment_plans = st.selectbox(
                    "Other payment plans",
                    ["none", "bank", "stores"]
                )

                housing = st.selectbox(
                    "Housing",
                    ["own", "rent", "for free"]
                )

                existing_credits = st.selectbox(
                    "Existing credit accounts",
                    [1, 2, 3, 4]
                )

                job = st.selectbox(
                    "Employment category",
                    [
                        "skilled", "unskilled resident",
                        "unskilled non-resident",
                        "high qualif/self emp"
                    ]
                )

                num_dependents = st.selectbox(
                    "Number of dependents",
                    [1, 2]
                )

                own_telephone = st.selectbox(
                    "Telephone",
                    ["yes", "none"]
                )

                foreign_worker = st.selectbox(
                    "Foreign worker category",
                    ["yes", "no"]
                )

            submitted = st.form_submit_button(
                "Assess application",
                use_container_width=True
            )

        if submitted:

            if not business_name.strip():
                st.error("Please enter a business name.")

            elif monthly_expenses + existing_debt > monthly_revenue:
                st.error(
                    "The entered expenses and existing debt exceed "
                    "monthly revenue. Please review the figures."
                )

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
                }])

                model_input = model_input[
                    model_bundle["features"]
                ]

                probability = float(
                    model_bundle["model"].predict_proba(
                        model_input
                    )[0][1]
                )

                grade = get_grade(probability)

                cash_flow = (
                    monthly_revenue - monthly_expenses - existing_debt
                )

                application = {
                    "business": business_name,
                    "category": business_type,
                    "city": city,
                    "business_age": business_age,
                    "amount": loan_amount,
                    "purpose": loan_purpose,
                    "revenue": monthly_revenue,
                    "expenses": monthly_expenses,
                    "debt": existing_debt,
                    "cash_flow": cash_flow,
                    "pd": probability,
                    "grade": grade,
                    "status": "Review required"
                }

                st.session_state.applications.append(application)

                st.session_state.latest_assessment = application

                st.success("Application assessed successfully.")

    if "latest_assessment" in st.session_state:

        result = st.session_state.latest_assessment

        st.divider()
        st.subheader("Your assessment results")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Default probability",
            f"{result['pd']:.1%}"
        )

        c2.metric("Risk grade", result["grade"])

        c3.metric(
            "Monthly available cash flow",
            money(result["cash_flow"])
        )

        st.caption(
            "This assessment supports review of the application. It does not by itself "
            "approve or decline a financing request."
        )

# ==================================================
# PAGE 3 — CREDIT INTELLIGENCE
# ==================================================

elif page == "Credit Intelligence":

    heading(
        "VEYRA INTELLIGENCE",
        "Understand risk. See beyond numbers.",
        "A structured view of borrower risk and credit profiles."
    )

    if model_bundle is None:
        st.error("The trained credit model could not be found.")
    else:
        st.success("Credit assessment system is ready.")
        st.info(
            "Use this section to understand the risk grades, review the latest "
            "application assessment and see how the classification threshold works."
        )

        st.metric(
            "Decision threshold",
            f"{model_bundle['threshold']:.0%}"
        )

        st.markdown("### Risk classification framework")

        grades = pd.DataFrame({
            "Grade": ["A", "B", "C", "D", "E"],
            "Default probability range": [
                "0–3%", "3–7%", "7–15%", "15–25%", "Above 25%"
            ],
            "Interpretation": [
                "Very low risk", "Low risk", "Moderate risk",
                "High risk", "Very high risk"
            ]
        })

        st.dataframe(grades, hide_index=True, use_container_width=True)

        if "latest_assessment" in st.session_state:

            result = st.session_state.latest_assessment

            st.divider()
            st.subheader("Latest application assessment")

            st.write("Business:", result["business"])
            st.write("Default probability:", f"{result['pd']:.2%}")
            st.write("Risk grade:", result["grade"])

            st.progress(result["pd"])

            st.caption(
                "Risk grades group the probability into categories. They are separate "
                "from the model's 40% classification threshold."
            )
        else:
            st.info(
                "Submit an application in the Borrow section to see "
                "an assessment here."
            )

        st.divider()
        with st.expander("Credit model methodology and important information"):
            st.write(
                "VEYRA's current model was trained on 1,000 historical consumer-credit "
                "records. The dataset is not a verified sample of Pakistani SMEs, so "
                "its probability outputs should not be treated as validated predictions "
                "for Pakistani businesses. A production credit system would require "
                "local data validation, fairness testing, human review and applicable "
                "regulatory approvals."
            )
            st.caption(
                "The risk-grade bands group the probability into categories. They are "
                "separate from the model's 40% classification threshold."
            )

# ==================================================
# PAGE 4 — MARKETPLACE
# ==================================================

elif page == "Marketplace":

    heading(
        "LENDING MARKETPLACE",
        "Discover funding opportunities.",
        "Review business financing requests and allocate funds to opportunities."
    )

    st.info(
        "How it works: review each business, check its funding request and risk grade, "
        "then enter an allocation amount. Your allocation is added to your Portfolio."
    )

    if not st.session_state.applications:

        st.info(
            "No business listings are available yet. Submit a financing application "
            "in Business Financing to create the first listing."
        )

    else:

        for index, application in enumerate(
            st.session_state.applications
        ):

            st.markdown("---")

            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                st.subheader(application["business"])
                st.caption(
                    f"{application['category']} • "
                    f"{application['city']}"
                )
                st.write("Purpose:", application["purpose"])

            with col2:
                st.metric(
                    "Funding requested",
                    money(application["amount"])
                )
                st.write("Risk grade:", application["grade"])

            with col3:
                st.metric(
                    "Default probability",
                    f"{application['pd']:.1%}"
                )

                if application["grade"] == "E":
                    st.error("Further review required")
                else:
                    st.info("Eligible for marketplace review")

                    investment = st.number_input(
                        "Allocation amount (Rs.)",
                        min_value=1000,
                        max_value=int(application["amount"]),
                        value=min(10000, int(application["amount"])),
                        step=1000,
                        key=f"investment_{index}"
                    )

                    if st.button(
                        "Allocate funds",
                        key=f"invest_{index}"
                    ):

                        remaining = application["amount"] - sum(
                            i["amount"] for i in
                            st.session_state.investments
                            if i["business"] == application["business"]
                        )

                        if investment > remaining:
                            st.error("Amount exceeds remaining funding.")
                        else:
                            st.session_state.investments.append({
                                "business": application["business"],
                                "amount": investment,
                                "grade": application["grade"]
                            })

                            st.success("Allocation recorded in your Portfolio.")



# ==================================================
# PAGE 5 — PORTFOLIO
# ==================================================

elif page == "Portfolio":

    heading(
        "MY PORTFOLIO",
        "Your portfolio, at a glance.",
        "Review your allocations, supported businesses and repayment scenarios."
    )

    st.info(
        "Your Portfolio brings your recorded allocations together. Review how much "
        "you have allocated, which businesses you support and the repayment calculator."
    )

    investments = st.session_state.investments

    total_invested = sum(
        i["amount"] for i in investments
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Total allocated", money(total_invested))
    c2.metric("Allocations made", len(investments))
    c3.metric(
        "Businesses supported",
        len(set(i["business"] for i in investments))
    )

    st.divider()

    if investments:

        portfolio_df = pd.DataFrame(investments)

        st.subheader("Portfolio distribution")

        fig = px.pie(
            portfolio_df,
            values="amount",
            names="business",
            hole=0.55,
            title="Allocation distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Your allocations")

        st.dataframe(
            portfolio_df,
            hide_index=True,
            use_container_width=True
        )

    else:
        st.info(
            "Your portfolio is currently empty. "
            "Visit the Marketplace, choose a business listing and record an allocation to see it appear here."
        )

    st.divider()
    st.subheader("Repayment calculator")

    principal = st.number_input(
        "Financing amount (Rs.)",
        min_value=1000,
        value=20000,
        step=1000
    )

    annual_rate = st.slider(
        "Annual interest rate (%)",
        5.0, 30.0, 15.0
    )

    months = st.slider(
        "Repayment duration (months)",
        3, 36, 12
    )

    monthly_rate = annual_rate / 1200

    if monthly_rate > 0:
        payment = (
            principal * monthly_rate *
            (1 + monthly_rate) ** months /
            ((1 + monthly_rate) ** months - 1)
        )
    else:
        payment = principal / months

    st.metric("Monthly repayment", money(payment))

    st.caption(
        "Calculated using fixed monthly instalments. Actual financing terms may differ."
    )

# ==================================================
# PAGE 6 — ANALYTICS
# ==================================================

elif page == "Analytics":

    heading(
        "PLATFORM ANALYTICS",
        "The numbers behind the network.",
        "Monitor financing activity, allocations and platform revenue."
    )

    st.info(
        "Analytics summarizes the financing requests and allocations recorded in "
        "VEYRA, then calculates platform fee revenue using the selected fee rate."
    )

    applications = st.session_state.applications
    investments = st.session_state.investments

    requested = sum(a["amount"] for a in applications)
    invested = sum(i["amount"] for i in investments)

    fee_rate = st.slider(
        "Origination fee (%)",
        0.0, 5.0, 2.0
    )

    gross_revenue = invested * fee_rate / 100

    c1, c2, c3 = st.columns(3)

    c1.metric("Total requested", money(requested))
    c2.metric("Total allocated", money(invested))
    c3.metric("Origination fee revenue", money(gross_revenue))

    st.divider()

    st.subheader("Funding summary")

    chart_data = pd.DataFrame({
        "Category": ["Funding requested", "Funding allocated"],
        "Amount": [requested, invested]
    })

    fig = px.bar(
        chart_data,
        x="Category",
        y="Amount",
        color="Category",
        title="Funding activity (PKR)"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Revenue model")

    st.write("""
    VEYRA's revenue model can include:

    - **Origination fees:** charged when financing is successfully arranged.
    - **Servicing fees:** charged for administering financing and repayments.
    - **Platform services:** additional tools and services for businesses and lenders.
    """)

    st.caption(
        "The revenue figure is calculated from recorded allocations and the selected "
        "origination fee. Gross revenue is not the same as net profit."
    )

    st.caption(
        "Figures update as activity is recorded during your session."
    )

# ---------------- FOOTER ---------------------------

st.divider()

st.markdown(
    "<center><b>VEYRA</b> · Finance, reimagined.</center>",
    unsafe_allow_html=True
)

with st.expander("Platform information"):
    st.caption(
        "VEYRA is currently in product validation. Actions recorded in this app do not "
        "move real money, verify identity or create legally binding financing agreements. "
        "The current credit model uses historical consumer-credit data and has not been "
        "validated for Pakistani SMEs. A real-world launch would require local validation, "
        "operational controls and regulatory authorization."
    )
