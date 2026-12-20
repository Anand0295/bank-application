# bank-application

persistent sqlite banking portal with pin-gated deposits, withdrawals, signup validation, and live ledger on streamlit.

## what it does
sqlite-backed banking portal on streamlit. supports account signup (8+ char password complexity, 4-digit pin, rs. 500 min deposit), login, deposits, withdrawals, balance checks, and persistent transaction history.

## what's not working / current limits
uses local sqlite (bank_data.db) inside the app container rather than an external managed postgres cluster.

## live app
[https://anand0295-bank-application-app-z3mxcj.streamlit.app/](https://anand0295-bank-application-app-z3mxcj.streamlit.app/)
