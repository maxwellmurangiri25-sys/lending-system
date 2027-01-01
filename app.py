import os
from flask import Flask, request, redirect
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
DATABASE_URL = os.environ.get("DATABASE_URL")

def get_db():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def init_db():
    conn = get_db(); cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS customers (id SERIAL PRIMARY KEY, name TEXT, id_no TEXT, tel TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS loans (id SERIAL PRIMARY KEY, customer TEXT, amount INT, interest INT, total INT, date TEXT, status TEXT DEFAULT 'Active')")
    cur.execute("""CREATE TABLE IF NOT EXISTS loan_forms (
        id SERIAL PRIMARY KEY, form_no TEXT, date TEXT, name TEXT, id_no TEXT, tel TEXT,
        occupation TEXT, marriage TEXT, spouse TEXT, spouse_id TEXT, spouse_tel TEXT, spouse_occ TEXT,
        address TEXT, building TEXT, amount INT, amount_words TEXT, purpose TEXT, duration TEXT,
        sec1 TEXT, sec2 TEXT, sec3 TEXT,
        g1_name TEXT, g1_id TEXT, g1_tel TEXT,
        g2_name TEXT, g2_id TEXT, g2_tel TEXT,
        interest INT, total INT
    )""")
    cur.execute("CREATE TABLE IF NOT EXISTS payments (id SERIAL PRIMARY KEY, customer TEXT, form_id INT, amount INT, date TEXT, method TEXT)")
    conn.commit(); cur.close(); conn.close()
try:
    init_db()
except:
    pass

STYLE = """
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;margin:0;background:#f2f2f2}
.top{background:#0b6e4f;color:white;padding:20px;text-align:center}
.card{background:white;margin:15px;padding:15px;border-radius:12px}
.btn{display:block;background:#0b6e4f;color:white;text-align:center;padding:14px;border-radius:10px;text-decoration:none;margin:10px 0;font-weight:bold}
.btn2{display:block;background:#FFD700;color:#000;text-align:center;padding:14px;border-radius:10px;text-decoration:none;margin:10px 0;font-weight:bold}
.small{background:#0b4a7a;color:#fff;padding:6px 12px;border-radius:6px;text-decoration:none;font-size:13px}
input,select{width:100%;padding:12px;margin:5px 0;border-radius:8px;border:1px solid #ccc;box-sizing:border-box}
button{background:#0b6e4f;color:#fff;padding:14px;width:100%;border:none;border-radius:10px;font-weight:bold}
.box{background:#fff;padding:15px;border-radius:12px;max-width:700px;margin:15px auto}
</style>
"""

@app.route("/")
def home():
    q = request.args.get("q", "").strip()
    conn = get_db(); cur = conn.cursor()
    if q:
        like = f"%{q}%"
        cur.execute("SELECT * FROM customers WHERE name ILIKE %s OR id_no ILIKE %s OR tel ILIKE %s ORDER BY id DESC", (like, like, like)); customers = cur.fetchall()
        cur.execute("SELECT * FROM loans WHERE customer ILIKE %s ORDER BY id DESC", (like,)); loans = cur.fetchall()
        cur.execute("SELECT * FROM loan_forms WHERE name ILIKE %s OR id_no ILIKE %s OR form_no ILIKE %s ORDER BY id DESC", (like, like, like)); forms = cur.fetchall()
        cur.execute("SELECT * FROM payments WHERE customer ILIKE %s ORDER BY id DESC", (like,)); payments = cur.fetchall()
    else:
        cur.execute("SELECT * FROM customers ORDER BY id DESC"); customers = cur.fetchall()
        cur.execute("SELECT * FROM loans ORDER BY id DESC"); loans = cur.fetchall()
        cur.execute("SELECT * FROM loan_forms ORDER BY id DESC"); forms = cur.fetchall()
        cur.execute("SELECT * FROM payments ORDER BY id DESC"); payments = cur.fetchall()
    cur.close(); conn.close()

    cust_rows = "".join([f"<tr><td>{c['name']}</td><td>{c['id_no']}</td><td>{c['tel']}</td></tr>" for c in customers]) or "<tr><td colspan='3' style='text-align:center'>Hakuna customer</td></tr>"
    loan_rows = "".join([f"<tr><td>{l['customer']}</td><td>{l['amount']}</td><td>{l['interest']}</td><td>{l['total']}</td><td>{l['date']}</td><td>{l['status']}</td></tr>" for l in loans]) or "<tr><td colspan='6' style='text-align:center'>Hakuna loan</td></tr>"

    form_rows = ""
    for f in forms:
        # hesabu payments za huyu
        conn2 = get_db(); cur2 = conn2.cursor()
        cur2.execute("SELECT COALESCE(SUM(amount),0) as s FROM payments WHERE form_id=%s", (f['id'],)); paid = cur2.fetchone()['s']
        cur2.close(); conn2.close()
        balance = f['total'] - paid
        status = "✅ PAID" if balance <= 0 else f"Balance {balance}"
        form_rows += f"<tr><td>{f['form_no']}</td><td>{f['name']}</td><td>{f['amount']}</td><td>{f['total']}</td><td>{paid}</td><td>{balance}</td><td>{status}</td><td><a class='small' href='/view_form/{f['id']}'>VIEW</a> <a class='small' style='background:#FFD700;color:#000' href='/add_payment?form_id={f['id']}&customer={f['name']}'>PAY</a></td></tr>"
    if not form_rows:
        form_rows = "<tr><td colspan='8' style='text-align:center'>Hakuna loan form</td></tr>"

    pay_rows = "".join([f"<tr><td>{p['customer']}</td><td>{p['amount']}</td><td>{p['method']}</td><td>{p['date']}</td></tr>" for p in payments]) or "<tr><td colspan='4' style='text-align:center'>Hakuna payment bado</td></tr>"

    return f"""
    {STYLE}
    <style>
    table{{width:100%;border-collapse:collapse;background:#fff;margin:10px 0;display:block;overflow-x:auto;white-space:nowrap}}
    th{{background:#0b6e4f;color:#fff;padding:10px;text-align:left}}
    td{{padding:10px;border-bottom:1px solid #ddd}}
    tr:nth-child(even) td{{background:#f9f9f9}}
    h3{{color:#0b4a7a;margin-top:25px}}
    .topbar{{display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:12px 15px;background:#fff;position:sticky;top:0;z-index:10;border-bottom:1px solid #ddd}}
    .mini{{padding:8px 12px;border-radius:20px;font-size:13px;font-weight:bold;text-decoration:none;white-space:nowrap}}
    .m1{{background:#0b6e4f;color:#fff}} .m2{{background:#0b4a7a;color:#fff}} .m3{{background:#FFD700;color:#000}} .m4{{background:#FF6B00;color:#fff}}
    .searchbox{{flex:1;min-width:140px;display:flex;gap:5px}}
    .searchbox input{{padding:8px;border-radius:20px;border:1px solid #ccc;margin:0}}
    .searchbox button{{padding:8px 14px;border-radius:20px;width:auto;font-size:13px}}
    </style>
    <div class='top'><h2 style='margin:0'>JIJENGE FRIENDS S.H.G</h2><p style='margin:5px 0 0'>LENDING SYSTEM</p></div>
    <div class='topbar'>
      <a class='mini m1' href='/add_customer'>+ CUSTOMER</a>
      <a class='mini m2' href='/add_loan'>+ LOAN</a>
      <a class='mini m3' href='/loan_form'>📝 LOAN FORM</a>
      <a class='mini m4' href='/add_payment'>💵 PAYMENT</a>
      <form class='searchbox' method='GET' action='/'><input name='q' placeholder='Search jina / ID...' value='{q}'><button type='submit'>🔍</button></form>
    </div>
    <div style='padding:0 15px'>
    <h3>👥 CUSTOMERS</h3>
    <table><tr><th>Name</th><th>ID No</th><th>Tel</th></tr>{cust_rows}</table>
    <h3>💰 LOANS</h3>
    <table><tr><th>Customer</th><th>Amount</th><th>Interest</th><th>Total</th><th>Date</th><th>Status</th></tr>{loan_rows}</table>
    <h3>📝 LOAN APPLICATION FORMS</h3>
    <table><tr><th>Form No</th><th>Name</th><th>Amount</th><th>Total</th><th>Paid</th><th>Balance</th><th>Status</th><th>Action</th></tr>{form_rows}</table>
    <h3>💵 PAYMENTS</h3>
    <table><tr><th>Customer</th><th>Amount Paid</th><th>Method</th><th>Date</th></tr>{pay_rows}</table>
    </div>
    """
@app.route("/add_customer", methods=["GET","POST"])
def add_customer():
    if request.method=="POST":
        conn=get_db(); cur=conn.cursor()
        cur.execute("INSERT INTO customers (name,id_no,tel) VALUES (%s,%s,%s)", (request.form["name"], request.form["id_no"], request.form["tel"]))
        conn.commit(); cur.close(); conn.close(); return redirect("/")
    return f"""{STYLE}<div class='box'><h2>ADD CUSTOMER</h2><form method='POST'>Name: <input name='name' required><br>ID: <input name='id_no' required><br>Tel: <input name='tel' required><br><button>SAVE</button></form><br><a href='/'>Rudi</a></div>"""

@app.route("/add_loan", methods=["GET","POST"])
def add_loan():
    if request.method=="POST":
        amount=int(request.form["amount"]); interest=int(amount*0.10); total=amount+interest
        conn=get_db(); cur=conn.cursor()
        cur.execute("INSERT INTO loans (customer,amount,interest,total,date) VALUES (%s,%s,%s,%s,%s)", (request.form["customer"], amount, interest, total, request.form["date"]))
        conn.commit(); cur.close(); conn.close(); return redirect("/")
    return f"""{STYLE}<div class='box'><h2>ADD LOAN</h2><form method='POST'>Customer: <input name='customer' required><br>Amount: <input name='amount' type='number' required><br>Date: <input name='date' type='date' required><br><button>SAVE</button></form><br><a href='/'>Rudi</a></div>"""

@app.route("/loan_form", methods=["GET", "POST"])
def loan_form():
    if request.method == "POST":
        f = request.form
        amount = int(f.get("amount") or 0)
        interest = int(amount * 0.10)
        total = amount + interest
        conn = get_db(); cur = conn.cursor()
        cur.execute("""INSERT INTO loan_forms (form_no,date,name,id_no,tel,occupation,marriage,spouse,spouse_id,spouse_tel,spouse_occ,address,building,amount,amount_words,purpose,duration,sec1,sec2,sec3,g1_name,g1_id,g1_tel,g2_name,g2_id,g2_tel,interest,total)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (f.get("form_no"), f.get("date"), f.get("name"), f.get("id_no"), f.get("tel"), f.get("occupation"), f.get("marriage"), f.get("spouse"), f.get("spouse_id"), f.get("spouse_tel"), f.get("spouse_occ"), f.get("address"), f.get("building"), amount, f.get("amount_words"), f.get("purpose"), f.get("duration"), f.get("sec1"), f.get("sec2"), f.get("sec3"), f.get("g1_name"), f.get("g1_id"), f.get("g1_tel"), f.get("g2_name"), f.get("g2_id"), f.get("g2_tel"), interest, total))
        new_id = cur.fetchone()[0] if cur.description else None
        # get last id
        cur.execute("SELECT MAX(id) as id FROM loan_forms"); new_id = cur.fetchone()["id"]
        conn.commit(); cur.close(); conn.close()
        return redirect(f"/view_form/{new_id}")
    return """
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>body{font-family:Arial;padding:15px;background:#f2f2f2} .box{background:#fff;padding:15px;border-radius:12px;max-width:700px;margin:auto} input,select{width:100%;padding:12px;margin:5px 0;border-radius:8px;border:1px solid #ccc} button{background:#0b6e4f;color:#fff;padding:14px;width:100%;border:none;border-radius:10px;font-weight:bold} h2{text-align:center;color:#0b4a7a}</style>
    <div class='box'><h2>JIJENGE FRIENDS S.H.G<br>LOAN APPLICATION FORM</h2>
    <form method='POST'>
    Form No: <input name='form_no' placeholder='e.g 580'>
    Date: <input name='date' type='date' required>
    <h3>Borrower</h3>
    Name: <input name='name' required>
    ID No: <input name='id_no' required>
    Tel No: <input name='tel' required>
    Occupation: <input name='occupation'>
    Marriage Status: <select name='marriage'><option>Single</option><option>Married</option><option>Widowed</option><option>Divorced</option></select>
    Name of Spouse: <input name='spouse'>
    Spouse ID: <input name='spouse_id'>
    Spouse Tel: <input name='spouse_tel'>
    Spouse Occupation: <input name='spouse_occ'>
    Address / Village / Town: <input name='address'>
    Nearest Building: <input name='building'>
    <h3>Loan Details</h3>
    Loan Amount Kshs: <input name='amount' type='number' required>
    Amount in Words: <input name='amount_words' placeholder='e.g Ten Thousand Only'>
    Purpose: <input name='purpose'>
    Duration (weeks): <input name='duration' type='number' value='1'>
    <h3>Security Items</h3>
    1: <input name='sec1'> 2: <input name='sec2'> 3: <input name='sec3'>
    <h3>Guarantor 1</h3>
    Name: <input name='g1_name'> ID: <input name='g1_id'> Tel: <input name='g1_tel'>
    <h3>Guarantor 2</h3>
    Name: <input name='g2_name'> ID: <input name='g2_id'> Tel: <input name='g2_tel'>
    <br><button>SAVE & GENERATE FORM →</button>
    </form><br><a href='/'>⬅ Rudi</a></div>
    """

@app.route("/view_form/<int:id>")
def view_form(id):
    conn = get_db(); cur = conn.cursor()
    cur.execute("SELECT * FROM loan_forms WHERE id=%s", (id,)); f = cur.fetchone()
    cur.close(); conn.close()
    if not f:
        return redirect("/")
    return f"""
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
    body{{font-family:Arial;padding:20px;max-width:800px;margin:auto;color:#000;background:#fff}}
    h2,h3{{text-align:center;color:#0b4a7a;margin:2px}}
    .top{{text-align:center;border-bottom:3px solid #0b4a7a;padding-bottom:10px}}
    .box{{border:1px solid #000;padding:10px;margin:10px 0}}
    @media print{{ .noprint{{display:none}} }}
    button{{background:#FFD700;padding:14px;width:100%;border:none;border-radius:10px;font-weight:bold;font-size:16px}}
    </style>
    <div class='top'><h2>JIJENGE FRIENDS S.H.G</h2><h3>COMMUNITY BASED ORGANIZATION</h3><h3>LOAN APPLICATION FORM</h3><p style='text-align:right'>No: {f['form_no']} &nbsp; Date: {f['date']}</p></div>
    <p><b>Name:</b> {f['name']} &nbsp; <b>ID:</b> {f['id_no']} &nbsp; <b>Tel No:</b> {f['tel']}</p>
    <p><b>Occupation:</b> {f['occupation']} &nbsp; <b>Marriage Status:</b> {f['marriage']}</p>
    <p><b>Name of Spouse:</b> {f['spouse']} &nbsp; <b>ID:</b> {f['spouse_id']} &nbsp; <b>Tel:</b> {f['spouse_tel']}</p>
    <p><b>Spouse Occupation:</b> {f['spouse_occ']}</p>
    <p><b>Address / Village / Town:</b> {f['address']} &nbsp; <b>Nearest Building:</b> {f['building']}</p>
    <p>I hereby apply for a loan of <b>Kshs: {f['amount']}</b> &nbsp; Amount in words: {f['amount_words']}</p>
    <p><b>Purpose:</b> {f['purpose']}</p>
    <p><b>Duration (weeks):</b> {f['duration']} &nbsp; <b>Weekly interest: {f['interest']}</b> &nbsp; <b>Total to Pay: {f['total']}</b></p>
    <h3>BORROWERS COMMITMENT</h3>
    <p>I {f['name']} ID No {f['id_no']} wish to borrow the above amount and promise to pay until the money is fully paid. In-case of default, I authorize the organization to recover the money from the security items written below</p>
    <div class='box'><b>Security Items:</b><br>1. {f['sec1']}<br>2. {f['sec2']}<br>3. {f['sec3']}</div>
    <p>Borrowers signature: ____________________</p>
    <h3>GUARANTORS COMMITMENT</h3>
    <p><b>Guarantor 1:</b> {f['g1_name']} &nbsp; ID: {f['g1_id']} &nbsp; Tel: {f['g1_tel']}<br>Wish to guarantee Kshs {f['amount']}. In case borrower does not pay in full on due date, I commit to paying total amount.</p>
    <p>Guarantors Signature: ____________________</p>
    <p><b>Guarantor 2:</b> {f['g2_name']} &nbsp; ID: {f['g2_id']} &nbsp; Tel: {f['g2_tel']}<br>Wish to guarantee Kshs {f['amount']}. In case borrower does not pay in full on due date, I commit to paying total amount.</p>
    <p>Guarantors Signature: ____________________</p>
    <h3>Terms & Conditions</h3>
    <p>Jijenge Friends S.H.G is alerting you that the money advanced is an emergency or quick loan. Borrowing interest is <b>10% per week</b>. Repay in <b>7 days (One week)</b> either pay in full or keep the principal but pay the weekly interest until you pay both the principal and interest in full. Late payments will attract penalty fee of <b>2% of the Principal</b>. In your failure to pay, the organization will legally recover Principal given, interest accrued, Penalty fees, and Recovery expenses, from you the borrower and the guarantors by attaching to loan securities submitted.</p>
    <br><button class='noprint' onclick='window.print()'>🖨️ PRINT FORM</button>
    <br><br><a class='noprint' href='/'>⬅ Rudi Home</a> | <a class='noprint' href='/loan_form'>+ New Form</a>
    """
@app.route("/add_payment", methods=["GET", "POST"])
def add_payment():
    form_id = request.args.get("form_id", "")
    customer = request.args.get("customer", "")
    if request.method == "POST":
        conn = get_db(); cur = conn.cursor()
        cur.execute("INSERT INTO payments (customer, form_id, amount, date, method) VALUES (%s,%s,%s,%s,%s)",
                    (request.form["customer"], int(request.form["form_id"] or 0), int(request.form["amount"]), request.form["date"], request.form["method"]))
        conn.commit(); cur.close(); conn.close()
        return redirect("/")
    return f"""{STYLE}<div class='box'><h2>💵 ADD PAYMENT</h2>
    <form method='POST'>
    Customer: <input name='customer' value='{customer}' required><br>
    Form ID: <input name='form_id' value='{form_id}' placeholder='Form ID / No'><br>
    Amount Paid: <input name='amount' type='number' required><br>
    Method: <select name='method'><option>Cash</option><option>M-Pesa</option><option>Bank</option></select><br>
    Date: <input name='date' type='date' required><br>
    <button>SAVE PAYMENT</button>
    </form><br><a href='/'>⬅ Rudi</a></div>"""
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
