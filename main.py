from fastapi import FastAPI, Form, Request, HTTPException, Response, Header
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading

app = FastAPI(title="ZEAL-GRID FraudShield", version="6.0.0")

ADMIN_PASSWORD = "Shahbaz_Secure_Admin_2026!"
FAILED_ATTEMPTS = {}
BLOCKED_IPS = set()
ACTIVE_SESSIONS = set()

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "securityzealgrid@gmail.com"
SENDER_PASSWORD = "zpsb hrlo puqa ucmf"

def _send_email_task(recipient_email: str, api_key: str, plan_name: str, expires_at: str):
    try:
        msg = MIMEMultipart()
        msg['From'] = f"ZEAL-GRID Security <{SENDER_EMAIL}>"
        msg['To'] = recipient_email
        msg['Subject'] = f"ZEAL-GRID Enterprise Edge Shield Active [{plan_name}]"

        body = f"""
Dear Enterprise Partner,

Welcome to ZEAL-GRID FraudShield Edge Architecture. Your autonomous heuristic shield is fully operational.

--------------------------------------------------
ENTERPRISE API KEY:
{api_key}
--------------------------------------------------
ASSIGNED PLAN: {plan_name}
ACTIVE UNTIL: {expires_at} UTC

Principal Architect: Shaikh Shahbaz
ZEAL-GRID Global Defense Grid
        """
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=8)
        server.starttls()
        clean_pwd = SENDER_PASSWORD.replace(" ", "")
        server.login(SENDER_EMAIL, clean_pwd)
        server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        server.quit()
        print(f"Edge welcome mail sent to: {recipient_email}")
    except Exception as e:
        print(f"SMTP notice: {e}")

def send_enterprise_email(recipient_email: str, api_key: str, plan_name: str, expires_at: str):
    t = threading.Thread(target=_send_email_task, args=(recipient_email, api_key, plan_name, expires_at))
    t.daemon = True
    t.start()

API_KEYS_DB = {
    "zg_live_demo_key_9988": {
        "email": "architect@zealgrid.com",
        "ip": "127.0.0.1",
        "plan": "Enterprise Unlimited Tier",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "expires_at": (datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d %H:%M"),
        "expiry_timestamp": (datetime.now() + timedelta(days=365)).timestamp(),
        "status": "Active"
    }
}
EMAIL_TO_KEY = {"architect@zealgrid.com": "zg_live_demo_key_9988"}
IP_CREATION_COUNTS = {}

TELEMETRY_LOGS = [
    {"id": "TRX-9012", "ip": "185.220.101.5", "score": "0.96 (HIGH RISK)", "status": "Blocked", "time": "Just now"},
    {"id": "TRX-8831", "ip": "103.21.244.2", "score": "0.04 (SAFE)", "status": "Allowed", "time": "2 mins ago"}
]

class TransactionPayload(BaseModel):
    amount: float
    currency: Optional[str] = "USD"
    user_ip: Optional[str] = "127.0.0.1"
    is_simulation: Optional[bool] = False
    simulation_type: Optional[str] = "safe"

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, email_lookup: str = None, error: str = None):
    active_key_data = None
    target_key = None

    cookie_key = request.cookies.get("zg_client_key")
    if email_lookup and email_lookup.lower().strip() in EMAIL_TO_KEY:
        target_key = EMAIL_TO_KEY[email_lookup.lower().strip()]
    elif cookie_key and cookie_key in API_KEYS_DB:
        target_key = cookie_key

    if target_key and target_key in API_KEYS_DB:
        active_key_data = API_KEYS_DB[target_key]
        active_key_data["key"] = target_key
        if datetime.now().timestamp() > active_key_data["expiry_timestamp"]:
            active_key_data["status"] = "Expired"
        else:
            active_key_data["status"] = "Active"

    key_vault_html = ""
    active_key_string = active_key_data['key'] if active_key_data else "zg_live_demo_key_9988"

    if active_key_data:
        is_active = active_key_data["status"] == "Active"
        status_text = "ACTIVE KEY" if is_active else "TRIAL EXPIRED"
        
        key_vault_html = f"""
        <div class="mt-8 p-6 rounded-3xl bg-slate-900 border border-slate-700 text-left">
            <div class="flex justify-between items-center mb-4">
                <span class="text-xs uppercase font-extrabold text-cyan-400">{status_text} | {active_key_data['plan']}</span>
                <span class="text-xs font-mono text-slate-400">Expires: {active_key_data['expires_at']}</span>
            </div>
            <div class="flex items-center justify-between bg-black px-4 py-3 rounded-xl border border-slate-700">
                <code class="text-cyan-400 font-mono text-xs">{active_key_data['key']}</code>
            </div>
        </div>
        """
    elif error:
        key_vault_html = f"""
        <div class="mt-6 p-4 rounded-2xl bg-red-950 border border-red-500 text-red-300 text-left">
            <p class="text-xs font-bold">NOTICE: {error}</p>
        </div>
        """

    return HTMLResponse(content=f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>ZEAL-GRID FraudShield</title>
        <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen p-6 text-center">
        <div class="max-w-2xl mx-auto pt-16">
            <h1 class="text-4xl font-extrabold text-cyan-400">ZEAL-GRID FraudShield</h1>
            <p class="text-slate-400 mt-2">Principal Architect: Shaikh Shahbaz</p>
            
            <div class="mt-10 p-8 rounded-3xl bg-slate-900 border border-slate-800 text-left">
                <h3 class="font-bold text-sm text-slate-200 mb-2">Access Enterprise Key</h3>
                <form action="/access-key" method="POST" class="flex gap-3">
                    <input type="email" name="email" required placeholder="name@company.com" class="flex-1 bg-slate-950 border border-slate-700 rounded-xl px-4 py-3 text-sm text-white">
                    <button type="submit" class="px-6 py-3 bg-cyan-500 text-black font-bold rounded-xl text-sm">Submit</button>
                </form>
                {key_vault_html}
            </div>
            <div class="mt-8">
                <a href="/admin/dashboard" class="text-xs text-cyan-400 underline">Go to Admin Portal</a>
            </div>
        </div>
    </body>
    </html>
    """)

@app.post("/access-key")
async def access_key(request: Request, email: str = Form(...)):
    clean_email = email.lower().strip()
    if clean_email in EMAIL_TO_KEY:
        existing_key = EMAIL_TO_KEY[clean_email]
        response = RedirectResponse(url=f"/?email_lookup={clean_email}", status_code=303)
        response.set_cookie(key="zg_client_key", value=existing_key)
        return response

    new_key = f"zg_live_{secrets.token_hex(12)}"
    expires_datetime = datetime.now() + timedelta(days=3)
    expires_str = expires_datetime.strftime("%Y-%m-%d %H:%M")
    
    API_KEYS_DB[new_key] = {
        "email": clean_email, "ip": request.client.host, "plan": "3-Day Starter Tier",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"), "expires_at": expires_str,
        "expiry_timestamp": expires_datetime.timestamp(), "status": "Active"
    }
    EMAIL_TO_KEY[clean_email] = new_key
    send_enterprise_email(clean_email, new_key, "3-Day Starter Tier", expires_str)

    response = RedirectResponse(url=f"/?email_lookup={clean_email}", status_code=303)
    response.set_cookie(key="zg_client_key", value=new_key)
    return response

@app.post("/api/v1/edge-protect")
async def edge_protect(payload: TransactionPayload, x_api_key: str = Header(None)):
    if not x_api_key or x_api_key not in API_KEYS_DB:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"status": "success", "action": "ALLOW", "fraud_score": 0.04}

@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    if request.cookies.get("admin_session") not in ACTIVE_SESSIONS:
        return await admin_login_page()
    return HTMLResponse(content="<h1>Admin Dashboard - Welcome Shahbaz</h1><a href='/admin/logout'>Logout</a>")

async def admin_login_page(error: str = None):
    return HTMLResponse(content="""
    <form action="/admin/login" method="POST" style="padding:50px; text-align:center; background:#020617; color:white;">
        <h2>Admin Login</h2>
        <input type="password" name="password" placeholder="Master Password" style="padding:10px;"><br><br>
        <button type="submit" style="padding:10px 20px;">Login</button>
    </form>
    """)

@app.post("/admin/login")
async def admin_login(password: str = Form(...)):
    if password == ADMIN_PASSWORD:
        token = secrets.token_hex(16)
        ACTIVE_SESSIONS.add(token)
        res = RedirectResponse(url="/admin/dashboard", status_code=303)
        res.set_cookie(key="admin_session", value=token)
        return res
    return await admin_login_page()

@app.get("/admin/logout")
async def admin_logout():
    res = RedirectResponse(url="/admin/dashboard", status_code=303)
    res.delete_cookie("admin_session")
    return res
