from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = "ruralshield-demo-secret-key"

DEMO_USER = {
    "name": "Demo User",
    "email": "demo@ruralshield.app",
    "password": "1234",
    "account": "RS-2026-001",
    "phone": "+91 98765 43210",
    "balance": 48500.00,
}

transactions = [
    {"date": "06 Oct 2026, 10:20 AM", "type": "Credit", "description": "Government Benefit", "amount": 12000.00, "status": "Completed"},
    {"date": "05 Oct 2026, 06:15 PM", "type": "Debit", "description": "Grocery Store", "amount": 1850.00, "status": "Completed"},
    {"date": "03 Oct 2026, 09:40 AM", "type": "Debit", "description": "Mobile Recharge", "amount": 499.00, "status": "Completed"},
]
alerts = [
    {"time": "Today, 09:12 AM", "title": "Security check ready", "message": "Your account is protected by RuralShield risk monitoring.", "level": "info"},
]

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.context_processor
def inject_user():
    return {"user": DEMO_USER, "logged_in": session.get("logged_in", False)}

@app.route("/")
def index():
    return redirect(url_for("home") if session.get("logged_in") else url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        if email == DEMO_USER["email"] and password == DEMO_USER["password"]:
            session["logged_in"] = True
            session["user_email"] = email
            flash("Login successful. Welcome to RuralShield!", "success")
            return redirect(url_for("home"))
        flash("Invalid demo login. Use demo@ruralshield.app / 1234", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

@app.route("/home")
@login_required
def home():
    return render_template("home.html", transactions=transactions[:5], alerts=alerts[:3])

@app.route("/send-money", methods=["GET", "POST"])
@login_required
def send_money():
    result = None
    if request.method == "POST":
        recipient = request.form.get("recipient", "").strip()
        amount_raw = request.form.get("amount", "0").strip()
        try:
            amount = float(amount_raw)
        except ValueError:
            amount = 0

        failed_logins = int(request.form.get("failed_logins", "0") or 0)
        unusual_location = request.form.get("unusual_location") == "on"

        if not recipient or amount <= 0:
            result = {"status": "danger", "title": "Check the details", "message": "Enter a valid recipient and amount."}
        elif amount > DEMO_USER["balance"]:
            result = {"status": "danger", "title": "Insufficient balance", "message": "The demo account does not have enough balance."}
        else:
            risk = 0
            if amount >= 25000:
                risk += 55
            elif amount >= 10000:
                risk += 30
            if failed_logins >= 3:
                risk += 25
            elif failed_logins >= 1:
                risk += 10
            if unusual_location:
                risk += 20

            if risk >= 70:
                result = {"status": "danger", "title": "Transfer blocked", "message": f"RuralShield blocked this transfer. Risk score: {risk}/100."}
                alerts.insert(0, {
                    "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
                    "title": "Suspicious transfer blocked",
                    "message": f"₹{amount:,.2f} to {recipient} was blocked by risk monitoring.",
                    "level": "danger",
                })
            elif risk >= 35:
                result = {"status": "warning", "title": "MFA verification required", "message": f"Extra verification is required. Risk score: {risk}/100. For this demo, use the Security Check page to review the event."}
                alerts.insert(0, {
                    "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
                    "title": "MFA requested",
                    "message": f"Additional verification requested for ₹{amount:,.2f} to {recipient}.",
                    "level": "warning",
                })
            else:
                DEMO_USER["balance"] -= amount
                transactions.insert(0, {
                    "date": datetime.now().strftime("%d %b %Y, %I:%M %p"),
                    "type": "Debit",
                    "description": f"Transfer to {recipient}",
                    "amount": amount,
                    "status": "Completed",
                })
                result = {"status": "success", "title": "Transfer approved", "message": f"₹{amount:,.2f} sent to {recipient}. Risk score: {risk}/100."}
    return render_template("send_money.html", result=result)

@app.route("/security")
@login_required
def security():
    return render_template("security.html")

@app.route("/transactions")
@login_required
def transaction_history():
    return render_template("transactions.html", transactions=transactions)

@app.route("/alerts")
@login_required
def alert_history():
    return render_template("alerts.html", alerts=alerts)

@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html")

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
