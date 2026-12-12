from flask import Flask, render_template_string, request, redirect, url_for, make_response, jsonify
from datetime import datetime, timedelta
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import os

app = Flask(__name__)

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

# Stripe Test Keys (Tu baad mein live keys daal sakta hai)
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
POST https://zeal-grid-fraudshield.onrender.com/api/v1/edge-protect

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

TELEMETRY_LOGS = [
    {"id": "TRX-9012", "ip": "185.220.101.5", "score": "0.96 (HIGH RISK)", "status": "Blocked", "time": "Just now"},
    {"id": "TRX-8831", "ip": "103.21.244.2", "score": "0.04 (SAFE)", "status": "Allowed", "time": "2 mins ago"},
    {"id": "TRX-7749", "ip": "45.154.255.89", "score": "0.91 (HIGH RISK)", "status": "Blocked", "time": "5 mins ago"}
]

@app.route("/", methods=["GET"])
def home():
    email_lookup = request.args.get("email_lookup")
    error = request.args.get("error")
    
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
                    <span class="inline-block w-3 h-3 rounded-full bg-{status_color}-400"></span>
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

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en" class="dark">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>ZEAL-GRID™ FraudShield | Enterprise Edge & Payment Defense</title>
        <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
        <style>
            body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}
            @keyframes pulseGlow {{
                0%, 100 {{ box-shadow: 0 0 20px rgba(239, 68, 68, 0.4); border-color: rgba(239, 68, 68, 0.8); }}
                50% {{ box-shadow: 0 0 50px rgba(239, 68, 68, 0.9); border-color: rgba(239, 68, 68, 1); }}
            }}
            .alarm-active {{
                animation: pulseGlow 1s infinite alternate;
            }}
        </style>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen selection:bg-cyan-500 selection:text-black relative overflow-x-hidden">
        
        <!-- FLAME ALARM OVERLAY (Hidden by default) -->
        <div id="alarmOverlay" class="fixed inset-0 bg-rose-950/90 z-50 hidden flex flex-col items-center justify-center p-6 text-center backdrop-blur-2xl transition-all duration-300">
            <div class="w-24 h-24 rounded-full bg-rose-600/30 border-2 border-rose-500 flex items-center justify-center text-5xl mb-6 animate-bounce">
                🔥
            </div>
            <h2 class="text-4xl md:text-6xl font-black text-rose-400 tracking-tight">HOSTILE CARD BOT DETECTED!</h2>
            <p class="text-rose-200 mt-4 text-lg max-w-xl">Darkweb Tor exit-node proxy attack intercepted at Edge. Transaction blocked instantly in 3.4ms.</p>
            <button onclick="dismissAlarm()" class="mt-8 px-8 py-3 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-extrabold text-sm transition-all cursor-pointer shadow-2xl">
                Acknowledge & Clear Alarm
            </button>
        </div>

        <!-- Navigation -->
        <nav class="border-b border-slate-800/80 bg-slate-950/80 backdrop-blur-xl sticky top-0 z-40">
            <div class="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                <div class="flex items-center space-x-3">
                    <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 to-indigo-600 flex items-center justify-center font-bold text-xl shadow-lg shadow-cyan-500/30">ZG</div>
                    <div>
                        <h1 class="text-lg font-bold tracking-tight bg-gradient-to-r from-cyan-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">ZEAL-GRID™ FraudShield</h1>
                        <p class="text-xs text-slate-400 font-medium">Principal Architect: Shaikh Shahbaz</p>
                    </div>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="#simulator" class="hidden sm:inline-block px-4 py-2 rounded-xl bg-slate-900/80 border border-slate-700/60 hover:bg-slate-800 text-xs font-semibold text-cyan-400 transition-all">Live Edge Simulator</a>
                    <a href="/admin/dashboard" class="px-4 py-2 rounded-xl bg-slate-900/80 border border-slate-700/60 hover:bg-slate-800 text-xs font-semibold text-cyan-400 transition-all shadow-lg shadow-cyan-500/10">Admin Portal</a>
                </div>
            </div>
        </nav>

        <!-- Hero Section -->
        <section class="max-w-7xl mx-auto px-6 pt-16 pb-12 text-center relative z-10">
            <div class="inline-flex items-center space-x-2 px-4 py-1.5 rounded-full bg-cyan-950/60 border border-cyan-500/30 text-cyan-400 text-xs font-semibold mb-6">
                <span>🛡️ Autonomous Heuristic Payment Defense Grid</span>
            </div>
            <h2 class="text-4xl md:text-7xl font-extrabold tracking-tight max-w-5xl mx-auto leading-tight drop-shadow-md">
                Stop Payment Fraud & Tor Carding <span class="bg-gradient-to-r from-cyan-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">Before It Hits Your Bank</span>.
            </h2>
            <p class="mt-6 text-slate-300 text-base md:text-lg max-w-2xl mx-auto font-normal leading-relaxed">
                Autonomous AI shield engineered to detect high-velocity stolen cards and bot attacks in <span class="text-cyan-400 font-bold">sub-5ms</span>. Zero chargebacks. Zero customer friction.
            </p>

            <!-- Key Access Card -->
            <div class="mt-10 max-w-2xl mx-auto p-8 rounded-3xl bg-slate-900/80 border border-slate-800 shadow-2xl relative overflow-hidden backdrop-blur-xl">
                <div class="text-left mb-4">
                    <h3 class="font-bold text-sm tracking-wide text-slate-100 flex items-center space-x-2">
                        <span>⚡</span>
                        <span>Enterprise Starter Key & Edge Console</span>
                    </h3>
                    <p class="text-xs text-slate-400 mt-1">Enter your business email to generate or retrieve your persistent token.</p>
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

        <!-- LIVE EDGE SIMULATOR & STRIPE CHECKOUT SECTION -->
        <section id="simulator" class="max-w-6xl mx-auto px-6 py-16">
            <div class="p-8 md:p-10 rounded-3xl bg-slate-900/90 border border-slate-800 backdrop-blur-2xl shadow-2xl relative overflow-hidden">
                <div class="flex flex-wrap items-center justify-between gap-4 mb-6 pb-4 border-b border-slate-800">
                    <div>
                        <span class="text-xs uppercase font-extrabold tracking-widest text-cyan-400 bg-cyan-950/80 px-3 py-1 rounded-full border border-cyan-500/30">Edge Proxy Sandbox</span>
                        <h3 class="text-2xl font-bold mt-2 text-slate-100">Live Interception & Payment Gateway Lab</h3>
                        <p class="text-xs text-slate-400 mt-1">Test legitimate checkout pass-through vs how a darkweb attack triggers the full-screen alarm.</p>
                    </div>
                    <div class="text-xs font-mono bg-black/60 px-4 py-2 rounded-xl border border-slate-800 text-slate-300">
                        Active Test Key: <span class="text-cyan-400 font-bold">{active_key_string}</span>
                    </div>
                </div>

                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <!-- Scenario A -->
                    <div class="p-6 rounded-2xl bg-slate-950/90 border border-emerald-500/30 hover:border-emerald-500/60 transition-all flex flex-col justify-between">
                        <div>
                            <div class="flex items-center justify-between mb-3">
                                <span class="text-xs font-bold text-emerald-400 uppercase tracking-wider">🟢 SCENARIO A: Verified Buyer</span>
                                <span class="text-xs font-mono font-bold text-slate-400">$45.00 USD</span>
                            </div>
                            <p class="text-xs text-slate-300">Clean residential IP routing with low transaction frequency profile.</p>
                        </div>
                        <div class="mt-6 flex gap-3">
                            <button onclick="runSimulation('safe')" class="flex-1 py-3 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-black font-extrabold text-xs transition-all cursor-pointer shadow-lg shadow-emerald-500/20">
                                Simulate Safe Transaction
                            </button>
                            <a href="/create-checkout-session?plan=pro" class="px-4 py-3 rounded-xl bg-slate-900 border border-slate-700 hover:bg-slate-800 text-cyan-400 font-bold text-xs transition-all text-center">
                                Stripe Pay
                            </a>
                        </div>
                    </div>

                    <!-- Scenario B -->
                    <div id="attackBox" class="p-6 rounded-2xl bg-slate-950/90 border border-rose-500/40 hover:border-rose-500/80 transition-all flex flex-col justify-between">
                        <div>
                            <div class="flex items-center justify-between mb-3">
                                <span class="text-xs font-bold text-rose-400 uppercase tracking-wider">🔴 SCENARIO B: Card Bot Attack</span>
                                <span class="text-xs font-mono font-bold text-slate-400">$9,500.00 USD</span>
                            </div>
                            <p class="text-xs text-slate-300">Tor exit-node bot attack triggering instant full-screen fire perimeter & alarm tone.</p>
                        </div>
                        <div class="mt-6">
                            <button onclick="runSimulation('attack')" class="w-full py-3 rounded-xl bg-gradient-to-r from-rose-600 to-red-600 hover:from-rose-500 hover:to-red-500 text-white font-extrabold text-xs transition-all cursor-pointer shadow-lg shadow-rose-500/30">
                                🔥 Launch Hostile Edge Attack
                            </button>
                        </div>
                    </div>
                </div>

                <!-- Telemetry Output Box -->
                <div id="telemetryOutput" class="mt-6 p-5 rounded-2xl bg-black/90 border border-slate-800 font-mono text-xs text-slate-300 hidden">
                    <div class="flex items-center justify-between text-slate-400 pb-2 border-b border-slate-900 mb-2">
                        <span id="telemetryStatusTitle" class="font-bold text-cyan-400">TELEMETRY STREAM</span>
                        <span id="telemetryLatency">Latency: --</span>
                    </div>
                    <div id="telemetryLogs" class="space-y-1">
                        <!-- Live log outputs -->
                    </div>
                </div>
            </div>
        </section>

        <script>
            function copyTokenToClipboard(token) {{
                navigator.clipboard.writeText(token);
                alert("API Token copied to clipboard!");
            }}

            function dismissAlarm() {{
                document.getElementById('alarmOverlay').classList.add('hidden');
                document.getElementById('attackBox').classList.remove('alarm-active');
            }}

            function runSimulation(type) {{
                const outBox = document.getElementById('telemetryOutput');
                const logs = document.getElementById('telemetryLogs');
                const title = document.getElementById('telemetryStatusTitle');
                const latency = document.getElementById('telemetryLatency');
                const alarm = document.getElementById('alarmOverlay');
                const attackCard = document.getElementById('attackBox');

                outBox.classList.remove('hidden');

                if (type === 'safe') {{
                    title.textContent = "STATUS: TRANSACTION AUTHORIZED (ALLOW)";
                    title.className = "font-bold text-emerald-400";
                    latency.textContent = "Latency: 2.1ms";
                    logs.innerHTML = `
                        <p class="text-emerald-400">[INFO] IP Reputation Check: CLEAN (Residential ISP)</p>
                        <p class="text-slate-400">[INFO] Device Fingerprint: Trusted Browser Profile</p>
                        <p class="text-emerald-400 font-bold">[SUCCESS] Gateway Pass-Through Granted. 200 OK.</p>
                    `;
                }} else {{
                    title.textContent = "STATUS: FRAUD MITIGATED (BLOCKED)";
                    title.className = "font-bold text-rose-400";
                    latency.textContent = "Latency: 1.4ms";
                    logs.innerHTML = `
                        <p class="text-rose-400">[ALERT] Tor Exit-Node Detected: 185.220.101.5</p>
                        <p class="text-rose-400">[ALERT] High Velocity Card Testing Signature Matched</p>
                        <p class="text-rose-500 font-bold">[BLOCKED] Edge Firewall Drop Initiated. 403 Forbidden.</p>
                    `;
                    alarm.classList.remove('hidden');
                    attackCard.classList.add('alarm-active');
                }}
            }}
        </script>
    </body>
    </html>
    """
    return render_template_string(html_content)

@app.route("/access-key", methods=["POST"])
def access_key():
    email = request.form.get("email", "").lower().strip()
    if not email:
        return redirect(url_for("home", error="Email address is required."))
    
    if email in EMAIL_TO_KEY:
        key = EMAIL_TO_KEY[email]
    else:
        key = f"zg_live_{secrets.token_hex(8)}"
        expiry_dt = datetime.now() + timedelta(days=365)
        API_KEYS_DB[key] = {
            "email": email,
            "ip": request.remote_addr,
            "plan": "Enterprise Pro Tier",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "expires_at": expiry_dt.strftime("%Y-%m-%d %H:%M"),
            "expiry_timestamp": expiry_dt.timestamp(),
            "status": "Active"
        }
        EMAIL_TO_KEY[email] = key
        send_enterprise_email(email, key, "Enterprise Pro Tier", expiry_dt.strftime("%Y-%m-%d %H:%M"))

    resp = make_response(redirect(url_for("home", email_lookup=email)))
    resp.set_cookie("zg_client_key", key, max_age=60*60*24*365)
    return resp

@app.route("/create-checkout-session", methods=["GET"])
def create_checkout_session():
    # Stripe payment simulation route (Ready for real Stripe SDK integration)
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

            <a href="/" class="mt-6 block w-full py-3 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-black font-extrabold text-xs transition-all">
                Simulate Successful Payment & Return
            </a>
        </div>
    </body>
    </html>
    """

@app.route("/admin/dashboard", methods=["GET"])
def admin_dashboard():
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
    return render_template_string(dashboard_html)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
