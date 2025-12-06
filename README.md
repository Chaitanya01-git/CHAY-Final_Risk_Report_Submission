# 🚀 IDC Datathon 2025 – Customer Churn Risk Analysis

This repository contains my complete solution for the IDC Datathon held at REVA University.  
The objective of this challenge was to identify customers with a high likelihood of churn using usage logs, billing data, and support ticket history.

---

## 📁 Project Structure



📦 datathon-churn-analysis
│
├── run_analysis.py # Main script for cleaning, feature engineering, scoring, and dashboard generation
├── FinalRiskReport.csv # Final ranked churn-risk output
├── dashboard_risk_distribution.html
├── dashboard_risk_tiers.html
├── dashboard_usage_trends.html
├── dashboard_reason_breakdown.html
│
├── USER_PROFILES.csv
├── USAGE_LOGS.csv
├── SUPPORT_TICKETS.csv
├── BILLING_STATUS.csv
│
└── README.md # Project documentation


---

## 🔍 Problem Overview

The task is to evaluate the churn risk of customers from multiple datasets and generate:

- A **risk score (0–1)**
- A **risk tier** (Critical / Medium / Low)
- A **primary reason** for churn
- A sorted report of all users by churn probability

---

## 🧠 Feature Engineering

The following features were derived:

### ✔ Usage Features
- `Current_Usage_Min` (last 7 days)
- `Prev_Usage_Min` (previous 7 days)
- `Usage_Change`
- `Usage_Drop_Flag`

### ✔ Billing Features
- `Payment_Issue_Flag`
- `Cancellation_Requested`

### ✔ Support Ticket Features
- `Recent_High_Open_Tickets`

### ✔ Subscription Tier Weighting
- Basic → 0.3  
- Standard → 0.6  
- Premium → 1.0  

---

## 🎯 Risk Scoring Logic



Risk Score =
0.40 * Usage Drop

0.25 * High Severity Tickets

0.20 * Cancellation Requested

0.10 * Payment Issues

0.05 * Subscription Tier Score


### **Risk Tiers**
- `Critical` → score ≥ 0.80  
- `Medium` → score ≥ 0.50  
- `Low` → score < 0.50  

---

## 📊 Dashboard (Power BI / HTML)

Generated visuals include:

- Risk Score Distribution  
- Users by Risk Tier  
- Usage Trend (Current vs Previous)  
- Primary Reason Breakdown  
- Top Critical Users  

All charts are saved as HTML for easy viewing.

---

## ▶️ How to Run the Script

Make sure you have Python 3.10+ installed.

Install dependencies:

pip install pandas numpy plotly


Run the analysis:

python run_analysis.py


This will:
✔ Clean data
✔ Generate features
✔ Compute risk score
✔ Generate final CSV
✔ Create dashboard charts

🏆 Datathon Deliverables Included

FinalRiskReport.csv

Automated scoring script

Dashboard charts

Clean GitHub documentation (this README)

















































