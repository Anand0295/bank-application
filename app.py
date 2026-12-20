"""Streamlit web interface for the Bank Application with SQLite persistence."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Bank Application", layout="wide")

DB_PATH = Path(__file__).resolve().parent / "bank_data.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS accounts (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            pin TEXT NOT NULL,
            balance INTEGER NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            account TEXT NOT NULL,
            tx_type TEXT NOT NULL,
            amount INTEGER NOT NULL,
            balance INTEGER NOT NULL
        )
        """
    )
    cur = conn.execute("SELECT COUNT(*) FROM accounts")
    if cur.fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO accounts (username, password, pin, balance) VALUES (?, ?, ?, ?)",
            [("user1", "User@123", "1234", 1000), ("user2", "Python#123", "5678", 0)],
        )
    conn.commit()
    return conn


def validate_password(password: str) -> bool:
    upper = sum(1 for c in password if c.isupper())
    lower = sum(1 for c in password if c.islower())
    digit = sum(1 for c in password if c.isdigit())
    special = sum(1 for c in password if not c.isalnum())
    return len(password) >= 8 and upper >= 1 and lower >= 1 and digit >= 1 and special >= 1


def validate_pin(pin: str) -> bool:
    return pin.isdigit() and len(pin) == 4


conn = get_conn()

if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None

with st.sidebar:
    st.header("Bank Account Portal")
    if st.session_state.logged_in_user:
        st.success(f"Signed in as {st.session_state.logged_in_user}")
        if st.button("Sign Out", use_container_width=True):
            st.session_state.logged_in_user = None
            st.rerun()
    else:
        st.info("Sign in or create a new account.")
        st.caption("Demo account: user1 / User@123 (PIN: 1234)")

st.title("Bank Application")
st.write("Persistent SQLite banking portal for deposits, withdrawals, balance checks, and registration.")

if not st.session_state.logged_in_user:
    col_login, col_signup = st.columns(2)

    with col_login:
        with st.container(border=True):
            st.subheader("Account Login")
            l_user = st.text_input("Username", key="login_user")
            l_pass = st.text_input("Password", type="password", key="login_pass")
            if st.button("Login", type="primary", use_container_width=True):
                row = conn.execute("SELECT password FROM accounts WHERE username = ?", (l_user,)).fetchone()
                if not row:
                    st.error("Username does not exist.")
                elif l_pass != row[0]:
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
                exists = conn.execute("SELECT 1 FROM accounts WHERE username = ?", (s_user,)).fetchone()
                if not s_user:
                    st.error("Enter a username.")
                elif exists:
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
                    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                    conn.execute(
                        "INSERT INTO accounts (username, password, pin, balance) VALUES (?, ?, ?, ?)",
                        (s_user, s_pass, s_pin, int(s_amount)),
                    )
                    conn.execute(
                        "INSERT INTO transactions (timestamp, account, tx_type, amount, balance) VALUES (?, ?, ?, ?, ?)",
                        (ts, s_user, "Opening Deposit", int(s_amount), int(s_amount)),
                    )
                    conn.commit()
                    st.success(f"Account '{s_user}' saved to database. You can now sign in.")
else:
    user = st.session_state.logged_in_user
    _, acct_pin, acct_bal = conn.execute(
        "SELECT password, pin, balance FROM accounts WHERE username = ?", (user,)
    ).fetchone()

    m1, m2, m3 = st.columns(3)
    m1.metric("Account Holder", user)
    m2.metric("Current Balance", f"Rs. {acct_bal:,}")
    m3.metric("Persistence", "SQLite Active")

    c_dep, c_wit, c_bal = st.columns(3)

    with c_dep:
        with st.container(border=True):
            st.subheader("Deposit")
            dep_pin = st.text_input("Enter 4-Digit PIN", type="password", max_chars=4, key="dep_pin")
            dep_amt = st.number_input("Deposit Amount (Rs.)", min_value=1, value=500, step=100, key="dep_amt")
            if st.button("Deposit Funds", type="primary", use_container_width=True):
                if dep_pin != acct_pin:
                    st.error("PIN does not match.")
                else:
                    new_bal = acct_bal + int(dep_amt)
                    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                    conn.execute("UPDATE accounts SET balance = ? WHERE username = ?", (new_bal, user))
                    conn.execute(
                        "INSERT INTO transactions (timestamp, account, tx_type, amount, balance) VALUES (?, ?, ?, ?, ?)",
                        (ts, user, "Deposit", int(dep_amt), new_bal),
                    )
                    conn.commit()
                    st.rerun()

    with c_wit:
        with st.container(border=True):
            st.subheader("Withdraw")
            wit_pin = st.text_input("Enter 4-Digit PIN", type="password", max_chars=4, key="wit_pin")
            wit_amt = st.number_input("Withdraw Amount (Rs.)", min_value=1, value=200, step=100, key="wit_amt")
            if st.button("Withdraw Funds", use_container_width=True):
                if wit_pin != acct_pin:
                    st.error("PIN does not match.")
                elif wit_amt > acct_bal:
                    st.error("Insufficient balance.")
                else:
                    new_bal = acct_bal - int(wit_amt)
                    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                    conn.execute("UPDATE accounts SET balance = ? WHERE username = ?", (new_bal, user))
                    conn.execute(
                        "INSERT INTO transactions (timestamp, account, tx_type, amount, balance) VALUES (?, ?, ?, ?, ?)",
                        (ts, user, "Withdraw", int(wit_amt), new_bal),
                    )
                    conn.commit()
                    st.rerun()

    with c_bal:
        with st.container(border=True):
            st.subheader("Balance Check")
            bal_pin = st.text_input("Enter 4-Digit PIN", type="password", max_chars=4, key="bal_pin")
            if st.button("Verify Balance", use_container_width=True):
                if bal_pin != acct_pin:
                    st.error("PIN does not match.")
                else:
                    st.info(f"Verified Current Balance: Rs. {acct_bal:,}")

    tx_rows = conn.execute(
        "SELECT timestamp, tx_type, amount, balance FROM transactions WHERE account = ? ORDER BY id DESC LIMIT 25",
        (user,),
    ).fetchall()
    if tx_rows:
        with st.container(border=True):
            st.subheader("Transaction History")
            st.dataframe(
                pd.DataFrame(tx_rows, columns=["Timestamp", "Type", "Amount (Rs.)", "Balance (Rs.)"]),
                use_container_width=True,
                hide_index=True,
            )
