# bank-application

simple banking portal with pin-gated deposits, withdrawals, signup validation, and live session ledger on streamlit.

## what it does
converted the cli banking script into a streamlit web app. supports account signup (enforces 8+ char password complexity, 4-digit pin, rs. 500 min deposit), login, deposits, withdrawals, balance checks, and session transaction history.

## what's not working / current limits
state lives in streamlit session memory—accounts and transactions reset when the session restarts (no external database hooked up yet).

## live app
[https://anand0295-bank-application-app-z3mxcj.streamlit.app/](https://anand0295-bank-application-app-z3mxcj.streamlit.app/)
