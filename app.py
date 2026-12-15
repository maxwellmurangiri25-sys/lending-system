from flask import Flask, request, redirect, session, render_template_string
import json, os

app = Flask(__name__)
app.secret_key = "siri123"

DATABASE_URL = os.environ.get("DATABASE_URL")

def get_conn():
    if DATABASE_URL:
        import psycopg2
        return psycopg2.connect(DATABASE_URL)
    return None

def load_data():
    conn = get_conn()
    if conn:
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS store (id INT PRIMARY KEY, data JSONB)")
        cur.execute("SELECT data FROM store WHERE id=1")
        row = cur.fetchone()
        conn.commit(); cur.close(); conn.close()
        if row:
            d = row[0]
            return d.get("customers", []), d.get("loans", [])
        return [], []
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
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS store (id INT PRIMARY KEY, data JSONB)")
        cur.execute("INSERT INTO store (id, data) VALUES (1, %s) ON CONFLICT (id) DO UPDATE SET data=EXCLUDED.data", [json.dumps(data)])
        conn.commit(); cur.close(); conn.close()
        return
    with open("data.json", "w") as f:
        json.dump(data, f)

customers, loans = load_data()
