import streamlit as st
st.set_page_config(page_title="Irish Loan Underwriting System", page_icon="🇮🇪", layout="wide")

st.title("🇮🇪 Consumer Loan Underwriting & Default Prediction System")
st.markdown("### Central Bank of Ireland Compliant (2026 Rules)")
st.markdown("---")

st.info("👈 **Select a page from the sidebar** to get started")
st.markdown("""
### Welcome

This system demonstrates a complete **consumer loan underwriting workflow** for the Irish market:

- ✅ **Regulatory Compliance** - Central Bank LTI & LTV rules
- ✅ **ML Default Prediction** - Random Forest model
- ✅ **Explainable AI** - Feature importance & risk factors

### Navigation

| Page | Purpose |
|------|---------|
| 🏦 **Underwriting Dashboard** | Test loan applications & get predictions |
| 📊 **Model Insights** | Understand how the model works |

---
*Educational demonstration for portfolio purposes*
""")