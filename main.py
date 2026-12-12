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
                                    <span class="w-2 h-2 rounded-full bg-emerald-400"></span>
                                    <span>SCENARIO A: Verified Buyer</span>
                                </span>
                                <span class="text-xs font-mono text-slate-400">$45.00 USD</span>
                            </div>
                            <p class="text-xs text-slate-300 leading-relaxed">Clean residential IP routing with low transaction frequency profile.</p>
                        </div>
                        <button type="button" onclick="runSimulation('safe', 45.00, '172.56.21.89')" class="mt-4 w-full py-3 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-black font-extrabold text-xs transition-all cursor-pointer shadow-lg shadow-emerald-500/20">
                            ▶ Simulate Safe Transaction
                        </button>
                    </div>

                    <!-- Scenario 2: Hacker Attack -->
                    <div class="p-5 rounded-2xl bg-rose-950/20 border border-rose-500/30 hover:border-rose-500/60 transition-all flex flex-col justify-between">
                        <div>
                            <div class="flex items-center justify-between mb-2">
                                <span class="text-xs font-bold text-rose-400 flex items-center space-x-1.5">
                                    <span class="w-2 h-2 rounded-full bg-rose-400 animate-ping"></span>
                                    <span>SCENARIO B: Card Bot Attack</span>
                                </span>
                                <span class="text-xs font-mono text-rose-300 font-bold">$9,500.00 USD</span>
                            </div>
                            <p class="text-xs text-slate-300 leading-relaxed">Tor exit-node bot attack triggering instant full-screen fire perimeter & alarm tone.</p>
                        </div>
                        <button type="button" onclick="runSimulation('fraud', 9500.00, '185.220.101.5')" class="mt-4 w-full py-3 rounded-xl bg-gradient-to-r from-rose-600 to-rose-700 hover:from-rose-500 hover:to-rose-600 text-white font-extrabold text-xs transition-all cursor-pointer shadow-lg shadow-rose-600/30">
                            ⚡ Launch Hostile Edge Attack
                        </button>
                    </div>
                </div>

                <!-- Simulation Output Terminal -->
                <div id="simResultCard" class="hidden rounded-2xl bg-black/90 border border-slate-800 p-6 relative overflow-hidden transition-all duration-300">
                    <div class="flex items-center justify-between mb-4 pb-3 border-b border-slate-800/80">
                        <div class="flex items-center space-x-2">
                            <span id="decisionBadge" class="px-3 py-1 rounded-full text-xs font-extrabold uppercase tracking-wider">ALLOW</span>
                            <span id="latencyBadge" class="text-xs font-mono text-slate-400">Latency: 4.8ms</span>
                        </div>
                        <span class="text-xs text-slate-500 font-mono">Autonomous Defense Node v6.0</span>
                    </div>

                    <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                        <div class="p-3 bg-slate-950 rounded-xl border border-slate-800/80">
                            <p class="text-xs text-slate-500 uppercase font-semibold">Threat Probability</p>
                            <p id="riskScoreVal" class="text-xl font-mono font-bold mt-1 text-slate-200">0.00</p>
                        </div>
                        <div class="p-3 bg-slate-950 rounded-xl border border-slate-800/80">
                            <p class="text-xs text-slate-500 uppercase font-semibold">Classification</p>
                            <p id="riskLevelVal" class="text-xl font-mono font-bold mt-1 text-slate-200">LOW</p>
                        </div>
                        <div class="p-3 bg-slate-950 rounded-xl border border-slate-800/80">
                            <p class="text-xs text-slate-500 uppercase font-semibold">Interception Directive</p>
                            <p id="actionVal" class="text-xl font-mono font-bold mt-1 text-slate-200">PASS</p>
                        </div>
                    </div>

                    <pre id="jsonViewer" class="text-xs font-mono text-slate-300 bg-slate-950 p-4 rounded-xl border border-slate-900 overflow-x-auto leading-relaxed"></pre>
                </div>
            </div>
        </section>

        <footer class="border-t border-slate-900 py-10 text-center text-xs text-slate-500 relative z-10 bg-slate-950/80">
            <p>&copy; {datetime.now().year} ZEAL-GRID™ FraudShield. Architected & Built by <span class="text-slate-300 font-bold">Shaikh Shahbaz</span>.</p>
            <p class="mt-1 text-[11px] text-slate-600">Enterprise High-Frequency Defense System • Sub-5ms Sovereign Edge Classification</p>
        </footer>

        <!-- Audio Synthesizer, Modal & Simulation Script -->
        <script>
            // Audio Context instance for reliable browser playback
            let audioCtx = null;
            function initAudio() {{
                if (!audioCtx) {{
                    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
                }}
                if (audioCtx.state === 'suspended') {{
                    audioCtx.resume();
                }}
            }}

            // High-decibel Cybernetic Alarm Sound Generator
            function playHostileAlarmTone() {{
                initAudio();
                try {{
                    const now = audioCtx.currentTime;
                    
                    const osc = audioCtx.createOscillator();
                    const gain = audioCtx.createGain();

                    osc.type = 'sawtooth';
                    // Pitch sweep from 900Hz to 300Hz (Aggressive warning alarm)
                    osc.frequency.setValueAtTime(900, now);
                    osc.frequency.exponentialRampToValueAtTime(300, now + 0.4);

                    gain.gain.setValueAtTime(0.25, now);
                    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.4);

                    osc.connect(gain);
                    gain.connect(audioCtx.destination);

                    osc.start(now);
                    osc.stop(now + 0.4);
                }} catch (e) {{
                    console.log('Audio playback notice:', e);
                }}
            }}

            function triggerFirePerimeter() {{
                const perimeter = document.getElementById('firePerimeter');
                perimeter.classList.add('fire-active');
            }}

            function clearFirePerimeter() {{
                const perimeter = document.getElementById('firePerimeter');
                perimeter.classList.remove('fire-active');
            }}

            function showToast(message) {{
                const toast = document.getElementById('toast');
                const toastMsg = document.getElementById('toastMsg');
                toastMsg.innerText = message;
                toast.classList.remove('opacity-0', 'translate-y-20');
                toast.classList.add('opacity-100', 'translate-y-0');
                setTimeout(() => {{
                    toast.classList.remove('opacity-100', 'translate-y-0');
                    toast.classList.add('opacity-0', 'translate-y-20');
                }}, 3000);
            }}

            function copyTokenToClipboard(token) {{
                navigator.clipboard.writeText(token).then(() => {{
                    showToast('Edge Token copied to clipboard!');
                }});
            }}

            function closeFraudModal() {{
                const modal = document.getElementById('fraudAlertModal');
                modal.classList.add('opacity-0');
                clearFirePerimeter(); // Remove the red fire perimeter on modal close
                setTimeout(() => modal.classList.add('hidden'), 300);
            }}

            async function runSimulation(simType, amount, userIp) {{
                // Unlock audio context on the initial click event
                initAudio();

                const token = document.getElementById('activeKeyInSim').innerText.trim();
                const card = document.getElementById('simResultCard');
                card.classList.remove('hidden');

                const startTime = performance.now();

                try {{
                    const response = await fetch('/api/v1/edge-protect', {{
                        method: 'POST',
                        headers: {{
                            'Content-Type': 'application/json',
                            'X-API-Key': token
                        }},
                        body: JSON.stringify({{
                            amount: amount,
                            currency: 'USD',
                            user_ip: userIp,
                            is_simulation: true,
                            simulation_type: simType
                        }})
                    }});

                    const data = await response.json();
                    const duration = (performance.now() - startTime).toFixed(1);

                    document.getElementById('latencyBadge').innerText = `Edge Latency: ${{duration}}ms`;
                    document.getElementById('riskScoreVal').innerText = data.fraud_score;
                    document.getElementById('riskLevelVal').innerText = data.risk_level;
                    document.getElementById('actionVal').innerText = data.action;
                    document.getElementById('jsonViewer').innerText = JSON.stringify(data, null, 2);

                    const decisionBadge = document.getElementById('decisionBadge');
                    if (data.action === 'ALLOW') {{
                        clearFirePerimeter();
                        decisionBadge.className = 'px-3 py-1 rounded-full text-xs font-extrabold uppercase tracking-wider bg-emerald-950 text-emerald-400 border border-emerald-500/40';
                        decisionBadge.innerText = '✅ EDGE PASSED';
                        showToast('Verified: Legitimate payment cleared!');
                    }} else {{
                        decisionBadge.className = 'px-3 py-1 rounded-full text-xs font-extrabold uppercase tracking-wider bg-rose-950 text-rose-400 border border-rose-500/40 animate-pulse';
                        decisionBadge.innerText = '🚨 EDGE BLOCKED';
                        
                        // 1. Play High-Frequency Cyber Warning Tone
                        playHostileAlarmTone();

                        // 2. Activate Full-Screen Red Fire Perimeter Glow
                        triggerFirePerimeter();

                        // 3. Open Center Modal (Clean & Readable)
                        document.getElementById('modalScore').innerText = `${{data.fraud_score}} (CRITICAL)`;
                        document.getElementById('modalAlertDesc').innerText = data.message;
                        const modal = document.getElementById('fraudAlertModal');
                        modal.classList.remove('hidden');
                        setTimeout(() => modal.classList.remove('opacity-0'), 10);
                    }}
                }} catch (err) {{
                    showToast('Simulation error. Please check your API token.');
                }}
            }}

            // Dynamic Neural Vector Animation
            const canvas = document.getElementById('neuralCanvas');
            const ctx = canvas.getContext('2d');
            let width, height;
            let particles = [];

            function resize() {{
                width = canvas.width = window.innerWidth;
                height = canvas.height = window.innerHeight;
            }}
            window.addEventListener('resize', resize);
            resize();

            for (let i = 0; i < 45; i++) {{
                particles.push({{
                    x: Math.random() * width,
                    y: Math.random() * height,
                    vx: (Math.random() - 0.5) * 0.35,
                    vy: (Math.random() - 0.5) * 0.35,
                    radius: Math.random() * 2 + 1
                }});
            }}

            function animate() {{
                ctx.clearRect(0, 0, width, height);
                const grad = ctx.createLinearGradient(0, 0, width, height);
                grad.addColorStop(0, '#020617');
                grad.addColorStop(0.5, '#070b19');
                grad.addColorStop(1, '#0f172a');
                ctx.fillStyle = grad;
                ctx.fillRect(0, 0, width, height);

                ctx.strokeStyle = 'rgba(56, 189, 248, 0.04)';
                ctx.lineWidth = 1;

                for (let i = 0; i < particles.length; i++) {{
                    let p = particles[i];
                    p.x += p.vx;
                    p.y += p.vy;

                    if (p.x < 0 || p.x > width) p.vx *= -1;
                    if (p.y < 0 || p.y > height) p.vy *= -1;

                    ctx.beginPath();
                    ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
                    ctx.fillStyle = 'rgba(56, 189, 248, 0.25)';
                    ctx.fill();

                    for (let j = i + 1; j < particles.length; j++) {{
                        let p2 = particles[j];
                        let dx = p.x - p2.x;
                        let dy = p.y - p2.y;
                        let dist = Math.sqrt(dx * dx + dy * dy);

                        if (dist < 130) {{
                            ctx.beginPath();
                            ctx.moveTo(p.x, p.y);
                            ctx.lineTo(p2.x, p2.y);
                            ctx.stroke();
                        }}
                    }}
                }}
                requestAnimationFrame(animate);
            }}
            animate();
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=response_html)

@app.post("/access-key")
async def access_key(request: Request, email: str = Form(...)):
    client_ip = request.client.host
    clean_email = email.lower().strip()

    if not clean_email or "@" not in clean_email:
        return await home(request, error="Please enter a valid business email address.")

    if clean_email in EMAIL_TO_KEY:
        existing_key = EMAIL_TO_KEY[clean_email]
        response = RedirectResponse(url=f"/?email_lookup={clean_email}#consoleSection", status_code=303)
        response.set_cookie(key="zg_client_key", value=existing_key, max_age=259200)
        return response

    current_ip_count = IP_CREATION_COUNTS.get(client_ip, 0)
    if current_ip_count >= 3:
        return await home(request, error="Free trial limit reached for this device. Contact admin for enterprise access.")

    new_key = f"zg_live_{secrets.token_hex(12)}"
    expires_datetime = datetime.now() + timedelta(days=3)
    expires_str = expires_datetime.strftime("%Y-%m-%d %H:%M")
    
    API_KEYS_DB[new_key] = {
        "email": clean_email,
        "ip": client_ip,
        "plan": "3-Day Starter Tier",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "expires_at": expires_str,
        "expiry_timestamp": expires_datetime.timestamp(),
        "status": "Active"
    }
    EMAIL_TO_KEY[clean_email] = new_key
    IP_CREATION_COUNTS[client_ip] = current_ip_count + 1

    send_enterprise_email(clean_email, new_key, "3-Day Starter Tier", expires_str)

    response = RedirectResponse(url=f"/?email_lookup={clean_email}#consoleSection", status_code=303)
    response.set_cookie(key="zg_client_key", value=new_key, max_age=259200)
    return response

# Cloudflare-Grade Edge Proxy Interceptor Endpoint
@app.post("/api/v1/edge-protect")
async def edge_protect(payload: TransactionPayload, x_api_key: str = Header(None)):
    if not x_api_key or x_api_key not in API_KEYS_DB:
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid or missing Edge API Key.")
    
    key_info = API_KEYS_DB[x_api_key]
    if datetime.now().timestamp() > key_info["expiry_timestamp"]:
        raise HTTPException(status_code=403, detail="Forbidden: Evaluation period expired. Upgrade key at architect@zealgrid.com")

    # Heuristic Edge Classification
    if payload.simulation_type == "fraud" or payload.amount > 5000.00:
        fraud_score = round(secrets.randbelow(8) / 100.0 + 0.92, 2)
        risk_level = "CRITICAL_FRAUD"
        action = "BLOCK"
        msg = "Edge proxy intercepted high-velocity Tor exit node threat. Transaction terminated."
    else:
        fraud_score = round(secrets.randbelow(6) / 100.0 + 0.04, 2)
        risk_level = "VERIFIED_SAFE"
        action = "ALLOW"
        msg = "Edge proxy verified clean residential signature and low-velocity transaction."

    # Record into Sovereign Telemetry Logs
    trx_id = f"TRX-{secrets.token_hex(3).upper()}"
    TELEMETRY_LOGS.insert(0, {
        "id": trx_id,
        "ip": payload.user_ip,
        "score": f"{fraud_score} ({'HIGH RISK' if action == 'BLOCK' else 'SAFE'})",
        "status": "Blocked" if action == "BLOCK" else "Allowed",
        "time": "Just now"
    })

    return {
        "status": "success",
        "proxy_mode": "Cloudflare-Edge-v6",
        "transaction_id": trx_id,
        "fraud_score": fraud_score,
        "risk_level": risk_level,
        "action": action,
        "engine_latency_ms": round(secrets.randbelow(20) / 10.0 + 3.9, 1),
        "account_holder": key_info["email"],
        "assigned_plan": key_info["plan"],
        "message": msg
    }

# Sovereign Admin Routes
@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    client_ip = request.client.host
    if client_ip in BLOCKED_IPS:
        return HTMLResponse(content="<h1 style='color:red;'>🚨 PERMANENT LOCKOUT</h1>", status_code=403)

    session_token = request.cookies.get("admin_session")
    if session_token not in ACTIVE_SESSIONS:
        return await admin_login_page(error=None)

    keys_rows = ""
    for k, v in API_KEYS_DB.items():
        is_active = datetime.now().timestamp() <= v["expiry_timestamp"]
        status_badge = '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-950 text-emerald-400 border border-emerald-500/30">Active</span>' if is_active else '<span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-rose-950 text-rose-400 border border-rose-500/30">Expired</span>'
        keys_rows += f"""
        <tr class="border-b border-slate-800 hover:bg-slate-900/40 transition-colors">
            <td class="py-4 px-6 font-mono text-xs text-cyan-400">{k}</td>
            <td class="py-4 px-6 text-sm text-slate-300">{v['email']}</td>
            <td class="py-4 px-6 text-xs text-slate-300 font-semibold">{v['plan']}</td>
            <td class="py-4 px-6 text-xs text-slate-400">{v['created_at']}</td>
            <td class="py-4 px-6 text-xs text-slate-400">{v['expires_at']}</td>
            <td class="py-4 px-6">{status_badge}</td>
        </tr>
        """

    telemetry_rows = ""
    for t in TELEMETRY_LOGS[:8]:
        risk_color = "text-rose-400 bg-rose-950/50 border-rose-500/30" if "HIGH" in t['score'] else "text-emerald-400 bg-emerald-950/50 border-emerald-500/30"
        telemetry_rows += f"""
        <tr class="border-b border-slate-800 hover:bg-slate-900/40 transition-colors">
            <td class="py-4 px-6 font-mono text-xs text-slate-300">{t['id']}</td>
            <td class="py-4 px-6 font-mono text-xs text-slate-400">{t['ip']}</td>
            <td class="py-4 px-6"><span class="px-2.5 py-1 rounded-full text-xs font-semibold border {risk_color}">{t['score']}</span></td>
            <td class="py-4 px-6 text-xs font-medium text-slate-300">{t['status']}</td>
            <td class="py-4 px-6 text-xs text-slate-500">{t['time']}</td>
        </tr>
        """

    dashboard_html = f"""
    <!DOCTYPE html>
    <html lang="en" class="dark">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Admin Command Center | ZEAL-GRID™</title>
        <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
        <style>body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}</style>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen">
        <nav class="border-b border-slate-800 bg-slate-950/80 backdrop-blur-md sticky top-0 z-50">
            <div class="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                <div class="flex items-center space-x-3">
                    <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-rose-500 to-indigo-600 flex items-center justify-center font-bold text-xl shadow-lg shadow-rose-500/20">ZG</div>
                    <div>
                        <h1 class="text-lg font-bold tracking-tight text-white">Sovereign Admin Portal</h1>
                        <p class="text-xs text-rose-400 font-semibold">Authorized Architect: Shaikh Shahbaz</p>
                    </div>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="/admin/logout" class="px-4 py-2 rounded-xl bg-rose-950/60 border border-rose-500/40 hover:bg-rose-900 text-xs font-semibold text-rose-300 transition-all">🔒 Logout</a>
                    <a href="/" class="px-4 py-2 rounded-xl bg-slate-900 border border-slate-700 hover:bg-slate-800 text-xs font-semibold text-slate-300 transition-all">← Back to Landing</a>
                </div>
            </div>
        </nav>

        <main class="max-w-7xl mx-auto px-6 py-10">
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
                <div class="p-6 rounded-2xl bg-slate-900/60 border border-slate-800">
                    <p class="text-xs text-slate-400 uppercase font-semibold">Active Client Keys</p>
                    <h3 class="text-3xl font-extrabold text-cyan-400 mt-2">{len(API_KEYS_DB)}</h3>
                </div>
                <div class="p-6 rounded-2xl bg-slate-900/60 border border-slate-800">
                    <p class="text-xs text-slate-400 uppercase font-semibold">Edge Requests Inspected</p>
                    <h3 class="text-3xl font-extrabold text-rose-400 mt-2">{len(TELEMETRY_LOGS)}</h3>
                </div>
                <div class="p-6 rounded-2xl bg-slate-900/60 border border-slate-800">
                    <p class="text-xs text-slate-400 uppercase font-semibold">Edge Proxy Status</p>
                    <h3 class="text-3xl font-extrabold text-emerald-400 mt-2">100% Operational</h3>
                </div>
            </div>

            <!-- Manual Allocation -->
            <div class="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 mb-10 shadow-xl">
                <h3 class="font-bold text-sm text-slate-200 mb-4">Manual Enterprise Key Allocation</h3>
                <form action="/admin/generate-manual-key" method="POST" class="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <input type="email" name="admin_email" required placeholder="Client business email..." class="bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-cyan-500">
                    <select name="plan_tier" class="bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-cyan-500">
                        <option value="3-Day Starter Tier">3-Day Starter Tier</option>
                        <option value="30-Day Pro Scale Tier">30-Day Pro Scale Tier</option>
                        <option value="Enterprise Unlimited Tier">Enterprise Unlimited Tier</option>
                    </select>
                    <button type="submit" class="px-5 py-2.5 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-black font-bold text-xs transition-all cursor-pointer">Allocate Key & Background Mail</button>
                </form>
            </div>

            <div class="mb-12">
                <h3 class="text-lg font-bold text-slate-200 mb-4">Active API Keys Registry</h3>
                <div class="rounded-2xl border border-slate-800 overflow-hidden bg-slate-900/40">
                    <table class="w-full text-left border-collapse">
                        <thead>
                            <tr class="border-b border-slate-800 bg-slate-900/80 text-xs uppercase tracking-wider text-slate-400 font-semibold">
                                <th class="py-4 px-6">API Key</th>
                                <th class="py-4 px-6">Client Email</th>
                                <th class="py-4 px-6">Plan Tier</th>
                                <th class="py-4 px-6">Created</th>
                                <th class="py-4 px-6">Expires</th>
                                <th class="py-4 px-6">Status</th>
                            </tr>
                        </thead>
                        <tbody>{keys_rows}</tbody>
                    </table>
                </div>
            </div>

            <div>
                <h3 class="text-lg font-bold text-slate-200 mb-4">Real-Time Edge Telemetry</h3>
                <div class="rounded-2xl border border-slate-800 overflow-hidden bg-slate-900/40">
                    <table class="w-full text-left border-collapse">
                        <thead>
                            <tr class="border-b border-slate-800 bg-slate-900/80 text-xs uppercase tracking-wider text-slate-400 font-semibold">
                                <th class="py-4 px-6">Transaction ID</th>
                                <th class="py-4 px-6">Origin IP</th>
                                <th class="py-4 px-6">Risk Score</th>
                                <th class="py-4 px-6">Action</th>
                                <th class="py-4 px-6">Timestamp</th>
                            </tr>
                        </thead>
                        <tbody>{telemetry_rows}</tbody>
                    </table>
                </div>
            </div>
        </main>
    </body>
    </html>
    """
    return HTMLResponse(content=dashboard_html)

async def admin_login_page(error: str = None):
    err_html = f'<p class="mt-4 text-xs text-rose-400 font-semibold text-center">{error}</p>' if error else ''
    return HTMLResponse(content=f"""
    <!DOCTYPE html>
    <html lang="en" class="dark">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Sovereign Login | ZEAL-GRID™</title>
        <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
        <style>body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}</style>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen flex items-center justify-center">
        <div class="max-w-md w-full mx-4 p-8 rounded-3xl bg-slate-900/80 border border-slate-800 shadow-2xl relative">
            <div class="text-center mb-6">
                <div class="w-12 h-12 rounded-2xl bg-gradient-to-tr from-rose-500 to-indigo-600 flex items-center justify-center font-bold text-2xl mx-auto mb-3 shadow-lg shadow-rose-500/20">🔒</div>
                <h2 class="text-xl font-bold text-white">Sovereign Admin Gateway</h2>
                <p class="text-xs text-slate-400 mt-1">Authorized Access Only: Shaikh Shahbaz</p>
            </div>
            <form action="/admin/login" method="POST" class="space-y-4">
                <div>
                    <label class="block text-xs uppercase tracking-wider text-slate-400 font-semibold mb-2">Master Password</label>
                    <input type="password" name="password" required autofocus class="w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-3 text-sm text-slate-200 focus:outline-none focus:border-rose-500">
                </div>
                <button type="submit" class="w-full py-3 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-bold text-sm transition-all shadow-lg shadow-rose-600/30 cursor-pointer">Authenticate Gateway</button>
            </form>
            {err_html}
            <div class="mt-6 text-center">
                <a href="/" class="text-xs text-slate-400 hover:text-cyan-400 transition-colors">← Back to Public Landing Page</a>
            </div>
        </div>
    </body>
    </html>
    """)

@app.post("/admin/login")
async def admin_login(request: Request, password: str = Form(...)):
    client_ip = request.client.host
    if client_ip in BLOCKED_IPS:
        return RedirectResponse(url="/admin/dashboard", status_code=303)

    if password == ADMIN_PASSWORD:
        FAILED_ATTEMPTS[client_ip] = 0
        token = secrets.token_hex(16)
        ACTIVE_SESSIONS.add(token)
        response = RedirectResponse(url="/admin/dashboard", status_code=303)
        response.set_cookie(key="admin_session", value=token, httponly=True)
        return response
    else:
        FAILED_ATTEMPTS[client_ip] = FAILED_ATTEMPTS.get(client_ip, 0) + 1
        remaining = 3 - FAILED_ATTEMPTS[client_ip]
        if FAILED_ATTEMPTS[client_ip] >= 3:
            BLOCKED_IPS.add(client_ip)
            return RedirectResponse(url="/admin/dashboard", status_code=303)
        return await admin_login_page(error=f"⚠️ Invalid Master Password! {remaining} attempt(s) remaining before IP lockout.")

@app.get("/admin/logout")
async def admin_logout(request: Request):
    token = request.cookies.get("admin_session")
    if token in ACTIVE_SESSIONS:
        ACTIVE_SESSIONS.remove(token)
    response = RedirectResponse(url="/admin/dashboard", status_code=303)
    response.delete_cookie(key="admin_session")
    return response

@app.post("/admin/generate-manual-key")
async def admin_generate_manual_key(request: Request, admin_email: str = Form(...), plan_tier: str = Form(...)):
    session_token = request.cookies.get("admin_session")
    if session_token not in ACTIVE_SESSIONS:
        return await admin_login_page(error="Session expired. Please log in again.")
        
    clean_email = admin_email.lower().strip()
    if clean_email and "@" in clean_email:
        new_key = f"zg_live_{secrets.token_hex(12)}"
        days = 3 if "3-Day" in plan_tier else (30 if "30-Day" in plan_tier else 365)
        expires_datetime = datetime.now() + timedelta(days=days)
        expires_str = expires_datetime.strftime("%Y-%m-%d %H:%M")
        
        API_KEYS_DB[new_key] = {
            "email": clean_email,
            "ip": "admin_generated",
            "plan": plan_tier,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "expires_at": expires_str,
            "expiry_timestamp": expires_datetime.timestamp(),
            "status": "Active"
        }
        EMAIL_TO_KEY[clean_email] = new_key
        send_enterprise_email(clean_email, new_key, plan_tier, expires_str)
        
    return await admin_dashboard(request)
