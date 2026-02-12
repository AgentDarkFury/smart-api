import streamlit as st
import pandas as pd
import requests
import time
from sqlalchemy import create_engine
import altair as alt

# Database setup (Direct connection to read keys)
# In production, specific API endpoints should be used instead of direct DB access for security
SQLALCHEMY_DATABASE_URL = "sqlite:///./backend/sql_app_v2.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL)

st.set_page_config(page_title="Smart API Manager", layout="wide", page_icon="🚀")

# Modern UI Styling
st.markdown("""
<style>
    .metric-card {
        background-color: #262730;
        padding: 20px;
        border-radius: 10px;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

st.title("🚀 Smart API Management System")
st.markdown("### Hackathon Edition With Rate Limiting & Analytics")

# Sidebar
st.sidebar.header("🔑 Actions")

# Backend URL
BACKEND_URL = "http://localhost:8000"

def get_api_keys():
    try:
        query = "SELECT * FROM api_keys"
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        st.error(f"Error fetching API Keys: {e}")
        return pd.DataFrame()

def get_usage_logs():
    try:
        query = "SELECT * FROM usage_logs"
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        return pd.DataFrame()

# Section 1: Generate New Key
with st.sidebar.form("generate_key_form"):
    st.subheader("Generate New API Key")
    owner = st.text_input("Owner Name", "Streamlit User")
    tier = st.selectbox("Select Tier", ["free", "premium"])
    
    submitted = st.form_submit_button("Generate Key")
    if submitted:
        try:
            res = requests.post(f"{BACKEND_URL}/generate-key", params={"owner": owner, "tier": tier})
            if res.status_code == 200:
                data = res.json()
                st.sidebar.success(f"Generated Key: {data['api_key']}")
                st.sidebar.info(f"Tier: {data['tier']} (Limit: {data['limit']} req/min)")
            else:
                st.sidebar.error("Failed to generate key")
        except Exception as e:
            st.sidebar.error(f"Connection Error: {e}")

st.sidebar.markdown("---")
st.sidebar.markdown("---")
# Fix: Nested buttons don't work in Streamlit. Use Checkbox + Button.
confirm_reset = st.sidebar.checkbox("I understand this deletes ALL data")
if st.sidebar.button("🚨 Reset System", disabled=not confirm_reset):
    try:
        res = requests.delete(f"{BACKEND_URL}/admin/reset")
        if res.status_code == 200:
            st.sidebar.success("System Reset Successful!")
            time.sleep(1)
            st.rerun()
        else:
                st.sidebar.error(f"Reset Failed: {res.status_code}")
    except Exception as e:
        st.sidebar.error(f"Error: {e}")

# Section 2: Metrics
logs_df = get_usage_logs()
keys_df = get_api_keys()

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total API Keys", len(keys_df) if not keys_df.empty else 0)
with col2:
    st.metric("Total Requests", len(logs_df) if not logs_df.empty else 0)
with col3:
    errors = len(logs_df[logs_df['status_code'] == 429]) if not logs_df.empty else 0
    st.metric("Rate Limit Hits (429)", errors, delta_color="inverse")

# Section 3: Active Keys
st.subheader("📋 Active API Keys")
if not keys_df.empty:
    st.dataframe(keys_df[['key', 'owner', 'tier', 'limit', 'created_at']], use_container_width=True)
else:
    st.info("No API Keys found.")

# Section 4: Analytics
st.subheader("📈 Usage Analytics")
if not logs_df.empty:
    logs_df['timestamp'] = pd.to_datetime(logs_df['timestamp'])
    
    # Filter by API Key
    all_keys = logs_df['api_key'].unique().tolist()
    selected_keys = st.multiselect("Filter by API Key", all_keys, default=all_keys[:5])
    
    if selected_keys:
        filtered_df = logs_df[logs_df['api_key'].isin(selected_keys)]
        
        # 1. Timeline Chart (Requests per Minute)
        # Resample to 1-minute intervals to make the graph readable
        filtered_df = filtered_df.set_index('timestamp')
        resampled_df = filtered_df.groupby([pd.Grouper(freq='1min'), 'status_code']).size().reset_index(name='count')
        
        # Add descriptive label
        status_map = {200: "200 (OK)", 429: "429 (Rate Limited)"}
        resampled_df['status_label'] = resampled_df['status_code'].map(status_map).fillna(resampled_df['status_code'].astype(str))
        
        st.write("##### Requests per Minute")
        chart = alt.Chart(resampled_df).mark_line(point=True).encode(
            x='timestamp',
            y='count',
            color=alt.Color('status_label', title='Status'),
            tooltip=[
                alt.Tooltip('timestamp', format='%Y-%m-%d %H:%M:%S', title='Time'),
                alt.Tooltip('status_label', title='Status'),
                alt.Tooltip('count', title='Request Count')
            ]
        ).interactive()
        
        st.altair_chart(chart, use_container_width=True)
        
        # 2. Detailed View for Selected Keys
        st.write("##### Detailed Logs for Selected Keys")
        st.dataframe(filtered_df.sort_index(ascending=False).head(100))
    else:
        st.warning("Please select at least one API Key to view analytics.")
else:
    st.info("No traffic data yet. Use the Test section to generate traffic.")

# Section 5: Test API
st.markdown("---")
st.subheader("⚡ Test Rate Limiting")
col_test1, col_test2 = st.columns([1, 2])

with col_test1:
    test_key = st.text_input("Enter API Key to Test")
    
with col_test2:
    if st.button("Fire 1 Request"):
        if test_key:
            try:
                res = requests.get(f"{BACKEND_URL}/api/data", headers={"X-API-KEY": test_key})
                if res.status_code == 200:
                    st.success(f"200 OK: {res.json()}")
                elif res.status_code == 429:
                    st.error("429 Rate Limit Exceeded!")
                else:
                    st.error(f"Error {res.status_code}: {res.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")
        else:
            st.warning("Please enter an API Key")
            
    if st.button("Simulate Traffic Burst (10 reqs)"):
        if test_key:
            results = []
            progress_bar = st.progress(0)
            for i in range(10):
                try:
                    res = requests.get(f"{BACKEND_URL}/api/data", headers={"X-API-KEY": test_key})
                    results.append(res.status_code)
                except:
                    results.append(0)
                time.sleep(0.1)
                progress_bar.progress((i + 1) / 10)
            
            st.write(f"Results: {results}")
            success = results.count(200)
            limited = results.count(429)
            st.info(f"Success: {success} | Rate Limited: {limited}")
