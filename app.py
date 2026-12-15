from flask import Flask, request, redirect, session, render_template_string
import json, os

app = Flask(__name__)
app.secret_key = "siri123"

DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                d = json.load(f)
                return d.get("customers", []), d.get("loans", [])
        except:
            pass
    return [], []

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump({"customers": customers, "loans": loans}, f)

customers, loans = load_data()

LAYOUT = """
<html><head><title>Lending System</title>
<style>
body{font-family:Arial;background:#f4f4f4;margin:0;padding:0}
.top{background:#1a73e8;color:white;padding:15px 25px;display:flex;justify-content:space-between;align-items:center}
.top a{color:white;text-decoration:none;margin-left:15px;font-weight:bold}
.card{background:white;padding:25px;min-height:calc(100vh - 70px);box-sizing:border-box;max-width:100%;margin:0}
input,select{width:100%;padding:12px;margin:8px 0;border:1px solid #ddd;border-radius:8px;box-sizing:border-box}
button{background:#1a73e8;color:white;padding:12px 20px;border:none;border-radius:8px;cursor:pointer;font-weight:bold}
table{width:100%;border-collapse:collapse;margin-top:15px}
th,td{border:1px solid #ddd;padding:10px;text-align:left}
th{background:#1a73e8;color:white}
.box{display:inline-block;background:#e8f0fe;padding:20px;margin:10px;border-radius:12px;min-width:180px}
</style></head>
<body>
<div class="top"><b>💰 Lending System</b><div><a href="/">Dashboard</a> <a href="/add">➕ Ongeza Mteja</a> <a href="/loan">💸 Toa Mkopo</a> <a href="/logout">Logout</a></div></div>
<div class="card">__BODY__</div>
</body></html>
"""

def page(body):
    return render_template_string(LAYOUT.replace("__BODY__", body))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        if request.form.get("u")=="admin" and request.form.get("p")=="admin123":
            session["user"]="admin"
            return redirect("/")
        return page("<h3>Password si sahihi</h3><a href='/login'>Jaribu tena</a>")
    return page("<h2>Login</h2><form method='post'><input name='u' placeholder='Username'><input name='p' type='password' placeholder='Password'><button>Ingia</button></form>")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/")
def home():
    if "user" not in session: return redirect("/login")
    total_balance = sum(c['balance'] for c in customers)
    total_loans = sum(l['amount'] for l in loans)
    rows = "".join([f"<tr><td>{c['name']}</td><td>{c['id']}</td><td>{c['phone']}</td><td>KSh {c['balance']:,}</td></tr>" for c in customers])
    return page(f"<h2>Dashboard</h2><div class='box'><h3>Wateja</h3><h1>{len(customers)}</h1></div><div class='box'><h3>Jumla Balance</h3><h1>KSh {total_balance:,}</h1></div><div class='box'><h3>Mikopo</h3><h1>KSh {total_loans:,}</h1></div><h3>Wateja Wote</h3><table><tr><th>Jina</th><th>ID</th><th>Simu</th><th>Balance</th></tr>{rows}</table>")

@app.route("/add", methods=["GET","POST"])
def add():
    if "user" not in session: return redirect("/login")
    if request.method=="POST":
        customers.append({"name":request.form.get("name"),"id":request.form.get("id"),"phone":request.form.get("phone"),"balance":int(request.form.get("balance") or 0)})
        save_data()
        return redirect("/")
    return page("<h2>Ongeza Mteja Mpya</h2><form method='post'><input name='name' placeholder='Jina Kamili' required><input name='id' placeholder='ID Number' required><input name='phone' placeholder='Simu' required><input name='balance' type='number' placeholder='Balance' required><button>Hifadhi Mteja</button></form>")

@app.route("/loan", methods=["GET","POST"])
def loan():
    if "user" not in session: return redirect("/login")
    if request.method=="POST":
        loans.append({"customer":request.form.get("customer"),"amount":int(request.form.get("amount") or 0)})
        save_data()
        return redirect("/")
    opts = "".join([f"<option>{c['name']}</option>" for c in customers])
    return page(f"<h2>Toa Mkopo</h2><form method='post'><select name='customer'>{opts}</select><input name='amount' type='number' placeholder='Kiasi' required><button>Toa Mkopo</button></form>")

import os
if __name__=="__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)