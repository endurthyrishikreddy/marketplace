import streamlit as st
import requests

API_URL = st.text_input("API base URL", value="http://localhost:8000")

st.title("Marketplace Auth Demo — Streamlit Client")

role = st.selectbox("Role", ["customer", "vendor", "admin"])

if role == "customer":
    st.header("Register (Customer)")
    email = st.text_input("Email register")
    password = st.text_input("Password", type="password")
    name = st.text_input("Full name")
    if st.button("Register customer"):
        payload = {"email": email, "password": password, "full_name": name}
        r = requests.post(f"{API_URL}/auth/register", json=payload)
        st.write(r.status_code, r.text)

elif role == "vendor":
    st.header("Register (Vendor)")
    email = st.text_input("Email register")
    password = st.text_input("Password", type="password")
    business = st.text_input("Business name")
    if st.button("Register vendor"):
        payload = {"email": email, "password": password, "business_name": business}
        r = requests.post(f"{API_URL}/auth/vendor/register", json=payload)
        st.write(r.status_code, r.text)

else:
    st.header("Register Admin (demo)")
    email = st.text_input("Admin email")
    code = st.text_input("Admin code (use env ADMIN_CODE)", type="password")
    if st.button("Create admin"):
        payload = {"email": email, "password": code}
        r = requests.post(f"{API_URL}/auth/admin/register", json=payload)
        st.write(r.status_code, r.text)

st.header("Login")
login_email = st.text_input("Login email")
login_password = st.text_input("Login password", type="password")
if st.button("Login"):
    data = {"username": login_email, "password": login_password}
    r = requests.post(f"{API_URL}/auth/login", data=data)
    st.write(r.status_code, r.text)
    if r.status_code == 200:
        st.success("Logged in — token shown above")
