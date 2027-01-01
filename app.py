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
input{width:100%;padding:12px;margin:5px 0;border-radius:8px;border:1px solid #ccc;box-sizing:border-box}
button{background:#0b6e4f;color:#fff;padding:14px;width:100%;border:none;border-radius:10px;font-weight:bold}
.box{background:#fff;padding:15px;border-radius:12px;max-width:700px;margin:15px auto}
</style>
"""

@app.route("/")
def home():
    conn = get_db(); cur = conn.cursor()
    cur.execute("SELECT * FROM customers ORDER BY id DESC"); customers = cur.fetchall()
    cur.execute("SELECT * FROM loans ORDER BY id DESC"); loans = cur.fetchall()
    cur.close(); conn.close()
    cust_html = "".join([f"<p>{c['name']} - {c['id_no']} - {c['tel']}</p>" for c in customers]) or "<p>Hakuna customer bado</p>"
    loan_html = "".join([f"<p>{l['customer']} - Ksh {l['amount']} - Total {l['total']} - {l['date']} - {l['status']}</p>" for l in loans]) or "<p>Hakuna loan bado</p>"
    return f"""
    {STYLE}
    <div class='top'><h2>JIJENGE FRIENDS S.H.G</h2><p>LENDING SYSTEM</p></div>
    <div class='card'><h3>Customers</h3>{cust_html}</div>
    <div class='card'><h3>Loans</h3>{loan_html}</div>
    <div style='padding:0 15px'>
    <a class='btn' href='/add_customer'>+ ADD CUSTOMER</a>
    <a class='btn' href='/add_loan'>+ ADD LOAN</a>
    <a class='btn2' href='/loan_form'>📝 LOAN APPLICATION FORM</a>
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
        weekly_interest = int(amount * 0.10)
        total_due = amount + weekly_interest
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
        <div class='top'><h2>JIJENGE FRIENDS S.H.G</h2><h3>COMMUNITY BASED ORGANIZATION</h3><h3>LOAN APPLICATION FORM</h3><p style='text-align:right'>No: {f.get("form_no")} &nbsp; Date: {f.get("date")}</p></div>
        <p><b>Name:</b> {f.get("name")} &nbsp; <b>ID:</b> {f.get("id_no")} &nbsp; <b>Tel No:</b> {f.get("tel")}</p>
        <p><b>Occupation:</b> {f.get("occupation")} &nbsp; <b>Marriage Status:</b> {f.get("marriage")}</p>
        <p><b>Name of Spouse:</b> {f.get("spouse")} &nbsp; <b>ID:</b> {f.get("spouse_id")} &nbsp; <b>Tel:</b> {f.get("spouse_tel")}</p>
        <p><b>Spouse Occupation:</b> {f.get("spouse_occ")}</p>
        <p><b>Address / Village / Town:</b> {f.get("address")} &nbsp; <b>Nearest Building:</b> {f.get("building")}</p>
        <p>I hereby apply for a loan of <b>Kshs: {amount}</b> &nbsp; Amount in words: {f.get("amount_words")}</p>
        <p><b>Purpose:</b> {f.get("purpose")}</p>
        <p><b>Duration (weeks):</b> {f.get("duration")} &nbsp; <b>Weekly interest: {weekly_interest}</b> &nbsp; <b>Total to Pay: {total_due}</b></p>
        <h3>BORROWERS COMMITMENT</h3>
        <p>I {f.get("name")} ID No {f.get("id_no")} wish to borrow the above amount and promise to pay until the money is fully paid. In-case of default, I authorize the organization to recover the money from the security items written below</p>
        <div class='box'><b>Security Items:</b><br>1. {f.get("sec1")}<br>2. {f.get("sec2")}<br>3. {f.get("sec3")}</div>
        <p>Borrowers signature: ____________________</p>
        <h3>GUARANTORS COMMITMENT</h3>
        <p><b>Guarantor 1:</b> {f.get("g1_name")} &nbsp; ID: {f.get("g1_id")} &nbsp; Tel: {f.get("g1_tel")}<br>Wish to guarantee Kshs {amount}. In case borrower does not pay in full on due date, I commit to paying total amount.</p>
        <p>Guarantors Signature: ____________________</p>
        <p><b>Guarantor 2:</b> {f.get("g2_name")} &nbsp; ID: {f.get("g2_id")} &nbsp; Tel: {f.get("g2_tel")}<br>Wish to guarantee Kshs {amount}. In case borrower does not pay in full on due date, I commit to paying total amount.</p>
        <p>Guarantors Signature: ____________________</p>
        <h3>Terms & Conditions</h3>
        <p>Jijenge Friends S.H.G is alerting you that the money advanced is an emergency or quick loan. Borrowing interest is <b>10% per week</b>. Repay in <b>7 days (One week)</b> either pay in full or keep the principal but pay the weekly interest until you pay both the principal and interest in full. Late payments will attract penalty fee of <b>2% of the Principal</b>. In your failure to pay, the organization will legally recover Principal given, interest accrued, Penalty fees, and Recovery expenses, from you the borrower and the guarantors by attaching to loan securities submitted.</p>
        <br><button class='noprint' onclick='window.print()'>🖨️ PRINT FORM</button>
        <br><br><a class='noprint' href='/'>⬅ Rudi Home</a> | <a class='noprint' href='/loan_form'>+ New Form</a>
        """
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
    <br><button>GENERATE FORM →</button>
    </form><br><a href='/'>⬅ Rudi</a></div>
    """

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
