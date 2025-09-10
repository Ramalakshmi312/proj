import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from pymongo import MongoClient
import bcrypt
import time

# ---------------- MongoDB Setup ----------------
# Connect to MongoDB with provided URL
MONGO_CONN_STRING = "mongodb+srv://ramaponakala_db_user:Atlas143@cluster0.wgzftiu.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
client = MongoClient(MONGO_CONN_STRING)
db = client['broadband4']  # Updated database name
# Collections
users_collection = db['users']
plans_collection = db['plans']
subscriptions_collection = db['subscriptions']

# ---------------- Helper Functions ----------------
def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed)

def bootstrap_data():
    # Create admin user if not exists
    if users_collection.count_documents({}) == 0:
        admin_password = hash_password("admin123")
        users_collection.insert_one({
            "username": "admin",
            "full_name": "Admin User",
            "email": "admin@broadband.com",
            "phone": "555-0000",
            "password": admin_password,
            "role": "admin",
            "created_at": datetime.utcnow()
        })
    
    # Create default plans if not exists
    if plans_collection.count_documents({}) == 0:
        plans_collection.insert_many([
            {
                "name": "Starter Plan",
                "price": "$10",
                "speed": "50 Mbps",
                "desc": "Perfect for light browsing & emails.",
                "category": "Basic",
                "data": "100 GB/month"
            },
            {
                "name": "Pro Plan",
                "price": "$25",
                "speed": "200 Mbps",
                "desc": "Great for streaming and gaming.",
                "category": "Standard",
                "data": "Unlimited"
            },
            {
                "name": "Ultra Plan",
                "price": "$50",
                "speed": "1 Gbps",
                "desc": "Best for businesses & heavy users.",
                "category": "Premium",
                "data": "Unlimited"
            }
        ])

# Bootstrap data on startup
bootstrap_data()

# ----------------- Global Styles -----------------
st.markdown("""
<style>
    /* Global Styles */
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
    }
    
    .stButton button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    .stButton button:hover {
        transform: translateY(-3px);
        box-shadow: 0 7px 20px rgba(102, 126, 234, 0.4);
    }
    
    .nav-button {
        background: linear-gradient(90deg, #4CAF50, #45a049);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    .nav-button:hover {
        transform: translateY(-3px);
        box-shadow: 0 7px 20px rgba(76, 175, 80, 0.4);
    }
    
    .sidebar-button {
        background: linear-gradient(90deg, #FF9800, #e68900);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        width: 100%;
        margin-bottom: 0.5rem;
    }
    
    .sidebar-button:hover {
        transform: translateY(-3px);
        box-shadow: 0 7px 20px rgba(255, 152, 0, 0.4);
    }
    
    .sidebar-button.active {
        background: linear-gradient(90deg, #F44336, #D32F2F);
    }
    
    .metric-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        text-align: center;
        margin-bottom: 1.5rem;
        transition: transform 0.3s;
        border-top: 5px solid #667eea;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 35px rgba(0,0,0,0.15);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-label {
        color: #666;
        margin-top: 0.5rem;
        font-weight: 600;
    }
    
    .card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        margin-bottom: 1.5rem;
        transition: transform 0.3s;
    }
    
    .card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 35px rgba(0,0,0,0.15);
    }
    
    .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }
    
    .card-title {
        font-size: 1.5rem;
        color: #667eea;
        margin: 0;
        font-weight: bold;
    }
    
    .plan-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        margin-bottom: 1.5rem;
        transition: transform 0.3s;
        position: relative;
        overflow: hidden;
        height: 100%;
        display: flex;
        flex-direction: column;
    }
    
    .plan-card:hover {
        transform: translateY(-10px);
        box-shadow: 0 15px 35px rgba(0,0,0,0.15);
    }
    
    .plan-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 5px;
        background: linear-gradient(90deg, #667eea, #764ba2);
    }
    
    .plan-title {
        font-size: 1.8rem;
        color: #667eea;
        margin: 0 0 0.5rem 0;
        font-weight: bold;
    }
    
    .plan-price {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 1rem 0;
    }
    
    .plan-price span {
        font-size: 1rem;
        color: #666;
    }
    
    .plan-features {
        list-style-type: none;
        padding: 0;
        margin: 1rem 0;
    }
    
    .plan-features li {
        padding: 0.5rem 0;
        border-bottom: 1px solid #eee;
    }
    
    .plan-features li:before {
        content: "✓ ";
        color: #4CAF50;
        font-weight: bold;
    }
    
    .subscribe-button {
        background: linear-gradient(90deg, #FF9800, #e68900);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.75rem;
        cursor: pointer;
        font-size: 1rem;
        font-weight: bold;
        transition: all 0.3s ease;
        width: 100%;
        margin-top: auto;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    .subscribe-button:hover {
        transform: translateY(-3px);
        box-shadow: 0 7px 20px rgba(255, 152, 0, 0.4);
    }
    
    .chart-container {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        margin-bottom: 1.5rem;
    }
    
    .chart-title {
        font-size: 1.5rem;
        color: #667eea;
        margin: 0 0 1rem 0;
        font-weight: bold;
    }
    
    .subscription-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        margin-bottom: 1.5rem;
        border-left: 5px solid #667eea;
        transition: transform 0.3s;
    }
    
    .subscription-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 35px rgba(0,0,0,0.15);
    }
    
    .subscription-card.active {
        border-left: 5px solid #4CAF50;
    }
    
    .subscription-card.expired {
        border-left: 5px solid #F44336;
    }
    
    .subscription-card.cancelled {
        border-left: 5px solid #FF9800;
    }
    
    .badge {
        background: linear-gradient(90deg, #4CAF50, #45a049);
        color: white;
        border-radius: 20px;
        padding: 0.25rem 0.75rem;
        font-size: 0.8rem;
        font-weight: bold;
    }
    
    .badge.expired {
        background: linear-gradient(90deg, #F44336, #D32F2F);
    }
    
    .badge.cancelled {
        background: linear-gradient(90deg, #FF9800, #e68900);
    }
    
    .faq-item {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
    }
    
    .faq-question {
        font-weight: bold;
        color: #667eea;
        margin-bottom: 0.5rem;
        cursor: pointer;
    }
    
    .faq-answer {
        color: #333;
    }
    
    .category-selector {
        display: flex;
        justify-content: center;
        margin-bottom: 2rem;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    
    .category-button {
        background: white;
        color: #667eea;
        border: 2px solid #667eea;
        border-radius: 30px;
        padding: 0.5rem 1rem;
        cursor: pointer;
        transition: all 0.3s;
        font-weight: bold;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    .category-button:hover {
        background: #667eea;
        color: white;
        transform: translateY(-3px);
        box-shadow: 0 7px 20px rgba(102, 126, 234, 0.4);
    }
    
    .category-button.active {
        background: #667eea;
        color: white;
    }
    
    .form-container {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        margin-bottom: 1.5rem;
    }
    
    .form-title {
        font-size: 1.5rem;
        color: #667eea;
        margin-top: 0;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    
    .action-button {
        background: linear-gradient(90deg, #667eea, #764ba2);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        cursor: pointer;
        font-size: 1rem;
        margin-right: 0.5rem;
        transition: all 0.3s ease;
        font-weight: bold;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    .action-button:hover {
        transform: translateY(-3px);
        box-shadow: 0 7px 20px rgba(102, 126, 234, 0.4);
    }
    
    .delete-button {
        background: linear-gradient(90deg, #F44336, #D32F2F);
    }
    
    .delete-button:hover {
        box-shadow: 0 7px 20px rgba(244, 67, 54, 0.4);
    }
    
    .user-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        transition: transform 0.3s;
    }
    
    .user-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 35px rgba(0,0,0,0.15);
    }
    
    .user-info {
        flex-grow: 1;
    }
    
    .user-actions {
        display: flex;
        gap: 0.5rem;
    }
    
    .history-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    
    .history-item {
        padding: 0.75rem 0;
        border-bottom: 1px solid #eee;
    }
    
    .history-item:last-child {
        border-bottom: none;
    }
    
    /* Notification Toast */
    .toast-container {
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 9999;
    }
    
    .custom-toast {
        background: linear-gradient(90deg, #4CAF50, #45a049);
        color: white;
        border-radius: 10px;
        padding: 1rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        animation: slideIn 0.5s ease-out;
        font-weight: bold;
    }
    
    @keyframes slideIn {
        from { transform: translateX(100%); }
        to { transform: translateX(0); }
    }
</style>
""", unsafe_allow_html=True)

# ----------------- Notification Toast -----------------
def show_notification(message, icon="✅"):
    st.markdown(f"""
    <div class="toast-container">
        <div class="custom-toast">
            {icon} {message}
        </div>
    </div>
    """, unsafe_allow_html=True)
    time.sleep(2)
    st.rerun()

# ----------------- Navigation Bar -----------------
def nav_bar(page_suffix=""):
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🏠 Home", key=f"nav_home_{page_suffix}"):
            st.session_state['page'] = 'home'
    with col2:
        if st.button("🔑 Login", key=f"nav_login_{page_suffix}"):
            st.session_state['page'] = 'login'
    with col3:
        if st.button("📝 Register", key=f"nav_register_{page_suffix}"):
            st.session_state['page'] = 'register'

# ----------------- Landing Page -----------------
def landing_page():
    nav_bar("landing")
    st.markdown('''
    <div style="position:relative; text-align:center; margin-bottom:50px;">
        <img src="https://tennews.in/wp-content/uploads/2018/02/broadband-1-750x430.png" 
             style="width:100%; height:50vh; object-fit:cover; border-radius:15px; filter: brightness(65%);">
        <div style="position:absolute; top:50%; left:50%; transform:translate(-50%, -50%); color:white; max-width:700px;">
            <h1 style="font-size:2rem; line-height:1.2; text-shadow: 2px 2px 8px black; margin-bottom:20px;">Welcome to Broadband Portal</h1>
            <p style="font-size:1.3rem; text-shadow: 2px 2px 6px black; margin-bottom:25px;">Fast, reliable, and affordable internet for everyone.</p>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # Features
    features = [
        ("⚡ High Speed", "Enjoy blazing fast internet with no interruptions."),
        ("📶 Unlimited Data", "Stay connected with unlimited data packs."),
        ("💰 Affordable Plans", "Choose from a wide range of pocket-friendly plans."),
        ("🔒 Secure Connection", "Your data and privacy are our top priority."),
        ("💡 Smart Support", "24/7 expert assistance whenever you need it."),
        ("🌐 Wide Coverage", "Internet available in most urban and rural areas.")
    ]
    
    st.markdown("## Our Features", unsafe_allow_html=True)
    for i in range(0, len(features), 3):
        cols = st.columns(3)
        for j, feature in enumerate(features[i:i+3]):
            with cols[j]:
                st.markdown(f'''
                <div class="metric-card">
                    <h3 style="margin-bottom:15px;">{feature[0]}</h3>
                    <p style="font-size:1rem;">{feature[1]}</p>
                </div>
                ''', unsafe_allow_html=True)
    
    # Testimonials
    st.markdown('''
    <div style="margin-top:60px; text-align:center;">
        <h2 style="margin-bottom:40px;">Testimonials</h2>
        <div style="display:flex; justify-content:center; gap:30px; flex-wrap:wrap;">
            <div style="background:linear-gradient(135deg, #667eea 0%, #764ba2 100%); color:white; padding:25px; border-radius:15px; width:260px; min-height:150px;">
                <p style="margin-bottom:15px;">"Best internet service I've ever used!"</p>
                <strong>- Happy Customer</strong>
            </div>
            <div style="background:linear-gradient(135deg, #4CAF50 0%, #45a049 100%); color:white; padding:25px; border-radius:15px; width:260px; min-height:150px;">
                <p style="margin-bottom:15px;">"Super fast and reliable connection, highly recommend!"</p>
                <strong>- Satisfied User</strong>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # Footer
    st.markdown('''
    <div style="background:linear-gradient(135deg, #2c3e50 0%, #34495e 100%); color:white; text-align:center; padding:30px; margin-top:60px; border-radius:10px;">
        <p>© 2025 Broadband Portal. All rights reserved.</p>
    </div>
    ''', unsafe_allow_html=True)

# ----------------- Login Page -----------------
def login_page():
    nav_bar("login")
    st.markdown('<h2 style="text-align:center; margin-bottom:20px;">🔑 Login</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.image("https://static.vecteezy.com/system/resources/previews/003/689/228/original/online-registration-or-sign-up-login-for-account-on-smartphone-app-user-interface-with-secure-password-mobile-application-for-ui-web-banner-access-cartoon-people-illustration-vector.jpg", width=350)
    with col2:
        with st.form("login_form"):
            username = st.text_input("👤 Username", placeholder="Enter your username")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
            role = st.radio("Login as", ["User", "Admin"])
            if st.form_submit_button("Login"):
                if not username or not password:
                    st.error("Please fill all fields!")
                else:
                    # Check user in database
                    user = users_collection.find_one({"username": username, "role": role.lower()})
                    if user and check_password(password, user["password"]):
                        st.success(f"Welcome back, {username}! Logged in as {role}.")
                        st.session_state['role'] = role.lower()
                        st.session_state['page'] = role.lower()
                        st.session_state['username'] = username
                        st.rerun()
                    else:
                        st.error("Invalid username or password!")
        
        if st.button("Don't have an account? Register"):
            st.session_state['page'] = 'register'
            st.rerun()

# ----------------- Register Page -----------------
def register_page():
    nav_bar("register")
    st.markdown('<h2 style="text-align:center; margin-bottom:20px;">📝 Register</h2>', unsafe_allow_html=True)
    st.image("https://static.vecteezy.com/system/resources/previews/003/689/231/original/online-registration-or-sign-up-login-for-account-on-smartphone-app-user-interface-with-secure-password-mobile-application-for-ui-web-banner-access-cartoon-people-illustration-vector.jpg", width=500)
    
    with st.form("register_form"):
        full_name = st.text_input("Full Name", placeholder="Enter your full name")
        username = st.text_input("Username", placeholder="Choose a unique username")
        email = st.text_input("Email", placeholder="your.email@example.com")
        phone = st.text_input("Phone Number", placeholder="+1 (555) 123-4567")
        password = st.text_input("Password", type="password", placeholder="Create a strong password")
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Re-enter your password")
        
        if st.form_submit_button("Register"):
            if not full_name or not username or not email or not phone or not password or not confirm_password:
                st.error("Please fill all fields!")
            elif password != confirm_password:
                st.error("Passwords do not match!")
            else:
                # Check if username already exists
                if users_collection.find_one({"username": username}):
                    st.error("Username already exists!")
                else:
                    # Hash password and insert user
                    hashed_password = hash_password(password)
                    users_collection.insert_one({
                        "username": username,
                        "full_name": full_name,
                        "email": email,
                        "phone": phone,
                        "password": hashed_password,
                        "role": "user",
                        "created_at": datetime.utcnow()
                    })
                    st.success(f"🎉 Account created for {full_name}!")
                    st.session_state['page'] = 'login'
                    st.rerun()
    
    if st.button("Already have an account? Login"):
        st.session_state['page'] = 'login'
        st.rerun()

# ----------------- User Dashboard -----------------
def user_dashboard():
    # Get current user
    username = st.session_state.get('username')
    user = users_collection.find_one({"username": username})
    
    # Dashboard Header
    st.markdown(f"""
    <div class="main-header">
        <h1>👤 User Dashboard</h1>
        <p>Welcome back, {username}! Here's your internet overview.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar Navigation
    with st.sidebar:
        st.markdown("## 📌 Navigation")
        
        if st.button("🏠 Dashboard", key="user_dashboard"):
            st.session_state['user_nav'] = 'dashboard'
            st.rerun()
        
        if st.button("📄 My Subscriptions", key="user_subscriptions"):
            st.session_state['user_nav'] = 'subscriptions'
            st.rerun()
        
        if st.button("📝 Available Plans", key="user_plans"):
            st.session_state['user_nav'] = 'plans'
            st.rerun()
        
        if st.button("👤 My Profile", key="user_profile"):
            st.session_state['user_nav'] = 'profile'
            st.rerun()
        
        if st.button("💬 Support", key="user_support"):
            st.session_state['user_nav'] = 'support'
            st.rerun()
        
        if st.button("🚪 Logout", key="user_logout"):
            st.session_state['page'] = 'home'
            st.session_state['role'] = None
            st.session_state['username'] = None
            st.rerun()
    
    # Initialize navigation state
    if 'user_nav' not in st.session_state:
        st.session_state['user_nav'] = 'dashboard'
    
    # Show notification if subscription was created
    if 'notification' in st.session_state and st.session_state['notification']:
        show_notification(st.session_state['notification'])
        st.session_state['notification'] = None
    
    # Dashboard
    if st.session_state['user_nav'] == 'dashboard':
        # Get user subscriptions
        active_subs = subscriptions_collection.count_documents({"username": username, "status": "Active"})
        total_subs = subscriptions_collection.count_documents({"username": username})
        expired_subs = total_subs - active_subs
        
        # Metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{active_subs}</div>
                <div class="metric-label">Active Subscriptions</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{total_subs}</div>
                <div class="metric-label">Total Subscriptions</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{expired_subs}</div>
                <div class="metric-label">Previous Plans</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Recent Subscriptions
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<h2 class="card-title">Recent Subscriptions</h2>', unsafe_allow_html=True)
        
        # Get active subscription
        active_sub = subscriptions_collection.find_one({"username": username, "status": "Active"})
        if active_sub:
            st.markdown(f"""
            <div class="subscription-card active">
                <div class="card-header">
                    <h3>{active_sub.get("plan", "Unknown Plan")}</h3>
                    <span class="badge">Active</span>
                </div>
                <p><strong>Start Date:</strong> {active_sub.get("start_date").strftime("%Y-%m-%d") if active_sub.get("start_date") else "N/A"}</p>
                <p><strong>End Date:</strong> {active_sub.get("end_date").strftime("%Y-%m-%d") if active_sub.get("end_date") else "N/A"}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Get expired subscriptions
        expired_subs_list = list(subscriptions_collection.find({"username": username, "status": "Expired"}))
        for sub in expired_subs_list:
            st.markdown(f"""
            <div class="subscription-card expired">
                <div class="card-header">
                    <h3>{sub.get("plan", "Unknown Plan")}</h3>
                    <span class="badge expired">Expired</span>
                </div>
                <p><strong>Start Date:</strong> {sub.get("start_date").strftime("%Y-%m-%d") if sub.get("start_date") else "N/A"}</p>
                <p><strong>End Date:</strong> {sub.get("end_date").strftime("%Y-%m-%d") if sub.get("end_date") else "N/A"}</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Usage Chart
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown('<h2 class="chart-title">Data Usage</h2>', unsafe_allow_html=True)
        
        # Create sample data for the chart
        dates = [datetime.now() - timedelta(days=x) for x in range(30, 0, -1)]
        usage = [5 + (i % 10) for i in range(30)]
        
        df = pd.DataFrame({
            'Date': dates,
            'Usage (GB)': usage
        })
        
        fig = px.line(df, x='Date', y='Usage (GB)', title='Daily Data Usage', 
                     line_shape='linear', color_discrete_sequence=['#667eea'])
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # My Subscriptions
    elif st.session_state['user_nav'] == 'subscriptions':
        st.markdown('<h1 class="card-title">My Subscriptions</h1>', unsafe_allow_html=True)
        
        # Get active subscription
        active_sub = subscriptions_collection.find_one({"username": username, "status": "Active"})
        if active_sub:
            st.markdown(f"""
            <div class="subscription-card active">
                <div class="card-header">
                    <h3>{active_sub.get("plan", "Unknown Plan")}</h3>
                    <span class="badge">Active</span>
                </div>
                <p><strong>Start Date:</strong> {active_sub.get("start_date").strftime("%Y-%m-%d") if active_sub.get("start_date") else "N/A"}</p>
                <p><strong>End Date:</strong> {active_sub.get("end_date").strftime("%Y-%m-%d") if active_sub.get("end_date") else "N/A"}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("You don't have any active subscriptions.")
        
        # Get expired subscriptions
        expired_subs_list = list(subscriptions_collection.find({"username": username, "status": "Expired"}))
        if len(expired_subs_list) > 0:
            st.markdown('<h2 class="card-title">Previous Subscriptions</h2>', unsafe_allow_html=True)
            for sub in expired_subs_list:
                st.markdown(f"""
                <div class="subscription-card expired">
                    <div class="card-header">
                        <h3>{sub.get("plan", "Unknown Plan")}</h3>
                        <span class="badge expired">Expired</span>
                    </div>
                    <p><strong>Start Date:</strong> {sub.get("start_date").strftime("%Y-%m-%d") if sub.get("start_date") else "N/A"}</p>
                    <p><strong>End Date:</strong> {sub.get("end_date").strftime("%Y-%m-%d") if sub.get("end_date") else "N/A"}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("You don't have any previous subscriptions.")
    
    # Available Plans
    elif st.session_state['user_nav'] == 'plans':
        st.markdown('<h1 class="card-title">Available Plans</h1>', unsafe_allow_html=True)
        
        # Get all unique categories
        categories = plans_collection.distinct("category")
        
        # Category selector
        st.markdown('<div class="category-selector">', unsafe_allow_html=True)
        selected_category = st.selectbox("Select Category", ["All"] + categories, key="category_selector")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Filter plans by category
        if selected_category == "All":
            plans = list(plans_collection.find())
        else:
            plans = list(plans_collection.find({"category": selected_category}))
        
        # Display plans in rows of 3
        for i in range(0, len(plans), 3):
            cols = st.columns(3)
            for j, plan in enumerate(plans[i:i+3]):
                with cols[j]:
                    plan_name = plan.get("name", "Unknown Plan")
                    plan_price = plan.get("price", "$0")
                    plan_speed = plan.get("speed", "Unknown")
                    plan_desc = plan.get("desc", "")
                    plan_category = plan.get("category", "Standard")
                    plan_data = plan.get("data", "Unknown")
                    
                    st.markdown(f"""
                    <div class="plan-card">
                        <h3 class="plan-title">{plan_name}</h3>
                        <p>{plan_desc}</p>
                        <div class="plan-price">{plan_price}<span>/month</span></div>
                        <ul class="plan-features">
                            <li>Speed: {plan_speed}</li>
                            <li>Data: {plan_data}</li>
                            <li>Category: {plan_category}</li>
                        </ul>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Subscribe button
                    if st.button("Subscribe Now", key=f"subscribe_{i}_{j}"):
                        # Check if user already has an active subscription for this plan
                        active_sub = subscriptions_collection.find_one({
                            "username": username,
                            "plan": plan_name,
                            "status": "Active"
                        })
                        
                        if active_sub:
                            st.warning(f"You already have an active subscription for {plan_name}!")
                        else:
                            # Deactivate current active subscription if exists
                            subscriptions_collection.update_many(
                                {"username": username, "status": "Active"},
                                {"$set": {"status": "Expired"}}
                            )
                            
                            # Create new subscription
                            subscriptions_collection.insert_one({
                                "username": username,
                                "plan": plan_name,
                                "start_date": datetime.utcnow(),
                                "end_date": datetime.utcnow() + timedelta(days=30),
                                "status": "Active"
                            })
                            
                            st.session_state['notification'] = f"Successfully subscribed to {plan_name}!"
                            st.rerun()
    
    # My Profile
    elif st.session_state['user_nav'] == 'profile':
        st.markdown('<h1 class="card-title">My Profile</h1>', unsafe_allow_html=True)
        
        # Profile information
        st.markdown(f"""
        <div class="card">
            <h3>Profile Information</h3>
            <p><strong>Username:</strong> {user.get('username', 'User')}</p>
            <p><strong>Full Name:</strong> {user.get('full_name', 'N/A')}</p>
            <p><strong>Email:</strong> {user.get('email', 'N/A')}</p>
            <p><strong>Phone:</strong> {user.get('phone', 'N/A')}</p>
            <p><strong>Role:</strong> {user.get('role', 'User')}</p>
            <p><strong>Member Since:</strong> {user.get('created_at').strftime('%Y-%m-%d') if user.get('created_at') else 'N/A'}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Subscription statistics
        st.subheader("Subscription Statistics")
        
        # Count by status
        active_subs = subscriptions_collection.count_documents({"username": username, "status": "Active"})
        expired_subs = subscriptions_collection.count_documents({"username": username, "status": "Expired"})
        
        # Create pie chart for subscription status
        status_counts = {
            "Active": active_subs,
            "Expired": expired_subs
        }
        
        fig_pie = px.pie(
            values=list(status_counts.values()),
            names=list(status_counts.keys()),
            title="Subscription Status Distribution",
            color_discrete_map={
                "Active": "#4CAF50",
                "Expired": "#F44336"
            }
        )
        st.plotly_chart(fig_pie, use_container_width=True)
        
        # Count by plan
        plan_counts = {}
        subscriptions = list(subscriptions_collection.find({"username": username}))
        for sub in subscriptions:
            plan_name = sub.get("plan", "Unknown Plan")
            plan_counts[plan_name] = plan_counts.get(plan_name, 0) + 1
        
        # Create bar chart for plan distribution
        if plan_counts:
            fig_bar = px.bar(
                x=list(plan_counts.keys()),
                y=list(plan_counts.values()),
                title="Subscription by Plan",
                labels={"x": "Plan", "y": "Count"},
                color=list(plan_counts.values()),
                color_continuous_scale=px.colors.sequential.Viridis
            )
            st.plotly_chart(fig_bar, use_container_width=True)
    
    # Support
    elif st.session_state['user_nav'] == 'support':
        st.markdown('<h1 class="card-title">Support</h1>', unsafe_allow_html=True)
        st.markdown("""
        <div class="card">
            <h3>Contact Support</h3>
            <p>Need help? Our support team is here for you!</p>
            <p><strong>Email:</strong> support@broadband.com</p>
            <p><strong>Phone:</strong> 1-800-BROADBAND</p>
            <p><strong>Hours:</strong> Monday-Friday, 9AM-5PM</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("support_ticket"):
            subject = st.text_input("Subject", placeholder="Brief description of your issue")
            message = st.text_area("Describe your issue", height=150, placeholder="Please provide detailed information about your issue")
            submit_button = st.form_submit_button("Submit Ticket")
            
            if submit_button:
                if subject and message:
                    st.success("Your ticket has been submitted! We'll get back to you soon.")
                    st.session_state['notification'] = "Support ticket submitted!"
                    st.rerun()
                else:
                    st.error("Please fill all fields")
        
        # FAQ Section
        st.subheader("Frequently Asked Questions")
        
        faqs = [
            {
                "question": "How do I reset my password?",
                "answer": "You can reset your password by clicking on the 'Forgot Password' link on the login page."
            },
            {
                "question": "How do I upgrade my plan?",
                "answer": "You can upgrade your plan by visiting the 'Available Plans' section and subscribing to a new plan."
            },
            {
                "question": "What is the data limit for my plan?",
                "answer": "The data limit varies by plan. You can check your plan details in the 'My Subscriptions' section."
            },
            {
                "question": "How do I cancel my subscription?",
                "answer": "You can cancel your subscription by contacting our support team or through the 'My Subscriptions' section."
            },
            {
                "question": "Is there a contract for the plans?",
                "answer": "Most of our plans are month-to-month with no long-term contracts."
            }
        ]
        
        for i, faq in enumerate(faqs):
            with st.expander(faq["question"]):
                st.markdown(faq["answer"])

# ----------------- Admin Dashboard -----------------
def admin_dashboard():
    st.markdown("""
    <div class="main-header">
        <h1>🛠 Admin Dashboard</h1>
        <p>Manage users, plans, and subscriptions</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar Navigation
    with st.sidebar:
        st.markdown("## 📌 Admin Navigation")
        
        if st.button("📊 Dashboard", key="admin_dashboard"):
            st.session_state['admin_nav'] = 'dashboard'
            st.rerun()
        
        if st.button("➕ Add Plans", key="admin_add_plans"):
            st.session_state['admin_nav'] = 'add_plans'
            st.rerun()
        
        if st.button("🗂 Manage Plans", key="admin_manage_plans"):
            st.session_state['admin_nav'] = 'manage_plans'
            st.rerun()
        
        if st.button("👥 Role Management", key="admin_role_management"):
            st.session_state['admin_nav'] = 'role_management'
            st.rerun()
        
        if st.button("📜 User History", key="admin_user_history"):
            st.session_state['admin_nav'] = 'user_history'
            st.rerun()
        
        if st.button("🚪 Logout", key="admin_logout"):
            st.session_state['page'] = 'home'
            st.session_state['username'] = None
            st.session_state['role'] = None
            st.rerun()
    
    # Initialize navigation state
    if 'admin_nav' not in st.session_state:
        st.session_state['admin_nav'] = 'dashboard'
    
    # Show notification if action was performed
    if 'notification' in st.session_state and st.session_state['notification']:
        show_notification(st.session_state['notification'])
        st.session_state['notification'] = None
    
    # Stats Overview
    if st.session_state['admin_nav'] == 'dashboard':
        # Calculate statistics
        total_users = users_collection.count_documents({})
        total_plans = plans_collection.count_documents({})
        active_subs = subscriptions_collection.count_documents({"status": "Active"})
        
        # Calculate revenue
        total_revenue = 0
        active_subscriptions = subscriptions_collection.find({"status": "Active"})
        for sub in active_subscriptions:
            plan_name = sub.get("plan")
            plan = plans_collection.find_one({"name": plan_name})
            if plan:
                price_str = plan.get("price", "$0").replace("$", "")
                try:
                    total_revenue += int(price_str)
                except ValueError:
                    pass
        
        # Stats Grid
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{total_users}</div>
                <div class="metric-label">Total Users</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{total_plans}</div>
                <div class="metric-label">Available Plans</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{active_subs}</div>
                <div class="metric-label">Active Subscriptions</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">${total_revenue}</div>
                <div class="metric-label">Monthly Revenue</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Charts Section
        st.subheader("Analytics Dashboard")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # User Growth Chart
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown('<h3 class="chart-title">User Growth</h3>', unsafe_allow_html=True)
            
            # Generate sample data for user growth
            dates = [datetime.now() - timedelta(days=x) for x in range(30, 0, -1)]
            user_counts = [100 + i * 2 + np.random.randint(0, 5) for i in range(30)]
            
            user_growth_df = pd.DataFrame({
                'Date': dates,
                'Users': user_counts
            })
            
            fig_user_growth = px.line(
                user_growth_df,
                x='Date',
                y='Users',
                title='User Growth Over Time',
                labels={'Users': 'Number of Users'},
                line_shape='linear',
                color_discrete_sequence=['#667eea']
            )
            st.plotly_chart(fig_user_growth, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Plan Popularity
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown('<h3 class="chart-title">Plan Popularity</h3>', unsafe_allow_html=True)
            
            # Get plan subscription counts
            plan_counts = {}
            subscriptions = subscriptions_collection.find()
            for sub in subscriptions:
                plan_name = sub.get("plan", "Unknown Plan")
                plan_counts[plan_name] = plan_counts.get(plan_name, 0) + 1
            
            # Create dataframe for plan counts
            plan_df = pd.DataFrame({
                'Plan': list(plan_counts.keys()),
                'Subscriptions': list(plan_counts.values())
            })
            
            fig_plan_popularity = px.bar(
                plan_df,
                x='Plan',
                y='Subscriptions',
                title="Plan Popularity",
                color='Subscriptions',
                color_continuous_scale=px.colors.sequential.Viridis
            )
            st.plotly_chart(fig_plan_popularity, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            # Revenue Chart
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown('<h3 class="chart-title">Revenue Trend</h3>', unsafe_allow_html=True)
            
            # Generate sample data for revenue
            revenue_dates = [datetime.now() - timedelta(days=x) for x in range(12, 0, -1)]
            revenue_values = [1000 + i * 100 + np.random.randint(0, 200) for i in range(12)]
            
            revenue_df = pd.DataFrame({
                'Month': revenue_dates,
                'Revenue': revenue_values
            })
            
            fig_revenue = px.bar(
                revenue_df,
                x='Month',
                y='Revenue',
                title='Monthly Revenue',
                labels={'Revenue': 'Revenue ($)'},
                color='Revenue',
                color_continuous_scale=px.colors.sequential.Viridis
            )
            st.plotly_chart(fig_revenue, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # User Distribution
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown('<h3 class="chart-title">User Distribution</h3>', unsafe_allow_html=True)
            
            # Create pie chart for user distribution
            admin_users = users_collection.count_documents({"role": "admin"})
            regular_users = total_users - admin_users
            
            user_counts = {
                "Admin Users": admin_users,
                "Regular Users": regular_users
            }
            
            fig_user_pie = px.pie(
                values=list(user_counts.values()),
                names=list(user_counts.keys()),
                title="User Distribution",
                color_discrete_map={
                    "Admin Users": "#667eea",
                    "Regular Users": "#4CAF50"
                }
            )
            st.plotly_chart(fig_user_pie, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Add Plans
    elif st.session_state['admin_nav'] == 'add_plans':
        st.markdown('<h1 class="form-title">Add New Plan</h1>', unsafe_allow_html=True)
        
        with st.form("add_plan_form"):
            plan_name = st.text_input("Plan Name", placeholder="e.g., Premium Plan")
            description = st.text_area("Description", placeholder="Describe the plan benefits...")
            category = st.selectbox("Category", ["Basic", "Standard", "Premium", "Business"])
            price = st.text_input("Price ($)", placeholder="e.g., 29.99")
            speed = st.text_input("Speed", placeholder="e.g., 500 Mbps")
            data = st.text_input("Data Allowance", placeholder="e.g., Unlimited")
            
            if st.form_submit_button("Add Plan"):
                if plan_name and description and price and speed and data:
                    plans_collection.insert_one({
                        "name": plan_name,
                        "desc": description,
                        "category": category,
                        "price": price,
                        "speed": speed,
                        "data": data
                    })
                    st.session_state['notification'] = f"Plan '{plan_name}' added successfully!"
                    st.rerun()
                else:
                    st.error("Please fill all fields")
    
    # Manage Plans
    elif st.session_state['admin_nav'] == 'manage_plans':
        st.markdown('<h1 class="form-title">Manage Plans</h1>', unsafe_allow_html=True)
        
        plans = list(plans_collection.find())
        if plans:
            for i, plan in enumerate(plans):
                st.markdown(f"""
                <div class="user-card">
                    <div class="user-info">
                        <h3>{plan.get('name', 'Unknown Plan')}</h3>
                        <p>{plan.get('desc', '')}</p>
                        <p><strong>Price:</strong> {plan.get('price', '$0')}</p>
                        <p><strong>Speed:</strong> {plan.get('speed', 'Unknown')}</p>
                        <p><strong>Category:</strong> {plan.get('category', 'Standard')}</p>
                        <p><strong>Data:</strong> {plan.get('data', 'Unknown')}</p>
                    </div>
                    <div class="user-actions">
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Edit", key=f"edit_plan_{i}"):
                        # Open edit form
                        st.session_state['editing_plan'] = plan.get('_id')
                        st.rerun()
                
                with col2:
                    if st.button("Delete", key=f"delete_plan_{i}"):
                        plans_collection.delete_one({"_id": plan.get('_id')})
                        st.session_state['notification'] = f"Plan '{plan.get('name')}' deleted successfully!"
                        st.rerun()
                
                st.markdown('</div></div>', unsafe_allow_html=True)
            
            # Edit Plan Form
            if 'editing_plan' in st.session_state:
                plan_id = st.session_state['editing_plan']
                plan = plans_collection.find_one({"_id": plan_id})
                
                if plan:
                    st.markdown('<h2 class="form-title">Edit Plan</h2>', unsafe_allow_html=True)
                    with st.form("edit_plan_form"):
                        new_plan_name = st.text_input("Plan Name", value=plan.get('name', ''))
                        new_description = st.text_area("Description", value=plan.get('desc', ''))
                        new_category = st.selectbox("Category", ["Basic", "Standard", "Premium", "Business"], 
                                                    index=["Basic", "Standard", "Premium", "Business"].index(plan.get('category', 'Basic')))
                        new_price = st.text_input("Price ($)", value=plan.get('price', ''))
                        new_speed = st.text_input("Speed", value=plan.get('speed', ''))
                        new_data = st.text_input("Data Allowance", value=plan.get('data', ''))
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("Update Plan"):
                                plans_collection.update_one(
                                    {"_id": plan_id},
                                    {"$set": {
                                        "name": new_plan_name,
                                        "desc": new_description,
                                        "category": new_category,
                                        "price": new_price,
                                        "speed": new_speed,
                                        "data": new_data
                                    }}
                                )
                                st.session_state['notification'] = f"Plan '{new_plan_name}' updated successfully!"
                                del st.session_state['editing_plan']
                                st.rerun()
                        
                        with col2:
                            if st.form_submit_button("Cancel"):
                                del st.session_state['editing_plan']
                                st.rerun()
        else:
            st.info("No plans found")
    
    # Role Management
    elif st.session_state['admin_nav'] == 'role_management':
        st.markdown('<h1 class="form-title">Role Management</h1>', unsafe_allow_html=True)
        
        users = list(users_collection.find())
        if users:
            for user in users:
                st.markdown(f"""
                <div class="user-card">
                    <div class="user-info">
                        <h3>{user.get('username', 'Unknown User')}</h3>
                        <p><strong>Full Name:</strong> {user.get('full_name', 'N/A')}</p>
                        <p><strong>Email:</strong> {user.get('email', 'N/A')}</p>
                        <p><strong>Current Role:</strong> {user.get('role', 'user')}</p>
                    </div>
                    <div class="user-actions">
                """, unsafe_allow_html=True)
                
                if user.get('role') == 'user':
                    if st.button("Promote to Admin", key=f"promote_{user.get('_id')}"):
                        users_collection.update_one(
                            {"_id": user.get('_id')},
                            {"$set": {"role": "admin"}}
                        )
                        st.session_state['notification'] = f"User '{user.get('username')}' promoted to admin!"
                        st.rerun()
                elif user.get('role') == 'admin':
                    if st.button("Demote to User", key=f"demote_{user.get('_id')}"):
                        users_collection.update_one(
                            {"_id": user.get('_id')},
                            {"$set": {"role": "user"}}
                        )
                        st.session_state['notification'] = f"Admin '{user.get('username')}' demoted to user!"
                        st.rerun()
                
                st.markdown('</div></div>', unsafe_allow_html=True)
        else:
            st.info("No users found")
    
    # User History
    elif st.session_state['admin_nav'] == 'user_history':
        st.markdown('<h1 class="form-title">User History</h1>', unsafe_allow_html=True)
        
        users = list(users_collection.find())
        if users:
            selected_user = st.selectbox("Select a user", [user.get('username') for user in users])
            
            if selected_user:
                user = users_collection.find_one({"username": selected_user})
                if user:
                    st.markdown(f"""
                    <div class="history-card">
                        <h3>User Information</h3>
                        <p><strong>Username:</strong> {user.get('username')}</p>
                        <p><strong>Full Name:</strong> {user.get('full_name', 'N/A')}</p>
                        <p><strong>Email:</strong> {user.get('email', 'N/A')}</p>
                        <p><strong>Phone:</strong> {user.get('phone', 'N/A')}</p>
                        <p><strong>Role:</strong> {user.get('role')}</p>
                        <p><strong>Member Since:</strong> {user.get('created_at').strftime('%Y-%m-%d') if user.get('created_at') else 'N/A'}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div class="history-card">
                        <h3>Subscription History</h3>
                    """, unsafe_allow_html=True)
                    
                    # Get user subscriptions
                    subscriptions = list(subscriptions_collection.find({"username": selected_user}))
                    if subscriptions:
                        for sub in subscriptions:
                            status_class = sub.get("status", "").lower()
                            st.markdown(f"""
                            <div class="history-item">
                                <p><strong>Plan:</strong> {sub.get('plan', 'Unknown Plan')}</p>
                                <p><strong>Status:</strong> {sub.get('status', 'Unknown')}</p>
                                <p><strong>Start Date:</strong> {sub.get('start_date').strftime('%Y-%m-%d') if sub.get('start_date') else 'N/A'}</p>
                                <p><strong>End Date:</strong> {sub.get('end_date').strftime('%Y-%m-%d') if sub.get('end_date') else 'N/A'}</p>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="history-item"><p>No subscription history found.</p></div>', unsafe_allow_html=True)
                    
                    st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("No users found")

# ----------------- Session State -----------------
if 'page' not in st.session_state:
    st.session_state['page'] = 'home'
if 'role' not in st.session_state:
    st.session_state['role'] = None
if 'username' not in st.session_state:
    st.session_state['username'] = None

# ----------------- Routing -----------------
page = st.session_state['page']
role = st.session_state['role']

if page == 'home':
    landing_page()
elif page == 'login':
    login_page()
elif page == 'register':
    register_page()
elif page == 'user' and role == 'user': 
    user_dashboard()
elif page == 'admin' and role == 'admin':
    admin_dashboard()