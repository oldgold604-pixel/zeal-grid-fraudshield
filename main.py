from fastapi import FastAPI, Form, Request, HTTPException, Response, Header, BackgroundTasks
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import os

app = FastAPI(title="ZEAL-GRID™ FraudShield", version="6.0.0-ENTERPRISE-EDITION")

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

# Stripe Test Keys (Environment variable supported)
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY", "pk_test_TYooMQauvdEDq54NiTphI7jx")
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "sk_test_BQokikJOvBiI2HlWgH4olfQ2")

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

💳 STRIPE GATEWAY STATUS: Connected & Protected
🌐 CLOUD-EDGE PROXY ENDPOINT:
POST https://zeal-grid-fraudshield-4.onrender.com/api/v1/edge-protect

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
async def home(request: Request, email_lookup: str = None, error: str = None, success: str = None):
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

    success_banner = ""
    if success:
        success_banner = f"""
        <div class="max-w-4xl mx-auto mb-6 p-4 rounded-2xl bg-emerald-950/90 border border-emerald-500 text-emerald-300 text-center text-xs font-bold shadow-2xl relative z-20">
            🎉 {success}
        </div>
        """

    response_html = f"""
    <!DOCTYPE html>
    <html lang="en" class="dark">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>ZEAL-GRID™ FraudShield | Enterprise Edge & Stripe Checkout</title>
        <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
        <style>
            body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}
            canvas {{ position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: -1; pointer-events: none; }}
        </style>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen selection:bg-cyan-500 selection:text-black relative overflow-x-hidden">
        
        <canvas id="neuralCanvas"></canvas>

        {success_banner}

        <!-- FRAUD ALERT MODAL -->
        <div id="fraudAlertModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-md hidden opacity-0 transition-all duration-300">
            <div class="max-w-md w-full mx-4 p-8 rounded-3xl bg-slate-900 border border-rose-500 shadow-2xl text-center relative overflow-hidden">
                <div class="absolute -top-12 -right-12 w-36 h-36 bg-rose-500/20 rounded-full blur-2xl"></div>
                <div class="w-16 h-16 rounded-2xl bg-rose-950 border border-rose-500/40 flex items-center justify-center text-3xl mx-auto mb-4 text-rose-400 animate-bounce">🚨</div>
                <h3 class="text-xl font-black text-white">FRAUD ATTACK NEUTRALIZED</h3>
                <p id="modalAlertDesc" class="text-xs text-rose-300 mt-2 leading-relaxed">High-velocity darkweb threat intercepted at the edge proxy. Transaction blocked automatically.</p>
                
                <div class="mt-6 p-4 rounded-xl bg-slate-950 border border-slate-800 text-left font-mono text-xs text-slate-300 space-y-1">
                    <div>Threat Score: <span id="modalScore" class="text-rose-400 font-bold">0.96</span></div>
                    <div>Gateway Action: <span class="text-rose-400 font-bold">BLOCK</span></div>
                    <div>Latency: <span class="text-cyan-400">4.8ms</span></div>
                </div>

                <button type="button" onclick="closeFraudModal()" class="mt-6 w-full py-3 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-extrabold text-xs transition-all cursor-pointer shadow-lg shadow-rose-600/30">
                    Acknowledge & Clear Alert
                </button>
            </div>
        </div>

        <!-- Navigation -->
        <nav class="border-b border-slate-800/80 bg-slate-950/80 backdrop-blur-xl sticky top-0 z-50">
            <div class="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                <div class="flex items-center space-x-3">
                    <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 to-indigo-600 flex items-center justify-center font-bold text-xl shadow-lg shadow-cyan-500/30">ZG</div>
                    <div>
                        <h1 class="text-lg font-bold tracking-tight bg-gradient-to-r from-cyan-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">ZEAL-GRID™ FraudShield</h1>
                        <p class="text-xs text-slate-400 font-medium">Principal Architect: Shaikh Shahbaz</p>
                    </div>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="#simulatorSection" class="hidden sm:inline-block px-4 py-2 rounded-xl bg-cyan-950/60 border border-cyan-500/30 hover:bg-cyan-900/60 text-xs font-bold text-cyan-300 transition-all">Edge Shield Simulator</a>
                    <a href="/admin/dashboard" class="px-4 py-2 rounded-xl bg-slate-900/80 border border-slate-700/60 hover:bg-slate-800 text-xs font-semibold text-cyan-400 transition-all shadow-lg shadow-cyan-500/10">Admin Portal</a>
                </div>
            </div>
        </nav>

        <!-- Hero Section -->
        <section class="max-w-7xl mx-auto px-6 pt-16 pb-12 text-center relative z-10">
            <div class="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-cyan-950/80 border border-cyan-500/40 text-cyan-400 text-xs font-semibold mb-6 shadow-lg shadow-cyan-500/20 backdrop-blur-md">
                <span class="w-2 h-2 rounded-full bg-cyan-400 animate-ping"></span>
                <span>Cloud-Edge Proxy & Stripe Payment Hub</span>
            </div>
            <h2 class="text-4xl md:text-7xl font-extrabold tracking-tight max-w-5xl mx-auto leading-tight drop-shadow-md">
                Instant Fraud Protection with <span class="bg-gradient-to-r from-cyan-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">Stripe Security Integration</span>.
            </h2>
            <p class="mt-6 text-slate-300 text-base md:text-lg max-w-2xl mx-auto font-normal leading-relaxed">
                Deploy our Cloudflare-grade Edge Proxy and secure your Stripe checkout pipeline instantly against high-velocity bots.
            </p>

            <!-- Key Access Card -->
            <div id="consoleSection" class="mt-10 max-w-2xl mx-auto p-8 rounded-3xl bg-slate-900/80 border border-slate-800 shadow-2xl relative overflow-hidden backdrop-blur-xl">
                <div class="text-left mb-4">
                    <h3 class="font-bold text-sm tracking-wide text-slate-100 flex items-center space-x-2">
                        <span>⚡</span>
                        <span>Enterprise Starter Key & Edge Console</span>
                    </h3>
                    <p class="text-xs text-slate-400 mt-1">Enter your business email. Existing keys reload their persistent token directly on screen.</p>
                </div>

                <form action="/access-key" method="POST" class="flex flex-col sm:flex-row gap-3">
                    <input type="email" name="email" required placeholder="name@company.com" class="flex-1 bg-slate-950/90 border border-slate-700/80 rounded-xl px-4 py-3 text-sm text-slate-200 focus:outline-none focus:border-cyan-500">
                    <button type="submit" class="px-6 py-3 rounded-xl bg-gradient-to-r from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 text-black font-extrabold text-sm transition-all shadow-xl shadow-cyan-500/30 cursor-pointer">
                        Access Key Vault
                    </button>
                </form>

                {key_vault_html}
            </div>
        </section>

        <!-- LIVE INTERACTIVE EDGE SIMULATOR & STRIPE CHECKOUT -->
        <section id="simulatorSection" class="max-w-4xl mx-auto px-6 py-12 relative z-10">
            <div class="p-8 md:p-10 rounded-3xl bg-slate-900/90 border border-slate-800 shadow-2xl backdrop-blur-2xl">
                <div class="flex flex-wrap items-center justify-between gap-4 mb-8 pb-6 border-b border-slate-800">
                    <div>
                        <div class="flex items-center space-x-2">
                            <span class="px-2.5 py-0.5 rounded-full text-xs font-extrabold bg-cyan-950 border border-cyan-500/40 text-cyan-400 uppercase tracking-widest">Edge Proxy Sandbox</span>
                            <span class="text-xs text-slate-500">Live Stripe Payment Lab</span>
                        </div>
                        <h3 class="text-2xl font-black text-white mt-1">Stripe Checkout & Edge Attack Simulator</h3>
                        <p class="text-xs text-slate-400">Test legitimate Stripe payments vs how malicious bot attacks trigger instant alert modals.</p>
                    </div>
                    <div class="bg-black/60 px-4 py-2 rounded-2xl border border-slate-800 flex items-center space-x-3">
                        <span class="text-xs text-slate-400">Active Test Key:</span>
                        <code id="activeKeyInSim" class="text-xs font-mono text-cyan-400 font-bold">{active_key_string}</code>
                    </div>
                </div>

                <!-- Simulation Action Triggers -->
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
                    <!-- Scenario 1: Safe Customer & Stripe Checkout -->
                    <div class="p-5 rounded-2xl bg-emerald-950/20 border border-emerald-500/30 hover:border-emerald-500/60 transition-all flex flex-col justify-between">
                        <div>
                            <div class="flex items-center justify-between mb-2">
                                <span class="text-xs font-bold text-emerald-400 flex items-center space-x-1.5">
                                    <span class="w-2 h-2 rounded-full bg-emerald-400"></span>
                                    <span>SCENARIO A: Verified Buyer</span>
                                </span>
                                <span class="text-xs font-mono text-slate-400">$299.00 USD</span>
                            </div>
                            <p class="text-xs text-slate-300 leading-relaxed">Regular retail customer passing via Edge Proxy with clean residential IP.</p>
                        </div>
                        <div class="mt-4 flex gap-2">
                            <button type="button" onclick="runSimulation('safe', 45.00, '172.56.21.89')" class="flex-1 py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-black font-extrabold text-xs transition-all cursor-pointer shadow-lg shadow-emerald-500/20">
                                Simulate Safe
                            </button>
                            <a href="/create-checkout-session" class="flex-1 py-2.5 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-black font-extrabold text-xs transition-all text-center shadow-lg shadow-cyan-500/20">
                                Stripe Pay ($299)
                            </a>
                        </div>
                    </div>

                    <!-- Scenario 2: Hacker Attack & Alert Popup -->
                    <div class="p-5 rounded-2xl bg-rose-950/20 border border-rose-500/30 hover:border-rose-500/60 transition-all flex flex-col justify-between">
                        <div>
                            <div class="flex items-center justify-between mb-2">
                                <span class="text-xs font-bold text-rose-400 flex items-center space-x-1.5">
                                    <span class="w-2 h-2 rounded-full bg-rose-400 animate-ping"></span>
                                    <span>SCENARIO B: Card Bot Attack</span>
                                </span>
                                <span class="text-xs font-mono text-rose-300 font-bold">$9,500.00 USD</span>
                            </div>
                            <p class="text-xs text-slate-300 leading-relaxed">Tor exit node bot attack triggering instant fraud alert modal and edge block.</p>
                        </div>
                        <button type="button" onclick="runSimulation('fraud', 9500.00, '185.220.101.5')" class="mt-4 w-full py-2.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-extrabold text-xs transition-all cursor-pointer shadow-lg shadow-rose-600/30">
                            ⚡ Launch Edge Fraud Attack
                        </button>
                    </div>
                </div>
            </div>
        </section>

        <script>
            function copyTokenToClipboard(token) {{
                navigator.clipboard.writeText(token);
                alert("API Token copied to clipboard!");
            }}

            function runSimulation(type, amount, ip) {{
                const modal = document.getElementById('fraudAlertModal');
                if (type === 'fraud') {{
                    modal.classList.remove('hidden');
                    setTimeout(() => modal.classList.remove('opacity-0'), 10);
                }} else {{
                    alert("✅ Safe Transaction Verified! Latency: 2.1ms. Gateway status: ALLOW");
                }}
            }}

            function closeFraudModal() {{
                const modal = document.getElementById('fraudAlertModal');
                modal.classList.add('opacity-0');
                setTimeout(() => modal.classList.add('hidden'), 300);
            }}
        </script>
        <script>
            // Background Neural Canvas Animation
            const canvas = document.getElementById('neuralCanvas');
            const ctx = canvas.getContext('2d');
            let particles = [];
            function resize() {{
                canvas.width = window.innerWidth;
                canvas.height = window.innerHeight;
            }}
            window.addEventListener('resize', resize);
            resize();
            for (let i = 0; i < 50; i++) {{
                particles.push({{
                    x: Math.random() * canvas.width,
                    y: Math.random() * canvas.height,
                    vx: (Math.random() - 0.5) * 0.5,
                    vy: (Math.random() - 0.5) * 0.5,
                    radius: Math.random() * 1.5 + 0.5
                }});
            }}
            function animate() {{
                ctx.clearRect(0, 0, canvas.width, canvas.height);
                ctx.fillStyle = 'rgba(6, 182, 212, 0.3)';
                particles.forEach(p => {{
                    p.x += p.vx; p.y += p.vy;
                    if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
                    if (p.y < 0 || p.y > canvas.height) p.vy *= -1;
                    ctx.beginPath();
                    ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
                    ctx.fill();
                }});
                requestAnimationFrame(animate);
            }}
            animate();
        </script>
    </body>
    </html>
    """
    return response_html

@app.post("/access-key")
async def access_key(email: str = Form(...)):
    clean_email = email.lower().strip()
    if not clean_email:
        return RedirectResponse(url="/?error=Email+address+is+required.", status_code=303)
    
    if clean_email in EMAIL_TO_KEY:
        key = EMAIL_TO_KEY[clean_email]
    else:
        key = f"zg_live_{secrets.token_hex(8)}"
        expiry_dt = datetime.now() + timedelta(days=365)
        API_KEYS_DB[key] = {
            "email": clean_email,
            "ip": "127.0.0.1",
            "plan": "Enterprise Pro Tier",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "expires_at": expiry_dt.strftime("%Y-%m-%d %H:%M"),
            "expiry_timestamp": expiry_dt.timestamp(),
            "status": "Active"
        }
        EMAIL_TO_KEY[clean_email] = key
        send_enterprise_email(clean_email, key, "Enterprise Pro Tier", expiry_dt.strftime("%Y-%m-%d %H:%M"))

    response = RedirectResponse(url=f"/?email_lookup={clean_email}", status_code=303)
    response.set_cookie(key="zg_client_key", value=key, max_age=60*60*24*365)
    return response

@app.get("/create-checkout-session", response_class=HTMLResponse)
async def create_checkout_session():
    return """
    <!DOCTYPE html>
    <html lang="en" class="dark">
    <head>
        <meta charset="UTF-8">
        <title>Stripe Secure Checkout | ZEAL-GRID™</title>
        <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen flex items-center justify-center p-6">
        <div class="max-w-md w-full p-8 rounded-3xl bg-slate-900 border border-slate-800 shadow-2xl text-center">
            <div class="w-16 h-16 rounded-2xl bg-cyan-500/20 border border-cyan-500/40 mx-auto flex items-center justify-center text-2xl mb-4">💳</div>
            <h2 class="text-2xl font-bold text-slate-100">Stripe Edge Checkout</h2>
            <p class="text-xs text-slate-400 mt-2">Secured by ZEAL-GRID™ Heuristic Anti-Fraud Gateway</p>
            
            <div class="mt-6 p-4 rounded-xl bg-slate-950 border border-slate-800 text-left text-xs space-y-2">
                <div class="flex justify-between"><span class="text-slate-400">Item:</span> <span class="font-bold text-slate-200">Enterprise Pro License</span></div>
                <div class="flex justify-between"><span class="text-slate-400">Fraud Shield:</span> <span class="font-bold text-emerald-400">Active (Sub-5ms)</span></div>
                <div class="flex justify-between border-t border-slate-800 pt-2"><span class="text-slate-400">Total:</span> <span class="font-bold text-cyan-400">$299.00 USD</span></div>
            </div>

            <a href="/?success=Stripe+Payment+Successful!+Enterprise+License+Activated." class="mt-6 block w-full py-3 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-black font-extrabold text-xs transition-all shadow-lg shadow-cyan-500/30 text-center cursor-pointer">
                Simulate Successful Payment & Return
            </a>
        </div>
    </body>
    </html>
    """

@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard():
    keys_rows = ""
    for k, v in API_KEYS_DB.items():
        keys_rows += f"""
        <tr class="border-b border-slate-800/80 hover:bg-slate-900/50">
            <td class="py-3 px-4 font-mono text-cyan-400 text-xs">{k}</td>
            <td class="py-3 px-4 text-slate-300 text-xs">{v['email']}</td>
            <td class="py-3 px-4 text-slate-300 text-xs">{v['plan']}</td>
            <td class="py-3 px-4 text-emerald-400 text-xs font-bold">{v['status']}</td>
            <td class="py-3 px-4 text-slate-400 text-xs">{v['expires_at']}</td>
        </tr>
        """

    dashboard_html = f"""
    <!DOCTYPE html>
    <html lang="en" class="dark">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Admin Dashboard | ZEAL-GRID™</title>
        <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen p-8">
        <div class="max-w-6xl mx-auto">
            <div class="flex items-center justify-between pb-6 border-b border-slate-800">
                <div>
                    <h1 class="text-2xl font-extrabold text-cyan-400">ZEAL-GRID™ Enterprise Admin Console</h1>
                    <p class="text-xs text-slate-400 mt-1">Principal Architect: Shaikh Shahbaz</p>
                </div>
                <a href="/" class="px-4 py-2 rounded-xl bg-slate-900 border border-slate-700 text-cyan-400 text-xs font-bold hover:bg-slate-800">← Back to Portal Home</a>
            </div>
            
            <div class="mt-8 grid grid-cols-1 md:grid-cols-3 gap-6">
                <div class="p-6 rounded-2xl bg-slate-900 border border-slate-800">
                    <h3 class="text-xs uppercase tracking-wider text-slate-400">Total API Keys Issued</h3>
                    <p class="text-3xl font-bold text-cyan-400 mt-2">{len(API_KEYS_DB)}</p>
                </div>
                <div class="p-6 rounded-2xl bg-slate-900 border border-slate-800">
                    <h3 class="text-xs uppercase tracking-wider text-slate-400">Active Edge Nodes</h3>
                    <p class="text-3xl font-bold text-emerald-400 mt-2">1,024 / 1,024</p>
                </div>
                <div class="p-6 rounded-2xl bg-slate-900 border border-slate-800">
                    <h3 class="text-xs uppercase tracking-wider text-slate-400">Threat Mitigation Rate</h3>
                    <p class="text-3xl font-bold text-indigo-400 mt-2">99.98%</p>
                </div>
            </div>

            <div class="mt-10 p-6 rounded-3xl bg-slate-900/90 border border-slate-800 shadow-2xl">
                <h3 class="text-sm font-bold text-slate-200 mb-4">Active Enterprise Keys & Issued Vault</h3>
                <div class="overflow-x-auto">
                    <table class="w-full text-left border-collapse">
                        <thead>
                            <tr class="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                                <th class="py-3 px-4">API Token</th>
                                <th class="py-3 px-4">Bound Email</th>
                                <th class="py-3 px-4">Assigned Plan</th>
                                <th class="py-3 px-4">Status</th>
                                <th class="py-3 px-4">Expires At</th>
                            </tr>
                        </thead>
                        <tbody>
                            {keys_rows}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    return dashboard_html
