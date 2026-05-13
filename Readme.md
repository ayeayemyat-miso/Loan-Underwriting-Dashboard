[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-Educational-green.svg)]()

#Consumer Loan Underwriting & Default Prediction System


Built with Python + Streamlit 🇮🇪

A machine learning-powered consumer loan underwriting system designed for the Irish market.  
This project combines Irish lending regulations, default prediction, and macroeconomic stress testing into an interactive dashboard.

---
## Live Dashboard Link 
https://loan-underwriting-dashboard-budorwqln62zhkzkvfo6kx.streamlit.app/


## 🚀 Features

- ✅ Irish Central Bank lending rule checks
- ✅ Loan-to-Income (LTI) & Loan-to-Value (LTV) validation
- ✅ Machine Learning default prediction
- ✅ Macroeconomic stress testing
- ✅ Joint applicant support
- ✅ Buy-to-Let loan assessment
- ✅ Explainable AI insights
- ✅ Interactive Streamlit dashboard

---

## 🏗️ System Workflow

```text
Applicant Data
      ↓
Irish Regulatory Checks
      ↓
ML Default Prediction
      ↓
Stress Testing
      ↓
Final Underwriting Decision
```

---

## 📊 Machine Learning Model

| Item | Value |
|------|------|
| Algorithm | Random Forest |
| Accuracy | 78.7% |
| ROC-AUC | 0.81 |
| Dataset | 394k+ consumer loans |

### Features Used
- Credit Score
- Income
- Debt-to-Income Ratio
- Loan Amount
- Credit Utilization
- Delinquencies

---

## 🇮🇪 Irish Lending Rules

| Rule | First-Time Buyer | Other Buyer | Buy-to-Let |
|------|------------------|-------------|------------|
| LTI Limit | 4.0x | 3.5x | 3.0x |
| LTV Limit | 90% | 80% | 70% |
| Deposit Required | 10% | 20% | 30% |

---

## 📉 Stress Testing

The system simulates economic shocks including:

- 📈 Interest rate increases
- 📉 Rising unemployment
- ⚠️ Higher default probability

---

## 🖥️ Dashboard Pages

### 1️⃣ Underwriting Dashboard
- Test loan applications
- Check Irish compliance
- Predict default risk
- Generate underwriting decisions

### 2️⃣ Model Insights
- Model performance
- Feature importance
- Methodology explanation
- Risk analytics insights

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| Python | Backend |
| Streamlit | Dashboard |
| Scikit-learn | Machine Learning |
| Pandas | Data Processing |
| NumPy | Numerical Analysis |
| Matplotlib | Visualization |

---

## 📁 Project Structure

```text
├── app.py
├── irish_rules.py
├── train_model.py
├── loan_model.pkl
├── requirements.txt
│
├── pages/
│   ├── 1_Underwriting.py
│   └── 2_Insights.py
```

---

## 🚀 Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/consumer-loan-underwriting-system.git

cd consumer-loan-underwriting-system
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Application

```bash
streamlit run app.py
```

---

## 📈 Example Results

| Scenario | Result |
|----------|---------|
| Strong Applicant | ✅ Approved |
| Medium Risk | 🟡 Human Review |
| LTI/LTV Failure | ❌ Declined |

---

## ⚠️ Limitations

- Uses LendingClub dataset instead of Irish banking data
- Educational/portfolio project only
- Not suitable for real lending decisions
- Simplified regulatory assumptions

---

## 🔮 Future Improvements

- [ ] CCR integration
- [ ] SHAP explainability
- [ ] PDF underwriting reports
- [ ] Real-time API deployment
- [ ] Fairness & bias testing

---

## 👤 Author

**Aye Aye Myat**  
MSc Finance — TU Dublin

Aspiring Banking & Financial Risk Analyst

---

## 📝 License

Educational and portfolio purposes only.

---

## ⭐ Final Note

This project demonstrates how machine learning can enhance traditional loan underwriting and financial risk analysis while aligning with Irish regulatory principles.

---

Built with Python + Streamlit
