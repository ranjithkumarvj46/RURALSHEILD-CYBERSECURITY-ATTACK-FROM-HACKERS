# RuralShield All-in-One Demo

A local Flask demo app that behaves like a small digital banking security application.

## Features
- Login + logout
- Protected pages
- Home dashboard
- Send Money flow
- Security Check
- Transaction history
- Security alerts
- Profile page
- Working sidebar navigation
- Demo data
- Risk engine: approve / MFA / block

## Demo login
Email: `demo@ruralshield.app`
Password: `1234`

## Run on Mac / VS Code

Open Terminal inside this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Then open:

`http://127.0.0.1:5000`

To stop the server press `Control + C`.

## Demo transfer tests
- ₹5,000 → Approved
- ₹15,000 → MFA required
- ₹30,000 + unusual location → Blocked

This is a project/demo simulator. It does not connect to real banking systems or process real money.
