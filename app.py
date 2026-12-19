import os, json
from flask import Flask, request, redirect, render_template_string
import psycopg2
from datetime import date, timedelta
app = Flask(__name__)

def get_conn():
    url = os.environ.get("DATABASE_URL")
    if not url:
        return None
    return psycopg2.connect(url)

def load_data():
    conn = get_conn()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS store (id INT PRIMARY KEY, data JSONB)")
            cur.execute("SELECT data FROM store WHERE id=1")
            row = cur.fetchone()
            cur.close(); conn.close()
            if row:
                d = row[0]
                return d.get("customers", []), d.get("loans", [])
        except Exception as e:
            print("load error", e)
    if os.path.exists("data.json"):
        try:
            with open("data.json", "r") as f:
                d = json.load(f)
                return d.get("customers", []), d.get("loans", [])
        except:
            pass
    return [], []

def save_data():
    conn = get_conn()
    data = {"customers": customers, "loans": loans}
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS store (id INT PRIMARY KEY, data JSONB)")
            cur.execute("INSERT INTO store (id, data) VALUES (1, %s) ON CONFLICT (id) DO UPDATE SET data = EXCLUDED.data", [json.dumps(data)])
            conn.commit(); cur.close(); conn.close()
            return
        except Exception as e:
            print("save error", e)
    with open("data.json", "w") as f:
        json.dump(data, f)

customers, loans = load_data()

HTML = """
<!DOCTYPE html><html><head><title>Lending System</title>
<style>body{font-family:Arial;margin:0;background:#f2f2f2}h1{background:#0b6e4f;color:white;margin:0;padding:20px;text-align:center}h2{margin:15px}form,table{background:white;margin:15px;padding:15px;border-radius:12px}input{display:block;width:90%;padding:12px;margin:8px 0;border:1px solid #ccc;border-radius:8px}button{background:#0b6e4f;color:white;padding:12px 20px;border:none;border-radius:8px;font-weight:bold}table{width:95%;border-collapse:collapse}th,td{padding:8px;border-bottom:1px solid #ddd;text-align:left}</style>
</head><body>
<h1>Lending System</h1>
<h2>Add Customer</h2>
<form action="/add_customer" method="post">
<input name="name" placeholder="Name" required>
<input name="phone" placeholder="Phone" required>
<input name="id_number" placeholder="ID Number">
<button>Add Customer</button></form>
<h2>Customers</h2>
<table><tr><th>Name</th><th>Phone</th><th>ID</th><th>Action</th></tr>
{% for c in customers %}<tr><td>{{c.name}}</td><td>{{c.phone}}</td><td>{{c.id_number}}</td>
<td><a href="/delete_customer/{{loop.index0}}">Delete</a></td></tr>{% endfor %}</table>
<h2>Add Loan</h2>
<form action="/add_loan" method="post">
<input name="customer" placeholder="Customer Name" required>
<input name="amount" type="number" placeholder="Amount" required>
<input name="interest" type="number" placeholder="Interest %" value="10">
<button>Add Loan</button></form>
<h2>Loans</h2>
<table><tr><th>Customer</th><th>Amount</th><th>Interest</th><th>Total</th><th>Paid</th><th>Balance</th><th>Pay</th><th>Action</th></tr>
{% for l in loans %}<tr><td>{{l.customer}}</td><td>{{l.amount}}</td><td>{{l.interest}}%</td><td>{{l.total}}</td><td>{{l.get('paid',0)}}</td><td>{{l.total - l.get('paid',0)}}</td><td><form action="/pay_loan/{{loop.index0}}" method="post" style="margin:0"><input name="pay" type="number" placeholder="Amount" required style="width:80px;display:inline"><button>Pay</button></form></td><td><a href="/delete_loan/{{loop.index0}}">Delete</a></td></tr>{% endfor %}</table>
<input id="q" onkeyup="doSearch()" placeholder="Search customer..." style="margin:15px;padding:12px;width:90%;border:1px solid #ccc;border-radius:8px">
<script>function doSearch(){var q=document.getElementById('q').value.toLowerCase();document.querySelectorAll('table tr').forEach(function(r,i){if(i==0)return;r.style.display=r.textContent.toLowerCase().includes(q)?'':'none'})}</script>
"""

@app.route("/")
def index():
    q = request.args.get("q", "").lower().strip()
    loans = apply_weekly()
    
    filtered_customers = customers
    filtered_loans = loans
    if q:
        filtered_customers = [c for c in customers if q in c.get("name", "").lower() or q in c.get("phone", "").lower()]
        filtered_loans = [l for l in loans if q in l.get("customer", "").lower()]
    return render_template_string(HTML, customers=filtered_customers, loans=filtered_loans)
@app.route("/add_customer", methods=["POST"])
def add_customer():
    customers.append({"name": request.form.get("name"), "phone": request.form.get("phone"), "id_number": request.form.get("id_number")})
    save_data()
    return redirect("/")

@app.route("/add_loan", methods=["POST"])
def add_loan():
    try:
        amount = float(request.form.get("amount", 0))
        interest = float(request.form.get("interest", 10))
    except:
        amount, interest = 0, 10
    total = amount + (amount * interest / 100)
    loans.append({"customer": request.form.get("customer"), "amount": amount, "interest": interest, "total": total, "paid":0, "last_interest": str(date.today())})
    save_data()
    return redirect("/")



@app.route("/pay_loan/<int:i>", methods=["POST"])
def pay_loan(i):
    if 0 <= i < len(loans):
        try:
            pay = float(request.form.get("pay", 0))
        except:
            pay = 0
        loans[i]["paid"] = loans[i].get("paid", 0) + pay
        save_data()
    return redirect("/")

def apply_weekly():
    today = date.today()
    changed = False
    for l in loans:
        last_str = l.get("last_interest")
        if last_str:
            try:
                last = date.fromisoformat(last_str)
            except:
                last = today
        else:
            last = today
        weeks = (today - last).days // 7
        if weeks > 0:
            l["total"] = round(l.get("total", 0) + l.get("principal", 0) * 0.1 * weeks, 2)
            l["last_interest"] = str(today)
            changed = True
    if changed:
        save_data()
    return loans
