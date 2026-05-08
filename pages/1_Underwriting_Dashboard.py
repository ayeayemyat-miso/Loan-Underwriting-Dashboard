import streamlit as st
import pandas as pd
import pickle
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from irish_rules import check_irish_rules, apply_stress_test, get_stress_scenario, calculate_affordability

st.set_page_config(page_title="Underwriting Dashboard", page_icon="🏦", layout="wide")

st.title("🏦 Loan Underwriting Dashboard")
st.markdown("### Enter applicant information below")

# Load model
@st.cache_resource
def load_model():
    with open('loan_model.pkl', 'rb') as f:
        return pickle.load(f)

try:
    model = load_model()
    model_loaded = True
except:
    model_loaded = False
    st.error("⚠️ Model not found. Run `python train_model.py` first.")

# Create two columns for input layout
col_input, col_results = st.columns([1, 1])

with col_input:
    st.subheader("📝 Applicant Information")
    
    # Loan purpose toggle (NEW!)
    property_type = st.radio(
        "Property Type / Loan Purpose",
        ["Owner Occupied (Primary Home)", "Buy-to-Let (Investment Property)"],
        help="Buy-to-let has stricter rules: 30% deposit minimum, 3x income limit"
    )
    
    is_buy_to_let = property_type == "Buy-to-Let (Investment Property)"
    
    col1, col2 = st.columns(2)
    
    with col1:
        annual_inc = st.number_input("Primary Income (€)", min_value=0, max_value=500000, value=65000, step=5000)
    
    with col2:
        # Joint applicant support (NEW!)
        has_joint = st.checkbox("Add Joint Applicant")
        if has_joint:
            joint_annual_inc = st.number_input("Joint Applicant Income (€)", min_value=0, max_value=500000, value=40000, step=5000)
        else:
            joint_annual_inc = None
    
    loan_amnt = st.number_input("Loan Amount (€)", min_value=10000, max_value=1000000, value=250000, step=10000)
    property_value = st.number_input("Property Value (€)", min_value=50000, max_value=1500000, value=300000, step=10000)
    
    col1, col2 = st.columns(2)
    with col1:
        is_first_time = st.checkbox("First Time Buyer", value=True)
    with col2:
        if not is_buy_to_let:
            st.caption("Applies to owner-occupied only")
    
    st.subheader("📊 Credit History")
    
    dti = st.slider("Debt-to-Income Ratio (%)", min_value=0, max_value=50, value=15, step=1)
    fico = st.slider("Credit Score", min_value=600, max_value=850, value=720, step=5)
    revol_util = st.slider("Credit Card Utilization (%)", min_value=0, max_value=100, value=30, step=5)
    delinq = st.number_input("Delinquencies (last 2 years)", min_value=0, max_value=10, value=0, step=1)
    inq = st.number_input("Credit Inquiries (last 6 months)", min_value=0, max_value=10, value=1, step=1)
    open_acc = st.number_input("Open Credit Accounts", min_value=1, max_value=30, value=10, step=1)
    
    st.subheader("📈 Macroeconomic Stress Tests")
    st.markdown("*See how economic shocks impact this loan*")
    
    col1, col2 = st.columns(2)
    
    with col1:
        unemployment_rate = st.slider(
            "Unemployment Rate (%)", 
            min_value=3.0, 
            max_value=15.0, 
            value=4.5, 
            step=0.5,
            help="Current Irish unemployment ~4.5%"
        )
    
    with col2:
        interest_rate_rise = st.slider(
            "Interest Rate Rise (%)", 
            min_value=0.0, 
            max_value=5.0, 
            value=0.0, 
            step=0.5,
            help="How much have rates increased from current levels?"
        )
    
    scenario_name, severity = get_stress_scenario(unemployment_rate, interest_rate_rise)
    st.info(f"**Economic Scenario:** {scenario_name}")
    
    # Affordability calculator
    st.subheader("💰 Affordability Calculator")
    interest_rate = st.slider("Mortgage Interest Rate (%)", min_value=2.0, max_value=8.0, value=5.0, step=0.5)
    loan_term = st.selectbox("Loan Term (years)", [20, 25, 30, 35], index=2)

with col_results:
    st.subheader("🏦 Regulatory Compliance Check")
    
    # Convert property type for rule check
    property_type_str = "buy_to_let" if is_buy_to_let else "owner_occupied"
    
    passed, message = check_irish_rules(
        annual_inc, loan_amnt, property_value, is_first_time, 
        joint_annual_inc, property_type_str
    )
    st.text(message)
    
    deposit = property_value - loan_amnt
    deposit_percent = (deposit / property_value) * 100
    st.info(f"💰 Deposit Required: €{deposit:,.0f} ({deposit_percent:.1f}% of property)")
    
    # Show combined income if joint
    total_income = annual_inc
    if joint_annual_inc and joint_annual_inc > 0:
        total_income += joint_annual_inc
        st.info(f"👥 Combined Income: €{total_income:,.0f}")
    
    # Affordability calculation
    monthly_payment, dti_afford, affordable = calculate_affordability(
        annual_inc, joint_annual_inc, loan_amnt, interest_rate, loan_term
    )
    
    st.subheader("📉 Affordability Check")
    
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        st.metric("Estimated Monthly Payment", f"€{monthly_payment:,.0f}")
    with col_a2:
        st.metric("Debt-to-Income Ratio", f"{dti_afford:.1f}%")
    
    if affordable:
        st.success("✅ Affordable: DTI within 35% guideline")
    else:
        st.error("❌ Not Affordable: Monthly payment exceeds 35% of income")
    
    st.subheader("🤖 Default Risk Prediction")
    
    if model_loaded:
        input_data = pd.DataFrame([[
            loan_amnt, total_income, dti, fico, revol_util, delinq, inq, open_acc, 0
        ]], columns=['loan_amnt', 'annual_inc', 'dti', 'fico_range_low', 'revol_util', 
                     'delinq_2yrs', 'inq_last_6mths', 'open_acc', 'pub_rec'])
        
        base_prob = model.predict_proba(input_data)[0][1]
        
        # Apply combined stress test
        stressed_prob, multiplier = apply_stress_test(
            base_prob, unemployment_rate, interest_rate_rise
        )
        
        # Display probabilities
        col_prob1, col_prob2, col_prob3 = st.columns(3)
        
        with col_prob1:
            st.metric("Base Probability", f"{base_prob:.1%}")
            st.caption("Normal conditions")
        
        with col_prob2:
            if interest_rate_rise > 0 or unemployment_rate > 4.5:
                delta_value = f"+{(stressed_prob - base_prob):.1%}"
                st.metric("Stressed Probability", f"{stressed_prob:.1%}", delta=delta_value, delta_color="inverse")
            else:
                st.metric("Stressed Probability", f"{stressed_prob:.1%}")
            st.caption(f"At {unemployment_rate}% UE / +{interest_rate_rise}% rates")
        
        with col_prob3:
            st.metric("Risk Multiplier", f"{multiplier:.1f}x")
        
        # Risk meter
        st.progress(stressed_prob)
        
        # Show stress components
        if multiplier > 1.0:
            st.warning(f"⚠️ Stress applied: {multiplier:.1f}x total increase")
            if unemployment_rate > 4.5:
                st.caption(f"• Unemployment: +{(unemployment_rate-4.5)*0.15:.0%}")
            if interest_rate_rise > 0:
                st.caption(f"• Interest rates: +{interest_rate_rise*0.10:.0%}")
        
        # Final decision
        all_checks_pass = passed and affordable
        
        if all_checks_pass:
            if stressed_prob < 0.15:
                st.success("🟢 LOW RISK - Recommended for Approval")
                st.balloons()
            elif stressed_prob < 0.35:
                st.success("🟢 LOW-MEDIUM RISK - Likely Approved")
            elif stressed_prob < 0.55:
                st.warning("🟡 MEDIUM RISK - Human Review Required")
            else:
                st.error("🔴 HIGH RISK - Likely Declined")
        else:
            if not passed:
                st.error("❌ Fails Central Bank regulatory check")
            if not affordable:
                st.error("❌ Fails affordability check")
        
        # Summary of all checks
        st.markdown("---")
        st.subheader("📋 Underwriting Summary")
        
        check_list = {
            "Regulatory Compliance": "✅ Pass" if passed else "❌ Fail",
            "Affordability (DTI <35%)": "✅ Pass" if affordable else "❌ Fail",
            "Default Risk": "🟢 Low" if stressed_prob < 0.35 else ("🟡 Medium" if stressed_prob < 0.55 else "🔴 High")
        }
        
        for check, status in check_list.items():
            st.write(f"{status} - {check}")

st.markdown("---")
st.caption("Central Bank LTI/LTV limits | Buy-to-let: 30% deposit, 3x income | Affordability: 35% max DTI | Stress: +15% risk per 1% UE, +10% per 1% rate rise")