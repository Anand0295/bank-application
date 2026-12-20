"""Streamlit web interface for the CLI Bank Application."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Bank Application", layout="wide")


def validate_password(password: str) -> bool:
    upper = sum(1 for c in password if c.isupper())
    lower = sum(1 for c in password if c.islower())
    digit = sum(1 for c in password if c.isdigit())
    special = sum(1 for c in password if not c.isalnum())
    return len(password) >= 8 and upper >= 1 and lower >= 1 and digit >= 1 and special >= 1


def validate_pin(pin: str) -> bool:
    return pin.isdigit() and len(pin) == 4


if "bank_db" not in st.session_state:
    st.session_state.bank_db = {
        "user1": ["User@123", "1234", 1000],
        "user2": ["Python#123", "5678", 0],
    }

if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None

if "tx_history" not in st.session_state:
    st.session_state.tx_history = []


with st.sidebar:
    st.header("Bank Account Portal")
    if st.session_state.logged_in_user:
        user = st.session_state.logged_in_user
        st.success(f"Signed in as {user}")
        if st.button("Sign Out", use_container_width=True):
            st.session_state.logged_in_user = None
            st.rerun()
    else:
        st.info("Sign in or create a new account.")
        st.caption("Demo account: user1 / User@123 (PIN: 1234)")

st.title("Bank Application")
st.write("Manage deposits, withdrawals, balance checks, and new account registration.")

if not st.session_state.logged_in_user:
    col_login, col_signup = st.columns(2)

    with col_login:
        with st.container(border=True):
            st.subheader("Account Login")
            l_user = st.text_input("Username", key="login_user")
            l_pass = st.text_input("Password", type="password", key="login_pass")
            if st.button("Login", type="primary", use_container_width=True):
                db = st.session_state.bank_db
                if l_user not in db:
                    st.error("Username does not exist.")
                elif l_pass != db[l_user][0]:
                    st.error("Wrong password.")
                else:
                    st.session_state.logged_in_user = l_user
                    st.rerun()

    with col_signup:
        with st.container(border=True):
            st.subheader("Create New Account")
            s_user = st.text_input("New Username", key="sign_user")
            s_pass = st.text_input("New Password (8+ chars, upper, lower, digit, symbol)", type="password", key="sign_pass")
            s_pass_c = st.text_input("Confirm Password", type="password", key="sign_pass_c")
            s_pin = st.text_input("4-Digit PIN", type="password", max_chars=4, key="sign_pin")
            s_pin_c = st.text_input("Confirm PIN", type="password", max_chars=4, key="sign_pin_c")
            s_amount = st.number_input("Opening Deposit (Min Rs. 500)", min_value=0, value=500, step=100)

            if st.button("Sign Up", use_container_width=True):
                db = st.session_state.bank_db
                if not s_user:
                    st.error("Enter a username.")
                elif s_user in db:
                    st.error("Username already exists.")
                elif not validate_password(s_pass):
                    st.error("Password must be at least 8 characters with uppercase, lowercase, digit, and special character.")
                elif s_pass != s_pass_c:
                    st.error("Passwords do not match.")
                elif not validate_pin(s_pin):
                    st.error("PIN must be exactly 4 digits.")
                elif s_pin != s_pin_c:
                    st.error("PINs do not match.")
                elif s_amount < 500:
                    st.error("Minimum opening deposit is Rs. 500.")
                else:
                    db[s_user] = [s_pass, s_pin, int(s_amount)]
                    st.session_state.tx_history.insert(0, {
                        "Timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                        "Account": s_user,
                        "Type": "Opening Deposit",
                        "Amount (Rs.)": int(s_amount),
                        "Balance (Rs.)": int(s_amount),
                    })
                    st.success(f"Account '{s_user}' created. You can now sign in.")
else:
    user = st.session_state.logged_in_user
    acct = st.session_state.bank_db[user]

    m1, m2, m3 = st.columns(3)
    m1.metric("Account Holder", user)
    m2.metric("Current Balance", f"Rs. {acct[2]:,}")
    m3.metric("Session Status", "Authenticated")

    c_dep, c_wit, c_bal = st.columns(3)

    with c_dep:
        with st.container(border=True):
            st.subheader("Deposit")
            dep_pin = st.text_input("Enter 4-Digit PIN", type="password", max_chars=4, key="dep_pin")
            dep_amt = st.number_input("Deposit Amount (Rs.)", min_value=1, value=500, step=100, key="dep_amt")
            if st.button("Deposit Funds", type="primary", use_container_width=True):
                if dep_pin != acct[1]:
                    st.error("PIN does not match.")
                else:
                    acct[2] += int(dep_amt)
                    st.session_state.tx_history.insert(0, {
                        "Timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                        "Account": user,
                        "Type": "Deposit",
                        "Amount (Rs.)": int(dep_amt),
                        "Balance (Rs.)": acct[2],
                    })
                    st.success(f"Deposited Rs. {int(dep_amt):,}. New Balance: Rs. {acct[2]:,}")

    with c_wit:
        with st.container(border=True):
            st.subheader("Withdraw")
            wit_pin = st.text_input("Enter 4-Digit PIN", type="password", max_chars=4, key="wit_pin")
            wit_amt = st.number_input("Withdraw Amount (Rs.)", min_value=1, value=200, step=100, key="wit_amt")
            if st.button("Withdraw Funds", use_container_width=True):
                if wit_pin != acct[1]:
                    st.error("PIN does not match.")
                elif wit_amt > acct[2]:
                    st.error("Insufficient balance.")
                else:
                    acct[2] -= int(wit_amt)
                    st.session_state.tx_history.insert(0, {
                        "Timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                        "Account": user,
                        "Type": "Withdraw",
                        "Amount (Rs.)": int(wit_amt),
                        "Balance (Rs.)": acct[2],
                    })
                    st.success(f"Withdrew Rs. {int(wit_amt):,}. New Balance: Rs. {acct[2]:,}")

    with c_bal:
        with st.container(border=True):
            st.subheader("Balance Check")
            bal_pin = st.text_input("Enter 4-Digit PIN", type="password", max_chars=4, key="bal_pin")
            if st.button("Verify Balance", use_container_width=True):
                if bal_pin != acct[1]:
                    st.error("PIN does not match.")
                else:
                    st.info(f"Verified Current Balance: Rs. {acct[2]:,}")

    if st.session_state.tx_history:
        with st.container(border=True):
            st.subheader("Recent Transactions")
            user_tx = [t for t in st.session_state.tx_history if t["Account"] == user]
            if user_tx:
                st.dataframe(pd.DataFrame(user_tx), use_container_width=True, hide_index=True)
            else:
                st.caption("No transactions recorded in this session yet.")
