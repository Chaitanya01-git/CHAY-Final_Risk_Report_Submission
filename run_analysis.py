import pandas as pd
import numpy as np
import plotly.express as px
import plotly.io as pio

pio.templates.default = "plotly_white"

print("🚀 IDC Datathon Churn Analysis – Cleaning & Scoring")

# ---- 1. LOAD DATA ----
user_profiles = pd.read_csv('USER_PROFILES.csv')
usage_logs = pd.read_csv('USAGE_LOGS.csv')
support_tickets = pd.read_csv('SUPPORT_TICKETS.csv')
billing_status = pd.read_csv('BILLING_STATUS.csv')

print("✅ Loaded all datasets")

# ---- 2. BASIC CLEANING ----
usage_logs['Log_Timestamp'] = pd.to_datetime(usage_logs['Log_Timestamp'])
support_tickets['Date_Opened'] = pd.to_datetime(support_tickets['Date_Opened'])
billing_status['Last_Login_Date'] = pd.to_datetime(billing_status['Last_Login_Date'])

# Danger Zone windows from PDF
current_start = pd.Timestamp('2025-11-23')
current_end   = pd.Timestamp('2025-11-30')
prev_start    = pd.Timestamp('2025-11-16')
prev_end      = pd.Timestamp('2025-11-22')

# ---- 3. USAGE FEATURES ----
usage_logs['Date'] = usage_logs['Log_Timestamp'].dt.date

current_mask = (usage_logs['Log_Timestamp'] >= current_start) & (usage_logs['Log_Timestamp'] <= current_end)
prev_mask    = (usage_logs['Log_Timestamp'] >= prev_start) & (usage_logs['Log_Timestamp'] <= prev_end)

current_usage = (
    usage_logs[current_mask]
    .groupby('User_ID')['Session_Duration_Min']
    .sum()
    .rename('Current_Usage_Min')
)

prev_usage = (
    usage_logs[prev_mask]
    .groupby('User_ID')['Session_Duration_Min']
    .sum()
    .rename('Prev_Usage_Min')
)

usage_features = pd.concat([current_usage, prev_usage], axis=1).fillna(0)
usage_features['Usage_Change'] = usage_features['Current_Usage_Min'] - usage_features['Prev_Usage_Min']
usage_features['Usage_Drop_Flag'] = (usage_features['Usage_Change'] < 0).astype(int)

print("✅ Built usage features")

# ---- 4. SUPPORT TICKET FEATURES ----
recent_tickets = support_tickets[
    (support_tickets['Date_Opened'] >= current_start) &
    (support_tickets['Date_Opened'] <= current_end)
]

open_tickets = recent_tickets[recent_tickets['Status'].str.lower() == 'open']
high_sev = open_tickets[open_tickets['Severity'].str.lower().isin(['high', 'critical'])]

ticket_features = (
    high_sev.groupby('User_ID')['Ticket_ID']
    .count()
    .rename('Recent_High_Open_Tickets')
)

print("✅ Built support ticket features")

# ---- 5. BILLING FEATURES ----
billing_features = billing_status.copy()
billing_features['Cancellation_Requested'] = billing_features['Cancellation_Requested'].astype(int)
billing_features['Payment_Issue_Flag'] = billing_features['Payment_Issue_Flag'].astype(int)

print("✅ Prepared billing features")

# ---- 6. MASTER TABLE (LEFT JOIN FROM USER_PROFILES) ----
master = user_profiles.merge(usage_features, on='User_ID', how='left')
master = master.merge(ticket_features, on='User_ID', how='left')
master = master.merge(
    billing_features[['User_ID', 'Payment_Issue_Flag', 'Cancellation_Requested']],
    on='User_ID', how='left'
)

master[['Current_Usage_Min', 'Prev_Usage_Min', 'Usage_Change', 'Usage_Drop_Flag']] = \
    master[['Current_Usage_Min', 'Prev_Usage_Min', 'Usage_Change', 'Usage_Drop_Flag']].fillna(0)
master['Recent_High_Open_Tickets'] = master['Recent_High_Open_Tickets'].fillna(0)

print("✅ Master table shape:", master.shape)

# ---- 7. NORMALIZED RISK SCORE (0–1) ----
usage_drop_norm = (-master['Usage_Change']).clip(lower=0)
usage_drop_norm = usage_drop_norm / usage_drop_norm.max() if usage_drop_norm.max() > 0 else usage_drop_norm

ticket_norm = master['Recent_High_Open_Tickets']
ticket_norm = ticket_norm / ticket_norm.max() if ticket_norm.max() > 0 else ticket_norm

tier_map = {'Basic': 0.3, 'Standard': 0.6, 'Premium': 1.0}
master['Tier_Score'] = master['Subscription_Tier'].map(tier_map).fillna(0.5)

master['Risk_Score'] = (
    0.4 * usage_drop_norm +
    0.25 * ticket_norm +
    0.2  * master['Cancellation_Requested'] +
    0.1  * master['Payment_Issue_Flag'] +
    0.05 * master['Tier_Score']
)

def risk_tier(score):
    # You define these cutoffs; this makes a visible High segment
    if score >= 0.55:
        return 'High'
    elif score >= 0.35:
        return 'Medium'
    else:
        return 'Low'

master['Risk_Tier'] = master['Risk_Score'].apply(risk_tier)

def primary_reason(row) -> str:
    if row['Cancellation_Requested'] == 1:
        return 'Cancellation Requested'
    if row['Payment_Issue_Flag'] == 1:
        return 'Failed Payment'
    if row['Recent_High_Open_Tickets'] > 0:
        return 'High Severity Ticket'
    if row['Usage_Drop_Flag'] == 1:
        return f'Usage Drop ({abs(row["Usage_Change"]):.0f} mins)'
    return 'Stable Usage'

master['Primary_Reason'] = master.apply(primary_reason, axis=1)

# ---- 9. SORT & EXPORT FINAL CSV (ACTIONABLE OUTPUT) ----
# Sort primarily by Risk_Score, secondarily by Monthly_Charge as per PDF
final = master.sort_values(
    by=['Risk_Score', 'Monthly_Charge'],
    ascending=[False, False]
)[['User_ID', 'Risk_Score', 'Risk_Tier', 'Primary_Reason']]

final.to_csv('FinalRiskReport.csv', index=False)

print("📁 Saved FinalRiskReport.csv with", final.shape[0], "users")
print("🎯 Top 5 high-risk users:")
print(final.head())

# ---- 10. MERGE BACK FOR VISUALS (OPTIONAL, FOR POWER BI OR ANALYSIS) ----
viz_df = master.merge(final, on='User_ID', how='left', suffixes=('', '_final'))
viz_df['Risk_Score'] = viz_df['Risk_Score_final']
viz_df['Risk_Tier'] = viz_df['Risk_Tier_final']
viz_df['Primary_Reason'] = viz_df['Primary_Reason_final']
viz_df = viz_df.drop(columns=[c for c in viz_df.columns if c.endswith('_final')])

print("🔎 Viz df rows:", len(viz_df))
print("Risk tier counts:")
print(viz_df['Risk_Tier'].value_counts(dropna=False))

print("✅ Pipeline finished – CSV ready for Power BI dashboard.")
