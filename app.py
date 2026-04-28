import streamlit as st
import pandas as pd
import joblib
import os
import smtplib
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
from email.message import EmailMessage
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO
from src.ml_logic import ResourceBrain
import time

# EMAIL ALERT FUNCTION
def send_email_alert(recipient_email, resource, usage, predicted, limit):
    # YOUR CONFIGURATION
    SENDER_EMAIL = "kaif260403@gmail.com"
    APP_PASSWORD = "huci oxex aaig fyrj"
    
    msg = EmailMessage()
    msg['Subject'] = f"🚨 SmartGreenHomes Alert: {resource.upper()} Over Limit"
    msg['From'] = f"SmartGreenHomes AI <{SENDER_EMAIL}>"
    msg['To'] = recipient_email

    # Professional Content Body
    content = f"""
    🏠 SmartGreenHomes Monitoring Alert
    ------------------------------------
    Our system has detected a consumption spike.

    Resource: {resource.replace('_', ' ').title()}
    Detected Usage: {usage}
    Typical Usage (ML Prediction): {predicted:.2f}
    Daily Budget: {limit:.2f}

    TIME OF ALERT: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

    Automated Analysis:
    The current usage is {((usage/predicted)-1)*100:.1f}% higher than your historical average for this hour.
    
    Please verify if an appliance was left on or if there is a potential leak.
    """
    msg.set_content(content)

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(SENDER_EMAIL, APP_PASSWORD)
            smtp.send_message(msg)
        st.success(f"✅ Real-time alert delivered to {recipient_email}")
    except Exception as e:
        st.error(f"Failed to send email. Ensure App Password is correct. Error: {e}")

# --- SESSION STATE INITIALIZATION ---
if 'last_alert_time' not in st.session_state:
    # We create a dictionary to track Electricity, Water, and Gas separately
    st.session_state.last_alert_time = {
        'electricity_kwh': 0,
        'water_liters': 0,
        'gas_m3': 0
    }
if 'email_locked' not in st.session_state:
    st.session_state.email_locked = False
if 'user_email' not in st.session_state:
    st.session_state.user_email = ""

# --- SIDEBAR: SECURE NOTIFICATION SETTINGS ---
st.sidebar.header("📩 Notification Settings")

if not st.session_state.email_locked:
    # Initial Entry State
    email_input = st.sidebar.text_input("Enter Alert Email", placeholder="user@example.com")
    if st.sidebar.button("🔒 Lock & Enable Auto-Alerts"):
        if "@" in email_input:
            st.session_state.user_email = email_input
            st.session_state.email_locked = True
            st.rerun()
        else:
            st.sidebar.error("Please enter a valid email.")
else:
    # Immutable State
    st.sidebar.success(f"✅ Alerts active for: **{st.session_state.user_email}**")
    if st.sidebar.button("🔓 Change Email"):
        st.session_state.email_locked = False
        st.rerun()

# --- PDF GENERATION FUNCTION ---
def generate_pdf(df):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 750, "SmartGreenHomes Monthly Consumption Report")
    
    c.setFont("Helvetica", 12)
    y = 700
    resources = ['electricity_kwh', 'water_liters', 'gas_m3']
    
    for res in resources:
        total = df[res].sum()
        c.drawString(100, y, f"Total {res.replace('_', ' ').title()}: {total:.2f}")
        y -= 20
        
    c.drawString(100, y-20, f"Generated on: {pd.to_datetime('today').strftime('%Y-%m-%d')}")
    c.save()
    buffer.seek(0)
    return buffer

# --- PAGE CONFIG ---
st.set_page_config(page_title="SmartGreenHomes Pro", layout="wide")
st.title("🔋 SmartGreenHomes: Predictive Monitor")

# --- LOAD DATA & MODELS ---
@st.cache_data
def load_history():
    df = pd.read_csv('data/raw_usage.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

@st.cache_resource
def load_brains():
    brains = {}
    resources = ['electricity_kwh', 'water_liters', 'gas_m3']
    for res in resources:
        path = f'models/{res}_model.pkl'
        if os.path.exists(path):
            brains[res] = joblib.load(path)
    return brains

df_hist = load_history()
brains = load_brains()

# --- SIDEBAR: LIMITS & SIMULATION ---
st.sidebar.header("🕹️ Control Center")
sim_hour = st.sidebar.slider("Simulation Hour", 0, 23, 14)
sim_day = st.sidebar.selectbox("Day", [0,1,2,3,4,5,6], format_func=lambda x: ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][x])

st.sidebar.markdown("---")
st.sidebar.header("📈 Monthly Budgets")
limits = {
    'electricity_kwh': st.sidebar.number_input("Elec Limit (kWh)", value=300),
    'water_liters': st.sidebar.number_input("Water Limit (L)", value=5000),
    'gas_m3': st.sidebar.number_input("Gas Limit (m³)", value=40)
}

# --- MAIN DASHBOARD SECTION ---
res_tabs = st.tabs(["Electricity", "Water", "Gas"])
resource_list = ['electricity_kwh', 'water_liters', 'gas_m3']

for i, res in enumerate(resource_list):
    with res_tabs[i]:
        current_time = time.time()
        col_main, col_stats = st.columns([2, 1])
        
        friendly_name = res.split('_')[0].title()
        current_val = col_stats.number_input(f"Live {friendly_name} Input", value=1.0, key=f"in_{res}")
        
        if res in brains:
            # 1. RUN THE BRAIN
            pred, is_anomaly = brains[res].check_consumption(sim_hour, sim_day, current_val)
            daily_budget = limits[res] / 30
            is_over_budget = current_val > daily_budget
            
            with col_stats:
                st.metric("Predicted for this hour", f"{pred:.2f}")
                st.metric("Daily Budget Share", f"{daily_budget:.2f}")
                st.markdown("---")

                # --- CONDITIONAL ALERTS ---
                if is_anomaly:
                    st.error(f"🚨 {friendly_name.upper()} ANOMALY!")
                if is_over_budget:
                    st.warning(f"⚠️ {friendly_name.upper()} BUDGET ALERT!")
                
                if not is_anomaly and not is_over_budget:
                    st.success(f"✅ {friendly_name} Usage Normal")

                # --- NEW INTEGRATED EMAIL SECTION ---
                if is_anomaly or is_over_budget:
                    last_sent = st.session_state.last_alert_time[res]
                    if is_anomaly: st.error(f"🚨 {friendly_name.upper()} ANOMALY!")
                    if is_over_budget: st.warning(f"⚠️ {friendly_name.upper()} BUDGET ALERT!")
            
                    # --- AUTOMATION LOGIC ---
                    if st.session_state.email_locked:
                        if current_time - last_sent > 60:   
                            try:
                                send_email_alert(st.session_state.user_email, res, current_val, pred, daily_budget)
                                # Update the timestamp after successful send
                                st.session_state.last_alert_time[res] = current_time
                                st.toast(f"🚀 Email Sent! (Cooldown active for 60s)")
                            except Exception as e:
                                st.sidebar.error(f"Auto-Alert Failed: {e}")
                        else:
                            remaining = int(60 - (current_time - last_sent))
                            st.caption(f"⏲️ Email cooldown active. Ready in {remaining}s")
                    else:
                        st.info("💡 Lock email in sidebar to enable autonomous alerts.")
                else:
                    st.success(f"✅ {friendly_name} Usage Normal")

            # --- VISUALIZATION ---
            trend_data = df_hist.tail(24).copy()
            fig = px.line(trend_data, x='timestamp', y=res, title=f"24-Hour Trend: {friendly_name}")
            fig.add_hline(y=pred, line_dash="dash", line_color="green", annotation_text="ML Prediction")
            col_main.plotly_chart(fig, use_container_width=True)

# --- SIDEBAR DOWNLOAD SECTION ---
st.sidebar.markdown("---")
st.sidebar.header("📥 Export Data")
if st.sidebar.button("Generate PDF Report"):
    pdf_data = generate_pdf(df_hist)
    st.sidebar.download_button(
        label="Download PDF",
        data=pdf_data,
        file_name="SmartGreenHomes_Report.pdf",
        mime="application/pdf"
    )