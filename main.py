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
import stripe
import razorpay
import os

app = FastAPI(title="ZEAL-GRID™ FraudShield", version="6.0.0-ENTERPRISE-EDITION")

# Payment Gateway Configuration
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_xxx")
razorpay_client = razorpay.Client(auth=(os.getenv("RAZORPAY_KEY_ID", "rzp_test_xxx"), os.getenv("RAZORPAY_KEY_SECRET", "xxx")))

# Sovereign Security Credentials & State
ADMIN_PASSWORD = "Shahbaz_Secure_Admin_2026!"
FAILED_ATTEMPTS = {}
BLOCKED_IPS = set()
ACTIVE_SESSIONS = set()

# Official SMTP Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "securityzealgrid@gmail.com"
SENDER_PASSWORD = "zpsb hrlo puqa ucmf"

# Payment Routes
@app.post("/create-razorpay-order")
async def create_razorpay_order(amount: float, currency: str = "INR"):
    try:
        order = razorpay_client.order.create({
            "amount": int(amount * 100),
            "currency": currency,
            "payment_capture": 1
        })
        return {"order_id": order["id"]}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/create-stripe-payment-intent")
async def create_stripe_payment_intent(amount: float, currency: str = "usd"):
    try:
        intent = stripe.PaymentIntent.create(
            amount=int(amount * 100),
            currency=currency,
            automatic_payment_methods={"enabled": True},
        )
        return {"client_secret": intent.client_secret}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Existing Functions and Routes
def _send_email_task(recipient_email: str, api_key: str, plan_name: str, expires_at: str):
    """Background thread for asynchronous enterprise onboarding dispatch"""
    try:
        msg = MIMEMultipart()
        msg['From'] = f"ZEAL-GRID Security <{SENDER_EMAIL}>"
        msg['To'] = recipient_email
        msg['Subject'] = f"🚀 ZEAL-GRID™ Enterprise Edge Shield Active [{plan_name}]"

        body = f"""
Dear Enterprise Partner,

Welcome to ZEAL-GRID™ FraudShield Edge Architecture. Your autonomous sub-10ms heuristic shield is fully operational.

--------------------------------------------------
🔑 ENTERPRISE API KEY:
{api_key}
--------------------------------------------------
📋 ASSIGNED PLAN: {plan_name}
⏳ ACTIVE UNTIL: {expires_at} UTC

🌐 CLOUD-EDGE PROXY ENDPOINT (Option 3):
POST https://zeal-grid-fraudshield-4.onrender.com/api/v1/edge-protect

⚡ NO-CODE DROP-IN FORM SNIPPET:
Visit your ZEAL-GRID Dashboard to copy your instant HTML checkout widget with built-in fraud alert modals.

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
        print(f"✅ Edge welcome mail sent to: {recipient_email}")
    except Exception as e:
        print(f"⚠️ SMTP notice (non-fatal): {e}")

def send_enterprise_email(recipient_email: str, api_key: str, plan_name: str, expires_at: str):
    t = threading.Thread(target=_send_email_task, args=(recipient_email, api_key, plan_name, expires_at))
    t.daemon = True
    t.start()

# In-Memory Databases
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
    {"id": "TRX-8831", "ip": "103.21.244.2", "score": "0.04 (SAFE)", "status": "Allowed", "time": "2 mins ago"},
    {"id": "TRX-7749", "ip": "45.154.255.89", "score": "0.91 (HIGH RISK)", "status": "Blocked", "time": "5 mins ago"}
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
        status_color = "emerald" if is_active else "rose"
        status_text = "ACTIVE KEY" if is_active else "TRIAL EXPIRED"
        
        key_vault_html = f"""
        <div id="keyVaultCard" class="mt-8 p-6 md:p-8 rounded-3xl bg-slate-900/95 border border-{status_color}-500/40 backdrop-blur-2xl shadow-2xl text-left relative overflow-hidden transition-all duration-300">
            <div class="flex flex-wrap items-center justify-between gap-3 mb-4">
                <div class="flex items-center space-x-2">
                    <span class="inline-block w-3 h-3 rounded-full bg-{status_color}-400 {'animate-ping' if is_active else ''}"></span>
                    <span class="text-xs uppercase font-extrabold tracking-widest text-{status_color}-400">{status_text}</span>
                    <span class="text-xs text-slate-500 font-medium">| {active_key_data['plan']}</span>
                </div>
                <div class="text-xs font-mono font-bold bg-black/60 px-3 py-1.5 rounded-xl border border-slate-800 text-cyan-300">
                    Expires: <span>{active_key_data['expires_at']}</span>
                </div>
            </div>

            <label class="block text-xs uppercase tracking-wider font-semibold text-slate-400 mb-2">Enterprise Edge API Token</label>
            <div class="flex items-center justify-between bg-black/90 px-4 py-3 rounded-xl border border-slate-700">
                <code id="clientApiToken" class="text-cyan-400 font-mono text-xs md:text-sm truncate select-all">{active_key_data['key']}</code>
                <button type="button" onclick="copyTokenToClipboard('{active_key_data['key']}')" class="ml-3 px-3 py-1.5 rounded-lg bg-cyan-500 hover:bg-cyan-400 text-black text-xs font-bold transition-all cursor-pointer">
                    Copy Key
                </button>
            </div>

            <div class="mt-4 flex items-center justify-between text-xs text-slate-400 pt-2 border-t border-slate-800/60">
                <span>Bound Account: <strong class="text-slate-200">{active_key_data['email']}</strong></span>
                <span class="text-emerald-400 font-medium">Protected by Cloud-Edge Proxy</span>
            </div>
        </div>
        """
    elif error:
        key_vault_html = f"""
        <div class="mt-6 p-4 rounded-2xl bg-rose-950/80 border border-rose-500/50 text-rose-300 text-left backdrop-blur-xl shadow-2xl">
            <p class="text-xs uppercase tracking-wider font-bold">⚠️ Access Notice</p>
            <p class="mt-1 text-sm">{error}</p>
        </div>
        """

    response_html = f"""
    <!DOCTYPE html>
    <html lang="en" class="dark">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>ZEAL-GRID™ FraudShield | Autonomous AI Defense System</title>
        <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;700;800&display=swap" rel="stylesheet">
        <style>
            body {{
                font-family: 'Plus Jakarta Sans', sans-serif;
            }}
            code, pre {{
                font-family: 'JetBrains Mono', monospace;
            }}
            canvas {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                z-index: -1;
                pointer-events: none;
            }}

            /* DYNAMIC FULL-SCREEN RED FIRE PERIMETER GLOW */
            #firePerimeter {{
                position: fixed;
                inset: 0;
                pointer-events: none;
                z-index: 40;
                opacity: 0;
                transition: opacity 0.25s ease-in-out;
            }}
            @keyframes firePulseAnimation {{
                0% {{
                    box-shadow: inset 0 0 70px rgba(239, 68, 68, 0.85),
                                inset 0 0 140px rgba(220, 38, 38, 0.6),
                                inset 0 0 240px rgba(185, 28, 28, 0.4);
                }}
                50% {{
                    box-shadow: inset 0 0 110px rgba(244, 63, 94, 1),
                                inset 0 0 200px rgba(234, 88, 12, 0.8),
                                inset 0 0 320px rgba(220, 38, 38, 0.55);
                }}
                100% {{
                    box-shadow: inset 0 0 70px rgba(239, 68, 68, 0.85),
                                inset 0 0 140px rgba(220, 38, 38, 0.6),
                                inset 0 0 240px rgba(185, 28, 28, 0.4);
                }}
            }}
            .fire-active {{
                opacity: 1 !important;
                animation: firePulseAnimation 0.8s infinite ease-in-out;
            }}

            .royal-badge {{
                display: inline-flex;
                align-items: center;
                gap: 10px;
                background: rgba(15, 23, 42, 0.85);
                border: 1px solid rgba(56, 189, 248, 0.4);
                padding: 8px 22px;
                border-radius: 9999px;
                box-shadow: 0 0 30px rgba(56, 189, 248, 0.25);
                backdrop-filter: blur(16px);
            }}
            .badge-beacon {{
                width: 10px;
                height: 10px;
                background: #10b981;
                border-radius: 50%;
                box-shadow: 0 0 12px #10b981;
                animation: beaconPulse 2s infinite;
            }}
            @keyframes beaconPulse {{
                0%, 100% {{ transform: scale(0.9); opacity: 0.8; }}
                50% {{ transform: scale(1.3); opacity: 1; }}
            }}
            .badge-text {{
                font-size: 11px;
                font-weight: 800;
                letter-spacing: 2.2px;
                text-transform: uppercase;
                background: linear-gradient(90deg, #38bdf8 0%, #cbd5e1 50%, #f59e0b 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }}
        </style>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen selection:bg-cyan-500 selection:text-black relative overflow-x-hidden">
        
        <canvas id="neuralCanvas"></canvas>

        <!-- FULL-SCREEN AGGRESSIVE RED FIRE PERIMETER (Triggers on hostile fraud) -->
        <div id="firePerimeter"></div>

        <!-- Custom Floating Toast -->
        <div id="toast" class="fixed bottom-6 right-6 z-50 transform translate-y-20 opacity-0 transition-all duration-300 px-5 py-3 rounded-2xl bg-slate-900 border border-cyan-500 text-cyan-300 text-xs font-bold shadow-2xl flex items-center space-x-2 pointer-events-none">
            <span class="text-base">📋</span>
            <span id="toastMsg">Action executed!</span>
        </div>

        <!-- FRAUD ALERT MODAL (Center is protected, Perimeter burns in red) -->
        <div id="fraudAlertModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/75 backdrop-blur-md hidden opacity-0 transition-all duration-300">
            <div class="max-w-md w-full mx-4 p-8 rounded-3xl bg-slate-900/98 border border-rose-500 shadow-[0_0_50px_rgba(244,63,94,0.4)] text-center relative overflow-hidden">
                <div class="absolute -top-12 -right-12 w-36 h-36 bg-rose-500/25 rounded-full blur-2xl"></div>
                <div class="w-16 h-16 rounded-2xl bg-rose-950/90 border border-rose-500/60 flex items-center justify-center text-3xl mx-auto mb-4 text-rose-400 animate-bounce">🚨</div>
                <h3 class="text-2xl font-black text-white tracking-tight">HOSTILE THREAT INTERCEPTED</h3>
                <p id="modalAlertDesc" class="text-xs text-rose-300 mt-2 leading-relaxed font-semibold">High-velocity darkweb threat intercepted at edge proxy. Transaction blocked automatically.</p>
                
                <div class="mt-6 p-4 rounded-xl bg-slate-950 border border-slate-800 text-left font-mono text-xs text-slate-300 space-y-2 shadow-inner">
                    <div class="flex justify-between">Threat Score: <span id="modalScore" class="text-rose-400 font-bold">0.96 (CRITICAL)</span></div>
                    <div class="flex justify-between">Edge Action: <span class="text-rose-400 font-bold">TERMINATED & LOGGED</span></div>
                    <div class="flex justify-between">Decision Speed: <span class="text-cyan-400 font-bold">sub-5ms</span></div>
                    <div class="flex justify-between">Defense Core: <span class="text-amber-400 font-bold">ZEAL-GRID Autonomous Engine</span></div>
                </div>

                <button type="button" onclick="closeFraudModal()" class="mt-6 w-full py-3.5 rounded-xl bg-gradient-to-r from-rose-600 to-rose-700 hover:from-rose-500 hover:to-rose-600 text-white font-black text-xs tracking-wider transition-all cursor-pointer shadow-lg shadow-rose-600/40">
                    ACKNOWLEDGE & CLEAR ALARM
                </button>
            </div>
        </div>

        <!-- Navigation Bar -->
        <nav class="border-b border-slate-800/80 bg-slate-950/85 backdrop-blur-xl sticky top-0 z-30">
            <div class="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                <div class="flex items-center space-x-3.5">
                    <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 via-teal-400 to-indigo-600 flex items-center justify-center font-black text-xl shadow-lg shadow-cyan-500/30 text-black">ZG</div>
                    <div>
                        <h1 class="text-lg font-bold tracking-tight bg-gradient-to-r from-cyan-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">ZEAL-GRID™ FraudShield</h1>
                        <p class="text-[11px] text-slate-400 font-medium">Autonomous Heuristic Payment Defense Grid</p>
                    </div>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="#simulatorSection" class="hidden sm:inline-block px-4 py-2 rounded-xl bg-cyan-950/60 border border-cyan-500/30 hover:bg-cyan-900/60 text-xs font-bold text-cyan-300 transition-all">Live Edge Simulator</a>
                    <a href="/admin/dashboard" class="px-4 py-2 rounded-xl bg-slate-900/80 border border-slate-700/60 hover:bg-slate-800 text-xs font-semibold text-cyan-400 transition-all shadow-lg shadow-cyan-500/10">Admin Portal</a>
                </div>
            </div>
        </nav>

        <!-- Sovereign Hero Section with Direct, Punchy Messaging -->
        <section class="max-w-7xl mx-auto px-6 pt-16 pb-12 text-center relative z-10">
            
            <!-- Royal Architect Badge -->
            <div class="flex justify-center mb-6">
                <div class="royal-badge cursor-default select-none">
                    <div class="badge-beacon"></div>
                    <span class="badge-text">PRINCIPAL ARCHITECT: SHAIKH SHAHBAZ</span>
                </div>
            </div>

            <!-- New Ultra-Punchy Authority Headline -->
            <h2 class="text-4xl md:text-6xl font-extrabold tracking-tight max-w-5xl mx-auto leading-tight drop-shadow-md">
                Stop Payment Fraud & Tor Carding <br class="hidden sm:inline">
                <span class="bg-gradient-to-r from-cyan-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">Before It Hits Your Bank</span>.
            </h2>
            <p class="mt-5 text-slate-300 text-base md:text-lg max-w-2xl mx-auto font-normal leading-relaxed">
                Autonomous AI shield engineered to detect high-velocity stolen cards and bot attacks in <span class="text-cyan-400 font-bold">sub-5ms</span>. Zero chargebacks. Zero customer friction.
            </p>

            <!-- Key Access Card -->
            <div id="consoleSection" class="mt-10 max-w-2xl mx-auto p-8 rounded-3xl bg-slate-900/85 border border-slate-800/90 shadow-2xl relative overflow-hidden backdrop-blur-2xl">
                <div class="text-left mb-4">
                    <h3 class="font-bold text-sm tracking-wide text-slate-100 flex items-center space-x-2">
                        <span class="text-cyan-400">⚡</span>
                        <span>Enterprise Starter Key & Edge Console</span>
                    </h3>
                    <p class="text-xs text-slate-400 mt-1">Enter your work email to generate an instant sandbox API token.</p>
                </div>

                <form action="/access-key" method="POST" class="flex flex-col sm:flex-row gap-3">
                    <input type="email" name="email" required placeholder="architect@company.com" class="flex-1 bg-slate-950/90 border border-slate-700/80 rounded-xl px-4 py-3 text-sm text-slate-200 focus:outline-none focus:border-cyan-500">
                    <button type="submit" class="px-6 py-3 rounded-xl bg-gradient-to-r from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 text-black font-extrabold text-sm transition-all shadow-xl shadow-cyan-500/30 cursor-pointer">
                        Access Key Vault
                    </button>
                </form>

                {key_vault_html}
            </div>
        </section>

        <!-- LIVE INTERACTIVE EDGE SIMULATOR -->
        <section id="simulatorSection" class="max-w-4xl mx-auto px-6 py-12 relative z-10">
            <div class="p-8 md:p-10 rounded-3xl bg-slate-900/90 border border-slate-800 shadow-2xl backdrop-blur-2xl">
                <div class="flex flex-wrap items-center justify-between gap-4 mb-8 pb-6 border-b border-slate-800">
                    <div>
                        <div class="flex items-center space-x-2">
                            <span class="px-2.5 py-0.5 rounded-full text-xs font-extrabold bg-cyan-950 border border-cyan-500/40 text-cyan-400 uppercase tracking-widest">Edge Proxy Sandbox</span>
                            <span class="text-xs text-slate-500">Live Acoustic & Visual Lab</span>
                        </div>
                        <h3 class="text-2xl font-black text-white mt-1">Live Interception Sandbox</h3>
                        <p class="text-xs text-slate-400">Test legitimate checkout pass-through vs how a darkweb attack triggers the full-screen alarm.</p>
                    </div>
                    <div class="bg-black/60 px-4 py-2 rounded-2xl border border-slate-800 flex items-center space-x-3">
                        <span class="text-xs text-slate-400">Active Test Key:</span>
                        <code id="activeKeyInSim" class="text-xs font-mono text-cyan-400 font-bold">{active_key_string}</code>
                    </div>
                </div>

                <!-- Action Triggers -->
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
                    <!-- Scenario 1: Safe Customer -->
                    <div class="p-5 rounded-2xl bg-emerald-950/20 border border-emerald-500/30 hover:border-emerald-500/60 transition-all flex flex-col justify-between">
                        <div>
                            <div class="flex items-center justify-between mb-2">
                                <span class="text-xs font-bold text-emerald-400 flex items-center space-x-1.5">
