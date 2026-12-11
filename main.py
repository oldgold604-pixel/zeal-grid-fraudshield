from datetime import datetime
import os
import secrets
import sqlite3
from fastapi import FastAPI, Form, Header, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

app = FastAPI(
    title="ZEAL-GRID™ Global SaaS & FraudShield Master Engine",
    description="Unified Sovereign Monetization & API Key Fortress by Shaikh Shahbaz",
    version="8.0.0",
)

DB_NAME = "fraud_audit.db"
ADMIN_SESSION_COOKIE = "zg_master_session"
DEFAULT_MASTER_PASS = "shahbaz999"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Transactions Table (Fraud Audit Logs)
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            amount REAL,
            location TEXT,
            device TEXT,
            risk_score REAL,
            status TEXT,
            timestamp TEXT
        )
    """
    )

    # 2. API Keys Table (Subscribed Clients)
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS api_keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT,
            api_key TEXT UNIQUE,
            plan_tier TEXT,
            requests_left INTEGER,
            created_at TEXT
        )
    """
    )

    # 3. Wallet Settings Table (USD, PayPal, UPI configs)
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS wallet_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_key TEXT UNIQUE,
            setting_value TEXT
        )
    """
    )
    conn.commit()

    # Insert default wallet place-holders if not exists
    cursor.execute(
        "INSERT OR IGNORE INTO wallet_settings (setting_key, setting_value) VALUES ('usd_wallet', '0xYourUSDWalletOrStripeLink')"
    )
    cursor.execute(
        "INSERT OR IGNORE INTO wallet_settings (setting_key, setting_value) VALUES ('paypal_email', 'your-paypal@domain.com')"
    )
    cursor.execute(
        "INSERT OR IGNORE INTO wallet_settings (setting_key, setting_value) VALUES ('upi_id', 'yourbusiness@upi')"
    )
    conn.commit()
    conn.close()


init_db()


# --- AUTH & MIDDLEWARE ---
def verify_api_key(x_api_key: str = Header(None)):
    if not x_api_key:
        raise HTTPException(
            status_code=401,
            detail="Missing API Key! Pass 'x-api-key' in request headers.",
        )

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT client_name, plan_tier, requests_left FROM api_keys WHERE api_key = ?",
        (x_api_key,),
    )
    client = cursor.fetchone()

    if not client:
        conn.close()
        raise HTTPException(
            status_code=403, detail="Invalid API Key! Access Denied."
        )

    client_name, plan_tier, requests_left = client

    if requests_left <= 0:
        conn.close()
        raise HTTPException(
            status_code=429,
            detail="API Quota Exhausted! Please recharge your subscription via Admin.",
        )

    cursor.execute(
        "UPDATE api_keys SET requests_left = requests_left - 1 WHERE api_key = ?",
        (x_api_key,),
    )
    conn.commit()
    conn.close()
    return {"client_name": client_name, "plan_tier": plan_tier}


# ==========================================
# 1. B2B FRAUD CHECK API (Core Product)
# ==========================================
@app.post("/api/v1/check-fraud")
async def api_check_fraud(
    user_id: str = Form(...),
    amount: float = Form(...),
    location: str = Form(...),
    device: str = Form(...),
    x_api_key: str = Header(None),
):
    client_info = verify_api_key(x_api_key)

    risk_score = 10.0
    if amount > 5000:
        risk_score += 45.0
    elif amount > 1000:
        risk_score += 20.0
    if device == "Unknown":
        risk_score += 35.0
    if "UAE" in location or "Proxy" in location:
        risk_score += 15.0

    risk_score = min(round(risk_score, 2), 100.0)
    status = (
        "BLOCKED"
        if risk_score > 70
        else ("REVIEW" if risk_score > 40 else "APPROVED")
    )
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO transactions (user_id, amount, location, device, risk_score, status, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (user_id, amount, location, device, risk_score, status, timestamp),
    )
    conn.commit()
    conn.close()

    return {
        "status": "success",
        "client": client_info["client_name"],
        "plan": client_info["plan_tier"],
        "evaluation": {
            "user_id": user_id,
            "amount": amount,
            "risk_score": risk_score,
            "decision": status,
            "timestamp": timestamp,
        },
    }


# ==========================================
# 2. ADMIN FORTRESS & HYBRID WALLET PORTAL
# ==========================================
ADMIN_LOGIN_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ZEAL-GRID™ Master Admin Login</title>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>body { font-family: 'Inter', sans-serif; }</style>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen flex items-center justify-center p-4">
    <div class="w-full max-w-md bg-slate-900/80 backdrop-blur-xl border border-slate-800 rounded-2xl p-8 shadow-2xl">
        <div class="text-center mb-8">
            <span class="bg-indigo-500/10 text-indigo-400 text-xs font-semibold px-3 py-1 rounded-full border border-indigo-500/20">SOVEREIGN ADMIN</span>
            <h1 class="text-2xl font-bold mt-3 tracking-tight">ZEAL-GRID™ Control</h1>
            <p class="text-slate-400 text-sm mt-1">Enter Master Password to Access Global Control Room</p>
        </div>
        <form action="/admin/login" method="POST" class="space-y-5">
            <div>
                <label class="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">Master Password</label>
                <input type="password" name="password" required placeholder="••••••••••••" 
                    class="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-slate-100 focus:outline-none focus:border-indigo-500 transition">
            </div>
            <button type="submit" class="w-full bg-indigo-600 hover:bg-indigo-500 font-medium py-3 rounded-xl transition shadow-lg shadow-indigo-600/20">
                Unlock Control Room
            </button>
        </form>
    </div>
</body>
</html>
"""

ADMIN_DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ZEAL-GRID™ Master Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>body { font-family: 'Inter', sans-serif; }</style>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen p-4 md:p-8">
    <div class="max-w-5xl mx-auto space-y-8">
        
        <!-- Header -->
        <div class="flex flex-col md:flex-row justify-between items-start md:items-center bg-slate-900/60 backdrop-blur-xl border border-slate-800 rounded-2xl p-6 gap-4">
            <div>
                <div class="flex items-center gap-2">
                    <span class="w-3 h-3 bg-emerald-500 rounded-full animate-pulse"></span>
                    <span class="text-xs font-semibold text-emerald-400 tracking-wider">UNIFIED SAAS ENGINE ONLINE</span>
                </div>
                <h1 class="text-xl md:text-2xl font-bold mt-1">ZEAL-GRID™ Sovereign Control Room</h1>
                <p class="text-slate-400 text-xs md:text-sm">Manage payment wallets, incoming revenue, & client API keys.</p>
            </div>
            <a href="/admin/logout" class="bg-red-500/10 hover:bg-red-500/20 text-red-400 text-xs font-semibold px-4 py-2 rounded-xl border border-red-500/20 transition">
                Secure Logout
            </a>
        </div>

        <!-- Wallet Configuration Section -->
        <div class="bg-slate-900/60 backdrop-blur-xl border border-slate-800 rounded-2xl p-6 md:p-8">
            <h2 class="text-lg font-semibold mb-4 flex items-center gap-2">
                <span>💰</span> Hybrid Payment & Wallet Routing
            </h2>
            <form action="/admin/update-wallets" method="POST" class="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                    <label class="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">USD Wallet / Stripe Link</label>
                    <input type="text" name="usd_wallet" id="inp_usd" required 
                        class="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-slate-100 focus:outline-none focus:border-indigo-500 text-sm">
                </div>
                <div>
                    <label class="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">PayPal Email / Link</label>
                    <input type="text" name="paypal_email" id="inp_paypal" required 
                        class="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-slate-100 focus:outline-none focus:border-indigo-500 text-sm">
                </div>
                <div>
                    <label class="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">INR UPI ID / QR Handle</label>
                    <input type="text" name="upi_id" id="inp_upi" required 
                        class="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-slate-100 focus:outline-none focus:border-indigo-500 text-sm">
                </div>
                <div class="md:col-span-3 flex justify-end">
                    <button type="submit" class="bg-emerald-600 hover:bg-emerald-500 font-medium px-6 py-2.5 rounded-xl transition text-sm shadow-lg shadow-emerald-600/20">
                        Update Wallet Routing
                    </button>
                </div>
            </form>
        </div>

        <!-- Action Card: Generate Key After Payment -->
        <div class="bg-slate-900/60 backdrop-blur-xl border border-slate-800 rounded-2xl p-6 md:p-8">
            <h2 class="text-lg font-semibold mb-4 flex items-center gap-2">
                <span>⚡</span> Issue API Key (Post-Payment Verification)
            </h2>
            <form action="/admin/generate-key" method="POST" class="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                    <label class="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">Client / Store Name</label>
                    <input type="text" name="client_name" required placeholder="e.g. Dubai Electronics" 
                        class="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-slate-100 focus:outline-none focus:border-indigo-500 text-sm">
                </div>
                <div>
                    <label class="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">Subscription Tier</label>
                    <select name="plan_tier" class="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-slate-100 focus:outline-none focus:border-indigo-500 text-sm">
                        <option value="STARTER">Starter (1,000 Quota) - $15 / ₹999</option>
                        <option value="PRO">Pro (15,000 Quota) - $45 / ₹2,999</option>
                        <option value="ENTERPRISE">Enterprise (100,000 Quota) - $120 / ₹7,999</option>
                    </select>
                </div>
                <div class="flex items-end">
                    <button type="submit" class="w-full bg-indigo-600 hover:bg-indigo-500 font-medium py-3 rounded-xl transition text-sm shadow-lg shadow-indigo-600/20">
                        Generate & Dispatch Key
                    </button>
                </div>
            </form>
        </div>

        <!-- Active Clients Table -->
        <div class="bg-slate-900/60 backdrop-blur-xl border border-slate-800 rounded-2xl p-6 md:p-8">
            <h2 class="text-lg font-semibold mb-4 flex items-center gap-2">
                <span>📋</span> Active Subscribed Clients & Keys
            </h2>
            <div class="overflow-x-auto">
                <table class="w-full text-left border-collapse">
                    <thead>
                        <tr class="border-b border-slate-800 text-slate-400 text-xs uppercase tracking-wider">
                            <th class="py-3 px-4">Client Name</th>
                            <th class="py-3 px-4">Plan Tier</th>
                            <th class="py-3 px-4">API Key</th>
                            <th class="py-3 px-4">Quota Left</th>
                            <th class="py-3 px-4">Created</th>
                        </tr>
                    </thead>
                    <tbody id="client-table-body" class="divide-y divide-slate-800/50 text-sm">
                        <!-- Loaded via JS -->
                    </tbody>
                </table>
            </div>
        </div>

    </div>

    <script>
        async function loadData() {
            // Load Clients
            const res = await fetch('/admin/api/clients');
            const data = await res.json();
            const tbody = document.getElementById('client-table-body');
            tbody.innerHTML = '';
            data.clients.forEach(c => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td class="py-3 px-4 font-medium">${c[1]}</td>
                    <td class="py-3 px-4"><span class="bg-slate-800 text-indigo-400 px-2.5 py-1 rounded-lg text-xs font-semibold">${c[3]}</span></td>
                    <td class="py-3 px-4 font-mono text-xs text-slate-300">
                        <span class="bg-slate-950 px-2 py-1 rounded border border-slate-800 select-all">${c[2]}</span>
                    </td>
                    <td class="py-3 px-4 text-emerald-400 font-semibold">${c[4]}</td>
                    <td class="py-3 px-4 text-slate-500 text-xs">${c[5] || 'N/A'}</td>
                `;
                tbody.appendChild(tr);
            });

            // Load Wallets
            const wRes = await fetch('/admin/api/wallets');
            const wData = await wRes.json();
            document.getElementById('inp_usd').value = wData.usd_wallet || '';
            document.getElementById('inp_paypal').value = wData.paypal_email || '';
            document.getElementById('inp_upi').value = wData.upi_id || '';
        }
        loadData();
    </script>
</body>
</html>
"""


@app.get("/admin", response_class=HTMLResponse)
async def admin_home(request: Request):
    if request.cookies.get(ADMIN_SESSION_COOKIE) == "active":
        return HTMLResponse(ADMIN_DASHBOARD_HTML)
    return HTMLResponse(ADMIN_LOGIN_HTML)


@app.post("/admin/login")
async def admin_login(password: str = Form(...)):
    if password == DEFAULT_MASTER_PASS:
        resp = HTMLResponse(ADMIN_DASHBOARD_HTML)
        resp.set_cookie(
            key=ADMIN_SESSION_COOKIE,
            value="active",
            httponly=True,
            max_age=86400,
        )
        return resp
    raise HTTPException(status_code=403, detail="Invalid Master Password")


@app.get("/admin/logout")
async def admin_logout():
    resp = HTMLResponse(ADMIN_LOGIN_HTML)
    resp.delete_cookie(ADMIN_SESSION_COOKIE)
    return resp


@app.post("/admin/update-wallets")
async def update_wallets(
    request: Request,
    usd_wallet: str = Form(...),
    paypal_email: str = Form(...),
    upi_id: str = Form(...),
):
    if request.cookies.get(ADMIN_SESSION_COOKIE) != "active":
        raise HTTPException(status_code=403, detail="Unauthorized")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE wallet_settings SET setting_value = ? WHERE setting_key = 'usd_wallet'",
        (usd_wallet,),
    )
    cursor.execute(
        "UPDATE wallet_settings SET setting_value = ? WHERE setting_key = 'paypal_email'",
        (paypal_email,),
    )
    cursor.execute(
        "UPDATE wallet_settings SET setting_value = ? WHERE setting_key = 'upi_id'",
        (upi_id,),
    )
    conn.commit()
    conn.close()
    return HTMLResponse(ADMIN_DASHBOARD_HTML)


@app.post("/admin/generate-key")
async def admin_generate_key(
    request: Request,
    client_name: str = Form(...),
    plan_tier: str = Form(...),
):
    if request.cookies.get(ADMIN_SESSION_COOKIE) != "active":
        raise HTTPException(status_code=403, detail="Unauthorized")

    quota = (
        1000
        if plan_tier == "STARTER"
        else (15000 if plan_tier == "PRO" else 100000)
    )
    api_key = f"zg_live_{secrets.token_hex(12)}"
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO api_keys (client_name, api_key, plan_tier, requests_left, created_at) VALUES (?, ?, ?, ?, ?)",
        (client_name, api_key, plan_tier, quota, created_at),
    )
    conn.commit()
    conn.close()
    return HTMLResponse(ADMIN_DASHBOARD_HTML)


@app.get("/admin/api/clients")
async def admin_get_clients(request: Request):
    if request.cookies.get(ADMIN_SESSION_COOKIE) != "active":
        return JSONResponse({"error": "Unauthorized"}, status_code=403)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, client_name, api_key, plan_tier, requests_left, created_at FROM api_keys ORDER BY id DESC"
    )
    clients = cursor.fetchall()
    conn.close()
    return {"clients": clients}


@app.get("/admin/api/wallets")
async def admin_get_wallets(request: Request):
    if request.cookies.get(ADMIN_SESSION_COOKIE) != "active":
        return JSONResponse({"error": "Unauthorized"}, status_code=403)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT setting_key, setting_value FROM wallet_settings")
    rows = cursor.fetchall()
    conn.close()
    return {row[0]: row[1] for row in rows}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
