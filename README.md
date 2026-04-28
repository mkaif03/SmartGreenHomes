# SmartGreenHomes: AI-Driven Resource Monitoring 🍃

An end-to-end IoT simulation and monitoring dashboard that uses Machine Learning to detect consumption anomalies in real-time.

### 🚀 Core Features
* **Behavioral Simulation:** Synthetic data generation for Electricity, Water, and Gas based on human activity patterns.
* **Predictive Brain:** Multi-model architecture using Linear Regression (Trend Analysis) and Isolation Forests (Anomaly Detection).
* **Autonomous Alerting:** Secure SMTP email system with state-locked user inputs and a 1-minute cooldown period to prevent notification fatigue.
* **Professional Reporting:** On-demand PDF generation of monthly usage statistics.

### 🛠️ Tech Stack
* **Language:** Python 3.x
* **Dashboard:** Streamlit
* **ML Libraries:** Scikit-Learn, Pandas, Joblib
* **Visuals:** Plotly
* **Reporting:** ReportLab

### ⚙️ Installation & Usage
1. **Clone the Repo:** `git clone https://github.com/yourusername/SmartGreenHomes.git`
2. **Install Deps:** `pip install streamlit pandas scikit-learn joblib reportlab plotly`
3. **Train Models:** `python src/ml_logic.py`
4. **Launch App:** `streamlit run app.py`