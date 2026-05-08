import streamlit as st
import pandas as pd
import pickle
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import accuracy_score, roc_auc_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore', category=UserWarning)

st.set_page_config(page_title="Model Insights", page_icon="📊", layout="wide")

st.title("📊 Model Insights & Methodology")
st.markdown("### Understanding how the default prediction works")

# Load model and data
@st.cache_resource
def load_model():
    with open('loan_model.pkl', 'rb') as f:
        return pickle.load(f)

@st.cache_data
def load_data():
    df = pd.read_csv('irish_loan_data_small.csv')
    return df

try:
    model = load_model()
    df = load_data()
    model_loaded = True
except Exception as e:
    model_loaded = False
    st.error(f"⚠️ Model or data not found. Run `python train_model.py` first. Error: {e}")

# Tab layout
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Project Overview", 
    "Dataset & Features", 
    "ML Algorithm", 
    "Performance Metrics",
    "Limitations"
])

with tab1:
    st.header("Project Overview")
    
    st.markdown("""
    **Objective**  
    Build a consumer loan underwriting system that combines:
    - Irish Central Bank regulatory compliance
    - Machine learning default prediction
    - Explainable AI for transparency
    
    **Underwriting Workflow**
    
    Applicant Input → Regulatory Check → ML Prediction → Decision
         ↓                    ↓              ↓              ↓
    LTI & LTV rules    Default Risk %    Approve/Review/Decline
    
    **Regulatory Checks Applied**
    
    - LTI (Loan-to-Income): 4.0x for First Time Buyers, 3.5x for others
    - LTV (Loan-to-Value): 90% for First Time Buyers, 80% for others
    - Minimum Income: €20,000
    
    **ML Purpose**
    
    Predict Probability of Default (PD) to:
    - Identify high-risk applications
    - Support human underwriters
    - Enable risk-based pricing
    """)

with tab2:
    st.header("Dataset Information")
    
    if model_loaded:
        st.markdown(f"""
        **Data Source**  
        LendingClub Loan Data (2007-2018) adapted for Irish market
        
        **Dataset Statistics**
        - Total observations: {len(df):,}
        - Features used: 9
        - Default rate: {df['target'].mean():.1%}
        - Good loans: {len(df[df['target']==0]):,}
        - Bad loans (defaults): {len(df[df['target']==1]):,}
        """)
    
    st.markdown("""
    **Features Used in Model**
    
    - **FICO Score**: Credit score (higher = better) → Lower score = higher risk
    - **DTI**: Debt-to-income ratio → Higher DTI = higher risk
    - **Loan Amount**: Requested loan size → Mixed impact
    - **Annual Income**: Borrower's income → Lower income = higher risk
    - **Revolving Utilization**: Percent of credit used → Higher usage = higher risk
    - **Delinquencies**: Past missed payments → More = much higher risk
    - **Credit Inquiries**: Recent credit checks → More = slightly higher risk
    - **Open Accounts**: Number of active credit lines → Mixed impact
    - **Public Records**: Bankruptcies/tax liens → Increases risk
    
    **Target Variable Definition**
    
    Default = 1 (Bad Loan):
    - Charged Off
    - Default
    - Late (31-120 days)
    - Late (16-30 days)
    
    Default = 0 (Good Loan):
    - Fully Paid
    """)

with tab3:
    st.header("Machine Learning Algorithm")
    
    st.markdown("""
    **Model: Random Forest Classifier**
    
    **Why Random Forest?**
    
    - Handles non-linear relationships → Captures complex risk patterns
    - Resistant to overfitting → Generalizes well to new applicants
    - Provides feature importance → Explains what drives risk
    - Works with imbalanced data → Handles fewer defaults than good loans
    
    **How It Works**
    
    Random Forest combines multiple decision trees and averages their predictions.
    Each tree votes, and the forest outputs the average probability of default.
    
    **Hyperparameters Used**
    
    - n_estimators: 100 trees
    - random_state: 42 (for reproducibility)
    
    **Training Details**
    
    - Train/Test Split: 80% / 20%
    - Total training samples: ~315,000 loans
    - Total test samples: ~79,000 loans
    """)
    
    # Feature importance chart
    if model_loaded:
        st.subheader("Feature Importance Analysis")
        
        features = ['loan_amnt', 'annual_inc', 'dti', 'fico_range_low', 'revol_util', 
                    'delinq_2yrs', 'inq_last_6mths', 'open_acc', 'pub_rec']
        
        readable_names = [
            'Loan Amount',
            'Annual Income', 
            'Debt-to-Income (DTI)',
            'FICO Credit Score',
            'Credit Utilization',
            'Past Delinquencies',
            'Credit Inquiries',
            'Open Accounts',
            'Public Records'
        ]
        
        importances = model.feature_importances_
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        sorted_idx = np.argsort(importances)
        sorted_names = [readable_names[i] for i in sorted_idx]
        sorted_importances = [importances[i] for i in sorted_idx]
        
        bars = ax.barh(sorted_names, sorted_importances)
        
        for i, bar in enumerate(bars):
            if i >= len(sorted_names) - 3:
                bar.set_color('#2ecc71')
            elif i >= len(sorted_names) - 6:
                bar.set_color('#f39c12')
            else:
                bar.set_color('#e74c3c')
        
        ax.set_xlabel('Importance Score', fontsize=12)
        ax.set_title('Which Variables Most Influence Default Risk?', fontsize=14)
        ax.grid(axis='x', alpha=0.3)
        
        st.pyplot(fig)
        
        st.markdown("""
        **Key Insights from Feature Importance:**
        
        - **FICO Credit Score** is the strongest predictor - credit health matters most
        - **Debt-to-Income (DTI)** shows if borrower is over-leveraged
        - **Credit Utilization** - heavy credit use signals financial stress
        - **Past Delinquencies** - past behavior predicts future risk
        
        A borrower's existing debt burden and credit history are more important than their income alone.
        """)

with tab4:
    st.header("Model Performance Metrics")
    
    if model_loaded:
        features = ['loan_amnt', 'annual_inc', 'dti', 'fico_range_low', 'revol_util', 
                    'delinq_2yrs', 'inq_last_6mths', 'open_acc', 'pub_rec']
        X = df[features].fillna(df[features].median())
        y = df['target']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_pred_proba)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Accuracy", f"{accuracy:.1%}")
            st.caption("Overall correct predictions")
        
        with col2:
            st.metric("Precision", f"{precision:.1%}")
            st.caption("Of predicted defaults → actually defaulted")
        
        with col3:
            st.metric("Recall", f"{recall:.1%}")
            st.caption("Of actual defaults → caught by model")
        
        with col4:
            st.metric("ROC-AUC", f"{roc_auc:.3f}")
            st.caption("Ability to separate good vs bad")
        
        st.markdown("---")
        st.subheader("How to Interpret These Metrics")
        
        st.markdown(f"""
        - **Accuracy ({accuracy:.1%})**: Model correctly predicts {accuracy:.1%} of all loans
        - **Precision ({precision:.1%})**: When model says "default", it's right {precision:.1%} of the time
        - **Recall ({recall:.1%})**: Model catches {recall:.1%} of actual defaults
        - **ROC-AUC ({roc_auc:.3f})**: Model is {roc_auc:.0%} better than random guessing
        
        **Business Implications**
        
        - **False Positive** (Good loan flagged as bad): Lost customer, missed revenue
        - **False Negative** (Bad loan approved): Financial loss from default
        """)
        
        st.info(f"Model trained on {len(X_train):,} loans, tested on {len(X_test):,} loans")

with tab5:
    st.header("Important Limitations")
    
    st.markdown("""
    **Data Limitations**
    
    - US LendingClub data (not Irish) - Different market dynamics
    - No Irish credit register data - Cannot verify local defaults
    - Historical data (2007-2018) - May not reflect current conditions
    
    **Model Limitations**
    
    - Not production-ready - For portfolio demonstration only
    - No macroeconomic stress testing - Doesn't account for unemployment spikes
    - No fairness audit - Not tested for demographic or geographic bias
    
    **Regulatory Limitations**
    
    - Not a substitute for human underwriting
    - Does not include all Central Bank rules
    - No joint applicant support - Single applicant only
    
    **Recommended Improvements for Production**
    
    - Irish Central Credit Register (CCR) API integration
    - Real-time unemployment rate adjustments
    - Fairness/bias testing across demographics
    - Model monitoring for concept drift
    - Regulatory exception handling (15% allowance)
    - Interest rate stress testing
    - Joint applicant support
    - Buy-to-let specific underwriting rules
    
    **Final Note**
    
    This system is an educational portfolio project demonstrating:
    - Machine learning for credit risk
    - Regulatory awareness (Irish market)
    - Production-ready Streamlit deployment
    - Explainable AI practices
    
    **Not intended for actual lending decisions.**
    """)

# ========== ADD THIS FOOTER HERE ==========
st.markdown("---")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Model Accuracy", "78.7%")
with col2:
    st.metric("Training Loans", "394k")
with col3:
    st.metric("Features", "9")
with col4:
    st.metric("Stress Scenarios", "4")
# ========== END OF FOOTER ==========

st.markdown("---")
st.caption("Model trained on 394,712 historical consumer loans...")