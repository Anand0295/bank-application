# Bank Application - Persistent SQLite Banking Portal

## About Project

Bank Application converts a command-line Python banking system (`Bank/bank.py`) into an interactive web portal backed by local **SQLite** persistence (`bank_data.db`).

Users can register new accounts with enforced password complexity and 4-digit PIN validation, sign in securely, perform PIN-verified deposits and withdrawals, inspect balances, and review their persistent transaction history.

## Key Features

- **username:** Unique account holder identifier.
- **password:** Validated credential requiring uppercase, lowercase, digit, special character, and 8+ length.
- **pin:** 4-digit numeric PIN required for deposits, withdrawals, and balance verification.
- **balance:** Current account balance in Rs. persisted in SQLite.
- **transactions:** Timestamped ledger of opening deposits, deposits, and withdrawals.

## Potential Applications

- Interactive personal banking workflow simulation and PIN-gated transaction verification.
- Lightweight SQLite account and ledger management in Python.

## Learning Objectives

- Migrate a procedural Python CLI application into a stateful Streamlit web app.
- Implement input validation, PIN verification, and SQLite CRUD persistence.

## Project Characteristics

- **Storage:** SQLite (`bank_data.db`) with `accounts` and `transactions` tables
- **Format:** Relational SQLite tables and Streamlit DataFrames
- **Domain:** FinTech, Account Management, and Python Web Applications

This project is structured for reproducible exploration and clean deployment on Streamlit Community Cloud.

## Live App

[https://anand0295-bank-application-app-z3mxcj.streamlit.app/](https://anand0295-bank-application-app-z3mxcj.streamlit.app/)
