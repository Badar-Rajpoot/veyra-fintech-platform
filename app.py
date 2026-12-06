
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

:root {
    --violet: #8372B8;
    --mint: #A6C9B6;
    --peach: #E9BBA9;
    --blue: #A9C7DF;
}

.stApp {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'DM Sans', sans-serif;
    letter-spacing: -1px;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(42px, 6vw, 76px);
    line-height: 1.08;
    text-align: center;
    background: linear-gradient(100deg, #8372B8, #C58EAA, #78AFA0);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    padding: 18px 0;
}

.hero-subtitle {
    text-align: center;
    font-size: 17px;
    opacity: 0.75;
    margin-bottom: 30px;
}

.metric-panel {
    padding: 22px;
    border-radius: 18px;
    background: linear-gradient(135deg,
        rgba(131,114,184,0.13),
        rgba(166,201,182,0.13));
    border: 1px solid rgba(131,114,184,0.18);
}

.section-label {
    color: #9585C4;
    font-weight: 700;
    letter-spacing: 2px;
    font-size: 12px;
    text-transform: uppercase;
}

.stButton > button {
    border-radius: 12px;
    border: 0;
    font-weight: 700;
    transition: all .25s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 7px 20px rgba(131,114,184,.2);
}

[data-testid="stSidebar"] {
    border-right: 1px solid rgba(131,114,184,.2);
}

div[data-testid="stMetric"] {
    background: rgba(131,114,184,.08);
    padding: 16px;
    border-radius: 14px;
}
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
        "Appearance",
        ["Light", "Dark"],
        index=0 if st.session_state.theme == "Light" else 1
    )

    st.caption("An educational fintech prototype")
    st.caption("© 2026 VEYRA")

# ---------------- DARK MODE -----------------------

if st.session_state.theme == "Dark":
    st.markdown("""
    <style>
    .stApp {
        background: #211D2C;
        color: #F1ECF7;
    }
    [data-testid="stSidebar"] {
        background: #292336;
    }
    .metric-panel {
        background: linear-gradient(135deg,
            rgba(131,114,184,.22),
            rgba(166,201,182,.13));
    }
    </style>
    """, unsafe_allow_html=True)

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
        st.write("Explore simulated lending opportunities.")

    with col3:
        st.markdown("### ✦ Understand")
        st.write("Explore data-driven credit risk assessment.")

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
    c3.metric("Simulated investments", money(total_invested))

    st.divider()

    st.subheader("How VEYRA works")

    st.markdown("""
    **01 — Apply:** A business submits its funding requirements.

    **02 — Assess:** Credit Intelligence estimates default risk
    using a trained machine-learning model.

    **03 — Connect:** Eligible opportunities appear in the
    simulated lending marketplace.

    **04 — Track:** Lenders can monitor simulated allocations
    and repayment scenarios.
    """)

    st.info(
        "VEYRA is an educational prototype. All lending, "
        "investment and repayment activity is simulated."
    )

# ==================================================
# PAGE 2 — BORROW
# ==================================================

elif page == "Borrow":

    heading(
        "BORROWER SPACE",
        "Give your business room to grow.",
        "Submit a fictional business application for the prototype."
    )

    if model_bundle is None:
        st.error("Credit model file is missing. Check your GitHub repository.")
    else:
        st.caption(
            "The experimental credit model uses historical consumer-credit "
            "features. It has not been validated for Pakistani businesses."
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
            st.subheader("Experimental model inputs")

            st.caption(
                "These fields correspond to the historical German "
                "Credit dataset, not verified Pakistani SME information. "
                "Use fictional values only."
            )

            col1, col2 = st.columns(2)

            with col1:
                checking_status = st.selectbox(
                    "Checking account status",
                    ["<0", "0<=X<200", ">=200", "no checking"]
                )

                duration = st.number_input(
                    "Historical credit duration (months)",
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
                    "Historical credit purpose",
                    [
                        "radio/tv", "education", "furniture/equipment",
                        "new car", "used car", "domestic appliance",
                        "repairs", "business", "vacation/others",
                        "retraining"
                    ]
                )

                credit_amount = st.number_input(
                    "Historical dataset credit amount (dataset units)",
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
                    "Installment commitment (1–4)",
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
                    "Years at current residence (category)",
                    [1, 2, 3, 4]
                )

                property_magnitude = st.selectbox(
                    "Property category",
                    [
                        "real estate", "life insurance",
                        "car", "no known property"
                    ]
                )

                age = st.number_input("Age (fictional)", 18, 100, 30)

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
                st.error("Please enter a fictional business name.")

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
            "Estimated default probability",
            f"{result['pd']:.1%}"
        )

        c2.metric("Risk grade", result["grade"])

        c3.metric(
            "Monthly available cash flow",
            money(result["cash_flow"])
        )

        st.warning(
            "This is an experimental model estimate, not an "
            "approval, rejection or verified credit decision."
        )

# ==================================================
# PAGE 3 — CREDIT INTELLIGENCE
# ==================================================

elif page == "Credit Intelligence":

    heading(
        "VEYRA INTELLIGENCE",
        "Understand risk. See beyond numbers.",
        "An experimental machine-learning credit assessment."
    )

    if model_bundle is None:
        st.error("The trained credit model could not be found.")
    else:
        st.success("Trained VEYRA credit model loaded successfully.")

        st.metric(
            "Decision threshold",
            f"{model_bundle['threshold']:.0%}"
        )

        st.markdown("### Risk classification framework")

        grades = pd.DataFrame({
            "Grade": ["A", "B", "C", "D", "E"],
            "Illustrative default probability": [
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
            st.subheader("Latest borrower assessment")

            st.write("Business:", result["business"])
            st.write("Estimated probability:", f"{result['pd']:.2%}")
            st.write("Illustrative grade:", result["grade"])

            st.progress(result["pd"])

            st.caption(
                "The grade bands are illustrative and separate from "
                "the model's 0.40 classification threshold."
            )
        else:
            st.info(
                "Submit an application in the Borrow section to see "
                "an assessment here."
            )

        st.divider()
        st.subheader("Model limitations")

        st.write("""
        - The training data contains 1,000 historical consumer-credit records.
        - It does not represent a verified Pakistani SME lending population.
        - The probability estimate is experimental.
        - Real credit decisions require broader validation, fairness testing,
          human review and appropriate regulatory compliance.
        """)

# ==================================================
# PAGE 4 — MARKETPLACE
# ==================================================

elif page == "Marketplace":

    heading(
        "LENDING MARKETPLACE",
        "Discover funding opportunities.",
        "Fictional listings for demonstration purposes."
    )

    if not st.session_state.applications:

        st.info(
            "There are no borrower applications yet. "
            "Create one in the Borrow section."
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
                    "Estimated default risk",
                    f"{application['pd']:.1%}"
                )

                if application["grade"] == "E":
                    st.error("High-risk review")
                else:
                    st.info("Eligible for demo listing")

                    investment = st.number_input(
                        "Simulated allocation (Rs.)",
                        min_value=1000,
                        max_value=int(application["amount"]),
                        value=min(10000, int(application["amount"])),
                        step=1000,
                        key=f"investment_{index}"
                    )

                    if st.button(
                        "Simulate investment",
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

                            st.success("Simulated allocation recorded.")

    st.caption(
        "No actual lending, investment or money transfer takes place."
    )

# ==================================================
# PAGE 5 — PORTFOLIO
# ==================================================

elif page == "Portfolio":

    heading(
        "INVESTOR SPACE",
        "Your portfolio, at a glance.",
        "Track fictional lending allocations."
    )

    investments = st.session_state.investments

    total_invested = sum(
        i["amount"] for i in investments
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Total allocated", money(total_invested))
    c2.metric("Number of allocations", len(investments))
    c3.metric(
        "Unique businesses",
        len(set(i["business"] for i in investments))
    )

    st.divider()

    if investments:

        portfolio_df = pd.DataFrame(investments)

        st.subheader("Allocation breakdown")

        fig = px.pie(
            portfolio_df,
            values="amount",
            names="business",
            hole=0.55,
            title="Investment distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Your investments")

        st.dataframe(
            portfolio_df,
            hide_index=True,
            use_container_width=True
        )

    else:
        st.info(
            "Your portfolio is currently empty. "
            "Explore the Marketplace to simulate an allocation."
        )

    st.divider()
    st.subheader("Illustrative repayment scenario")

    principal = st.number_input(
        "Example investment amount (Rs.)",
        min_value=1000,
        value=20000,
        step=1000
    )

    annual_rate = st.slider(
        "Illustrative annual interest rate (%)",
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

    st.metric("Estimated monthly repayment", money(payment))

    st.caption(
        "This is a simplified amortizing-loan illustration, "
        "not a promised return or actual repayment schedule."
    )

# ==================================================
# PAGE 6 — ANALYTICS
# ==================================================

elif page == "Analytics":

    heading(
        "PLATFORM ANALYTICS",
        "The numbers behind the network.",
        "Illustrative platform financial performance."
    )

    applications = st.session_state.applications
    investments = st.session_state.investments

    requested = sum(a["amount"] for a in applications)
    invested = sum(i["amount"] for i in investments)

    fee_rate = st.slider(
        "Illustrative origination fee (%)",
        0.0, 5.0, 2.0
    )

    gross_revenue = invested * fee_rate / 100

    c1, c2, c3 = st.columns(3)

    c1.metric("Total requested", money(requested))
    c2.metric("Total allocated", money(invested))
    c3.metric("Illustrative fee revenue", money(gross_revenue))

    st.divider()

    st.subheader("Platform funding overview")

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
    VEYRA's proposed revenue model includes:

    - Origination fees charged on successfully funded loans.
    - Servicing fees for loan administration.
    - Potential additional platform services.

    The fee shown above is a simulation. Gross fee revenue is not
    the same as net profit.
    """)

    st.caption(
        "Figures update using simulated activity during this session."
    )

# ---------------- FOOTER ---------------------------

st.divider()

st.markdown(
    "<center><b>VEYRA</b> · Finance, reimagined.</center>",
    unsafe_allow_html=True
)

st.caption(
    "Educational prototype only. No real funds, identity verification, "
    "credit approvals or financial services are provided. "
    "Not financial advice."
)

