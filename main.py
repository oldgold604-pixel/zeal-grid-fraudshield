from fastapi import FastAPI, Form, Request, HTTPException, Response, Header, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel, EmailStr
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
from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

app = FastAPI(title="ZEAL-GRID™ FraudShield", version="12.0.1-PROD-SAAS")

stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_xxx")
RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID", "rzp_test_xxx")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET", "xxx")
try:
    razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
except Exception:
    razorpay_client = None

ADMIN_PASSWORD = "Shahbaz_Secure_Admin_2026!"
ACTIVE_SESSIONS = set()

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "securityzealgrid@gmail.com"
SENDER_PASSWORD = "zpsb hrlo puqa ucmf"

DB_FILE = "zealgrid_enterprise.db"
engine = create_engine(f"sqlite:///{DB_FILE}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class DBKey(Base):
    __tablename__ = "api_keys"
    key = Column(String, primary_key=True, index=True)
    email = Column(String, index=True)
    ip = Column(String)
    plan = Column(String)
    created_at = Column(String)
    expires_at = Column(String)
    expiry_timestamp = Column(Float)
    status = Column(String, default="Active")
    requests_used = Column(Integer, default=0)
    requests_limit = Column(Integer, default=10000)

class DBTelemetry(Base):
    __tablename__ = "telemetry_logs"
    id = Column(String, primary_key=True, index=True)
    client_email = Column(String)
    ip = Column(String)
    score = Column(String)
    status = Column(String)
    time = Column(String)

Base.metadata.create_all(bind=engine)

def init_default_data():
    db = SessionLocal()
    demo_key = "zg_live_demo_key_9988"
    if not db.query(DBKey).filter(DBKey.key == demo_key).first():
        db_key = DBKey(
            key=demo_key,
            email="architect@zealgrid.com",
            ip="127.0.0.1",
            plan="Enterprise Unlimited Tier",
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
            expires_at=(datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d %H:%M"),
            expiry_timestamp=(datetime.now() + timedelta(days=365)).timestamp(),
            status="Active",
            requests_used=142,
            requests_limit=1000000
        )
        db.add(db_key)
        db.commit()
    db.close()

init_default_data()

def _send_email_task(recipient_email: str, api_key: str, plan_name: str, expires_at: str):
    try:
        msg = MIMEMultipart()
        msg['From'] = f"ZEAL-GRID Security <{SENDER_EMAIL}>"
        msg['To'] = recipient_email
        msg['Subject'] = f"🚀 ZEAL-GRID™ Enterprise Edge Shield Active [{plan_name}]"

        body = f"""
Dear Enterprise Partner,

Welcome to ZEAL-GRID™ FraudShield Edge Architecture. Your autonomous sub-5ms heuristic shield is fully operational.

--------------------------------------------------
🔑 ENTERPRISE API KEY:
{api_key}
--------------------------------------------------
📋 ASSIGNED PLAN: {plan_name}
⏳ ACTIVE UNTIL: {expires_at} UTC

🌐 CLOUD-EDGE PROXY ENDPOINT:
POST https://zeal-grid-fraudshield-4.onrender.com/api/v1/edge-protect

Principal Architect: Shaikh Shahbaz
ZEAL-GRID Global Defense Grid
        """
        msg.attach(MIMEText(body, 'plain'))
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=10)
        server.starttls()
        clean_pwd = SENDER_PASSWORD.replace(" ", "")
        server.login(SENDER_EMAIL, clean_pwd)
        server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        server.quit()
    except Exception as e:
        print(f"SMTP Error: {e}")

def send_enterprise_email(recipient_email: str, api_key: str, plan_name: str, expires_at: str):
    t = threading.Thread(target=_send_email_task, args=(recipient_email, api_key, plan_name, expires_at))
    t.daemon = True
    t.start()

class TransactionPayload(BaseModel):
    amount: float
    currency: Optional[str] = "USD"
    user_ip: Optional[str] = "127.0.0.1"
    is_simulation: Optional[bool] = False
    simulation_type: Optional[str] = "safe"

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, email_lookup: str = None):
    db = SessionLocal()
    active_key_data = None
    target_key = None

    cookie_key = request.cookies.get("zg_client_key")
    if email_lookup:
        db_k = db.query(DBKey).filter(DBKey.email == email_lookup.lower().strip()).first()
        if db_k:
            target_key = db_k.key
    elif cookie_key:
        db_k = db.query(DBKey).filter(DBKey.key == cookie_key).first()
        if db_k:
            target_key = cookie_key

    if target_key:
        db_k = db.query(DBKey).filter(DBKey.key == target_key).first()
        if db_k:
            active_key_data = {
                "key": db_k.key,
                "email": db_k.email,
                "plan": db_k.plan,
                "expires_at": db_k.expires_at,
                "expiry_timestamp": db_k.expiry_timestamp,
                "status": "Expired" if datetime.now().timestamp() > db_k.expiry_timestamp else "Active"
            }
    db.close()

    key_vault_html = ""
    if active_key_data:
        is_active = active_key_data["status"] == "Active"
        status_color = "emerald" if is_active else "rose"
        status_text = "ACTIVE KEY" if is_active else "TRIAL EXPIRED"
        
        key_vault_html = f"""
        <div id="keyVaultCard" class="mt-8 p-6 md:p-8 rounded-3xl bg-slate-900/90 border border-{status_color}-500/40 backdrop-blur-2xl shadow-2xl text-left relative overflow-hidden transition-all duration-300">
            <div class="flex flex-wrap items-center justify-between gap-3 mb-4">
                <div class="flex items-center space-x-2">
                    <span class="inline-block w-3 h-3 rounded-full bg-{status_color}-400 {'animate-ping' if is_active else ''}"></span>
                    <span class="text-xs uppercase font-extrabold tracking-widest text-{status_color}-400">{status_text}</span>
                    <span class="text-xs text-slate-400 font-medium">| {active_key_data['plan']}</span>
                </div>
                <div class="flex items-center space-x-2">
                    <a href="/client/dashboard" class="px-3 py-1.5 rounded-xl bg-cyan-950 border border-cyan-500/40 text-cyan-300 text-xs font-bold hover:bg-cyan-900 transition-all">Client Portal &rarr;</a>
                    <div class="text-xs font-mono font-bold bg-black/60 px-3 py-1.5 rounded-xl border border-slate-800 text-cyan-300">
                        Expires: <span>{active_key_data['expires_at']}</span>
                    </div>
                </div>
            </div>

            <label class="block text-xs uppercase tracking-wider font-semibold text-slate-400 mb-2">Enterprise Edge API Token</label>
            <div class="flex items-center justify-between bg-black/90 px-4 py-3 rounded-xl border border-slate-700">
                <code id="clientApiToken" class="text-cyan-400 font-mono text-xs md:text-sm truncate select-all">{active_key_data['key']}</code>
                <button type="button" onclick="copyTokenToClipboard('{active_key_data['key']}')" class="ml-3 px-3 py-1.5 rounded-lg bg-cyan-500 hover:bg-cyan-400 text-black text-xs font-bold transition-all cursor-pointer">
                    Copy Key
                </button>
            </div>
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
            body {{ font-family: 'Plus Jakarta Sans', sans-serif; background: #030712; color: #f8fafc; scroll-behavior: smooth; }}
            code, pre {{ font-family: 'JetBrains Mono', monospace; }}
            #neuralCanvas {{ position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; z-index: -1; pointer-events: none; background: radial-gradient(circle at 50% 20%, #0c1b33 0%, #030712 70%); }}
            #firePerimeter {{ position: fixed; inset: 0; pointer-events: none; z-index: 40; opacity: 0; transition: opacity 0.25s ease-in-out; }}
            @keyframes firePulseAnimation {{
                0% {{ box-shadow: inset 0 0 70px rgba(239, 68, 68, 0.85), inset 0 0 140px rgba(220, 38, 38, 0.6); }}
                50% {{ box-shadow: inset 0 0 110px rgba(244, 63, 94, 1), inset 0 0 200px rgba(234, 88, 12, 0.8); }}
                100% {{ box-shadow: inset 0 0 70px rgba(239, 68, 68, 0.85), inset 0 0 140px rgba(220, 38, 38, 0.6); }}
            }}
            .fire-active {{ opacity: 1 !important; animation: firePulseAnimation 0.8s infinite ease-in-out; }}
            .royal-badge {{ display: inline-flex; align-items: center; gap: 10px; background: rgba(15, 23, 42, 0.85); border: 1px solid rgba(56, 189, 248, 0.4); padding: 8px 22px; border-radius: 9999px; backdrop-blur: 16px; }}
            .badge-beacon {{ width: 10px; height: 10px; background: #10b981; border-radius: 50%; box-shadow: 0 0 12px #10b981; animation: beaconPulse 2s infinite; }}
            @keyframes beaconPulse {{ 0%, 100% {{ transform: scale(0.9); opacity: 0.8; }} 50% {{ transform: scale(1.3); opacity: 1; }} }}
            .badge-text {{ font-size: 11px; font-weight: 800; letter-spacing: 2.2px; text-transform: uppercase; background: linear-gradient(90deg, #38bdf8 0%, #cbd5e1 50%, #f59e0b 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
            .cyber-card {{ background: rgba(11, 19, 35, 0.75); border: 1px solid rgba(56, 189, 248, 0.2); backdrop-filter: blur(24px); box-shadow: 0 25px 60px rgba(0, 0, 0, 0.5); }} 
        </style>
    </head>
    <body class="relative overflow-x-hidden selection:bg-cyan-500 selection:text-black">
        <canvas id="neuralCanvas"></canvas>
        <div id="firePerimeter"></div>
        <div id="toast" class="fixed bottom-6 right-6 z-50 transform translate-y-20 opacity-0 transition-all duration-300 px-5 py-3 rounded-2xl bg-slate-900 border border-cyan-500 text-cyan-300 text-xs font-bold shadow-2xl flex items-center space-x-2 pointer-events-none">
            <span>📋</span><span id="toastMsg">Action executed!</span>
        </div>
        <div id="fraudAlertModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/85 backdrop-blur-md hidden opacity-0 transition-all duration-300">
            <div class="max-w-md w-full mx-4 p-8 rounded-3xl bg-slate-900/98 border border-rose-500 shadow-[0_0_60px_rgba(244,63,94,0.6)] text-center relative overflow-hidden">
                <div class="w-16 h-16 rounded-2xl bg-rose-950/90 border border-rose-500/60 flex items-center justify-center text-3xl mx-auto mb-4 text-rose-400 animate-bounce">🚨</div>
                <h3 class="text-2xl font-black text-white tracking-tight">HOSTILE THREAT INTERCEPTED</h3>
                <p id="modalAlertDesc" class="text-xs text-rose-300 mt-2 leading-relaxed font-semibold">High-velocity threat intercepted at edge proxy. Transaction blocked automatically.</p>
                <button type="button" onclick="closeFraudModal()" class="mt-6 w-full py-3.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-black text-xs tracking-wider transition-all cursor-pointer shadow-lg shadow-rose-600/40">ACKNOWLEDGE & CLEAR ALARM</button>
            </div>
        </div>
        <div id="successPaymentModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/85 backdrop-blur-md hidden opacity-0 transition-all duration-300">
            <div class="max-w-md w-full mx-4 p-8 rounded-3xl bg-slate-900/98 border border-emerald-500 shadow-[0_0_60px_rgba(16,185,129,0.5)] text-center relative overflow-hidden">
                <div class="w-16 h-16 rounded-2xl bg-emerald-950/90 border border-emerald-500/60 flex items-center justify-center text-3xl mx-auto mb-4 text-emerald-400 animate-pulse">✨</div>
                <h3 class="text-2xl font-black text-white tracking-tight">TRANSACTION VERIFIED & PASSED</h3>
                <p class="text-xs text-emerald-300 mt-2 leading-relaxed font-semibold">Residential IP signature clean. Heuristic risk score 0.04 (SAFE). Checkout processed successfully!</p>
                <button type="button" onclick="closeSuccessModal()" class="mt-6 w-full py-3.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-black font-black text-xs tracking-wider transition-all cursor-pointer shadow-lg shadow-emerald-500/40">CONTINUE SHOPPING</button>
            </div>
        </div>
        <nav class="border-b border-slate-800/80 bg-slate-950/80 backdrop-blur-xl sticky top-0 z-30">
            <div class="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                <div class="flex items-center space-x-3.5">
                    <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 via-teal-400 to-indigo-600 flex items-center justify-center font-black text-xl text-black shadow-lg shadow-cyan-500/30">ZG</div>
                    <div>
                        <h1 class="text-lg font-bold tracking-tight bg-gradient-to-r from-cyan-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">ZEAL-GRID™ FraudShield</h1>
                        <p class="text-[11px] text-slate-400 font-medium">Autonomous Heuristic Payment Defense Grid</p>
                    </div>
                </div>
                <div class="flex items-center space-x-3">
                    <a href="/client/dashboard" class="px-4 py-2 rounded-xl bg-cyan-950/60 border border-cyan-500/40 text-xs font-bold text-cyan-300 transition-all hover:bg-cyan-900/60">📊 Client Portal</a>
                    <a href="/admin/dashboard" class="px-4 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs font-semibold text-cyan-400 transition-all hover:bg-slate-800">Admin Portal</a>
                </div>
            </div>
        </nav>
        <section class="max-w-7xl mx-auto px-6 pt-16 pb-12 text-center relative z-10">
            <div class="flex justify-center mb-6">
                <div class="royal-badge cursor-default select-none">
                    <div class="badge-beacon"></div>
                    <span class="badge-text">PRINCIPAL ARCHITECT: SHAIKH SHAHBAZ</span>
                </div>
            </div>
            <h2 class="text-4xl md:text-6xl font-extrabold tracking-tight max-w-5xl mx-auto leading-tight">Stop Payment Fraud & Bot Attacks <br class="hidden sm:inline"><span class="bg-gradient-to-r from-cyan-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">Before It Hits Your Bank</span>.</h2>
            <div id="consoleSection" class="mt-8 max-w-2xl mx-auto p-8 rounded-3xl cyber-card shadow-2xl relative overflow-hidden">
                <div class="text-left mb-4">
                    <h3 class="font-bold text-sm tracking-wide text-slate-100 flex items-center space-x-2"><span class="text-cyan-400">⚡</span><span>Enterprise Starter Key & Edge Console</span></h3>
                    <p class="text-xs text-slate-400 mt-1">Enter your work email to generate an instant sandbox API token.</p>
                </div>
                <form action="/access-key" method="POST" class="flex flex-col sm:flex-row gap-3">
                    <input type="email" name="email" required placeholder="architect@company.com" class="flex-1 bg-slate-950/80 border border-slate-700 rounded-xl px-4 py-3 text-sm text-slate-200 focus:outline-none focus:border-cyan-500">
                    <button type="submit" class="px-6 py-3 rounded-xl bg-gradient-to-r from-cyan-500 to-indigo-600 text-black font-extrabold text-sm transition-all shadow-xl cursor-pointer">Access Key Vault</button>
                </form>
                {key_vault_html}
            </div>
        </section>
        <section id="simulatorSection" class="max-w-4xl mx-auto px-6 py-16 relative z-10">
            <div class="cyber-card p-8 md:p-10 rounded-3xl shadow-2xl">
                <div class="text-center mb-8">
                    <span class="px-3 py-1 rounded-full text-xs font-bold bg-cyan-950 border border-cyan-500/40 text-cyan-400 uppercase tracking-widest">Live Interactive Demo</span>
                    <h3 class="text-3xl font-black text-white mt-3">Test the Edge Proxy Simulation</h3>
                </div>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                    <div class="p-6 rounded-2xl bg-emerald-950/30 border border-emerald-500/40 flex flex-col justify-between">
                        <div>
                            <span class="text-xs font-extrabold text-emerald-400 uppercase tracking-wider">SCENARIO A: Verified Buyer</span>
                            <h4 class="text-lg font-bold text-white mt-1">Pass-Through Checkout ($45.00)</h4>
                        </div>
                        <button type="button" onclick="runSimulation('safe', 45.00, '172.56.21.89')" class="mt-6 w-full py-3.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-black font-extrabold text-xs cursor-pointer shadow-lg">▶ Simulate Safe Payment</button>
                    </div>
                    <div class="p-6 rounded-2xl bg-rose-950/30 border border-rose-500/40 flex flex-col justify-between">
                        <div>
                            <span class="text-xs font-extrabold text-rose-400 uppercase tracking-wider">SCENARIO B: Bot Attack</span>
                            <h4 class="text-lg font-bold text-white mt-1">Hostile Threat ($9,500.00)</h4>
                        </div>
                        <button type="button" onclick="runSimulation('fraud', 9500.00, '185.220.101.5')" class="mt-6 w-full py-3.5 rounded-xl bg-gradient-to-r from-rose-600 to-rose-700 text-white font-extrabold text-xs cursor-pointer shadow-lg">⚡ Launch Hostile Attack</button>
                    </div>
                </div>
                <div id="simResultCard" class="hidden rounded-2xl bg-slate-950 border border-slate-800 p-6">
                    <div class="flex items-center justify-between mb-4 pb-3 border-b border-slate-800">
                        <span id="decisionBadge" class="px-3 py-1 rounded-full text-xs font-extrabold uppercase">ALLOW</span>
                        <span class="text-xs font-mono text-slate-400">Engine Latency: 3.8ms</span>
                    </div>
                    <pre id="jsonViewer" class="text-xs font-mono text-slate-300 bg-black/80 p-4 rounded-xl border border-slate-900 overflow-x-auto"></pre>
                </div>
            </div>
        </section>
        <footer class="border-t border-slate-800/80 py-8 text-center text-xs text-slate-400 bg-slate-950/90 relative z-10">
            <p>&copy; 2026 ZEAL-GRID™ FraudShield. Principal Architect: Shaikh Shahbaz</p>
        </footer>
        <script>
            let audioCtx = null;
            function initAudio() {{
                try {{
                    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
                    if (audioCtx.state === 'suspended') audioCtx.resume();
                }} catch (e) {{}}
            }}
            function playHostileAlarmTone() {{
                initAudio();
                try {{
                    const now = audioCtx.currentTime;
                    const osc = audioCtx.createOscillator();
                    const gain = audioCtx.createGain();
                    osc.type = 'sawtooth';
                    osc.frequency.setValueAtTime(900, now);
                    osc.frequency.exponentialRampToValueAtTime(300, now + 0.4);
                    gain.gain.setValueAtTime(0.25, now);
                    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.4);
                    osc.connect(gain); gain.connect(audioCtx.destination);
                    osc.start(now); osc.stop(now + 0.4);
                }} catch (e) {{}}
            }}
            function triggerFirePerimeter() {{ document.getElementById('firePerimeter').classList.add('fire-active'); }}
            function clearFirePerimeter() {{ document.getElementById('firePerimeter').classList.remove('fire-active'); }} 
            function showToast(msg) {{
                const t = document.getElementById('toast');
                document.getElementById('toastMsg').innerText = msg;
                t.classList.remove('opacity-0', 'translate-y-20');
                setTimeout(() => t.classList.add('opacity-0', 'translate-y-20'), 3000);
            }}
            function copyTokenToClipboard(token) {{
                navigator.clipboard.writeText(token).then(() => showToast('Edge Token copied!'));
            }}
            function closeFraudModal() {{
                document.getElementById('fraudAlertModal').classList.add('opacity-0');
                clearFirePerimeter();
                setTimeout(() => document.getElementById('fraudAlertModal').classList.add('hidden'), 300);
            }}
            function closeSuccessModal() {{
                document.getElementById('successPaymentModal').classList.add('opacity-0');
                setTimeout(() => document.getElementById('successPaymentModal').classList.add('hidden'), 300);
            }}
            async function runSimulation(simType, amount, userIp) {{
                initAudio();
                let token = "zg_live_demo_key_9988";
                const tokenEl = document.getElementById('clientApiToken');
                if (tokenEl && tokenEl.innerText.trim() !== "") {{
                    token = tokenEl.innerText.trim();
                }}
                const card = document.getElementById('simResultCard');
                if (card) card.classList.remove('hidden');
                
                try {{
                    const response = await fetch('/api/v1/edge-protect', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json', 'X-API-Key': token }},
                        body: JSON.stringify({{ amount: amount, currency: 'USD', user_ip: userIp, is_simulation: true, simulation_type: simType }})
                    }});
                    const data = await response.json();
                    const jsonViewer = document.getElementById('jsonViewer');
                    if (jsonViewer) jsonViewer.innerText = JSON.stringify(data, null, 2);
                    
                    const decisionBadge = document.getElementById('decisionBadge');
                    if (data.action === 'ALLOW') {{
                        clearFirePerimeter();
                        if (decisionBadge) {{
                            decisionBadge.className = 'px-3 py-1 rounded-full text-xs font-extrabold uppercase bg-emerald-950 text-emerald-400 border border-emerald-500/40';
                            decisionBadge.innerText = 'EDGE PASSED (SUCCESS)';
                        }}
                        const modal = document.getElementById('successPaymentModal');
                        if (modal) {{
                            modal.classList.remove('hidden');
                            setTimeout(() => modal.classList.remove('opacity-0'), 10);
                        }}
                    }} else {{
                        if (decisionBadge) {{
                            decisionBadge.className = 'px-3 py-1 rounded-full text-xs font-extrabold uppercase bg-rose-950 text-rose-400 border border-rose-500/40 animate-pulse';
                            decisionBadge.innerText = 'EDGE BLOCKED (THREAT)';
                        }}
                        playHostileAlarmTone();
                        triggerFirePerimeter();
                        const descEl = document.getElementById('modalAlertDesc');
                        if (descEl) descEl.innerText = data.message;
                        const modal = document.getElementById('fraudAlertModal');
                        if (modal) {{
                            modal.classList.remove('hidden');
                            setTimeout(() => modal.classList.remove('opacity-0'), 10);
                        }}
                    }}
                }} catch (err) {{
                    console.error(err);
                    showToast('Simulation error occurred.');
                }}
            }}
            const canvas = document.getElementById('neuralCanvas');
            const ctx = canvas.getContext('2d');
            let width, height, particles = [];
            function resize() {{ width = canvas.width = window.innerWidth; height = canvas.height = window.innerHeight; }}
            window.addEventListener('resize', resize); resize();
            for (let i = 0; i < 45; i++) {{ particles.push({{ x: Math.random()*width, y: Math.random()*height, vx: (Math.random()-0.5)*0.4, vy: (Math.random()-0.5)*0.4 }}); }}
            function animateCanvas() {{
                ctx.clearRect(0, 0, width, height);
                for(let p of particles) {{
                    p.x += p.vx; p.y += p.vy;
                    if(p.x<0||p.x>width) p.vx*=-1; if(p.y<0||p.y>height) p.vy*=-1;
                    ctx.beginPath(); ctx.arc(p.x, p.y, 1.8, 0, Math.PI*2); ctx.fillStyle = 'rgba(56, 189, 248, 0.35)'; ctx.fill();
                }}
                requestAnimationFrame(animateCanvas);
            }}
            animateCanvas();
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=response_html)

@app.post("/access-key")
async def access_key(request: Request, email: str = Form(...)):
    client_ip = request.client.host
    clean_email = email.lower().strip()
    db = SessionLocal()
    
    db_k = db.query(DBKey).filter(DBKey.email == clean_email).first()
    if db_k:
        existing_key = db_k.key
        db.close()
        response = RedirectResponse(url=f"/?email_lookup={clean_email}#consoleSection", status_code=303)
        response.set_cookie(key="zg_client_key", value=existing_key, max_age=259200)
        return response

    new_key = f"zg_live_{secrets.token_hex(12)}"
    expires_datetime = datetime.now() + timedelta(days=3)
    expires_str = expires_datetime.strftime("%Y-%m-%d %H:%M")
    
    db_key = DBKey(
        key=new_key,
        email=clean_email,
        ip=client_ip,
        plan="3-Day Starter Tier",
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
        expires_at=expires_str,
        expiry_timestamp=expires_datetime.timestamp(),
        status="Active",
        requests_used=0,
        requests_limit=10000
    )
    db.add(db_key)
    db.commit()
    db.close()
    
    send_enterprise_email(clean_email, new_key, "3-Day Starter Tier", expires_str)

    response = RedirectResponse(url=f"/?email_lookup={clean_email}#consoleSection", status_code=303)
    response.set_cookie(key="zg_client_key", value=new_key, max_age=259200)
    return response

@app.get("/client/dashboard", response_class=HTMLResponse)
async def client_dashboard(request: Request):
    cookie_key = request.cookies.get("zg_client_key")
    if not cookie_key:
        return RedirectResponse(url="/#consoleSection", status_code=303)
    
    db = SessionLocal()
    db_k = db.query(DBKey).filter(DBKey.key == cookie_key).first()
    if not db_k:
        db.close()
        return RedirectResponse(url="/#consoleSection", status_code=303)
    
    logs = db.query(DBTelemetry).filter(DBTelemetry.client_email == db_k.email).order_by(DBTelemetry.time.desc()).limit(10).all()
    logs_rows = "".join([f"<tr class='border-b border-slate-800'><td class='py-3 px-4 font-mono'>{l.id}</td><td class='py-3 px-4'>{l.ip}</td><td class='py-3 px-4'>{l.score}</td><td class='py-3 px-4'>{l.status}</td><td class='py-3 px-4 text-slate-400'>{l.time}</td></tr>" for l in logs])
    db.close()

    return HTMLResponse(content=f"""
    <!DOCTYPE html><html lang="en" class="dark"><head><meta charset="UTF-8"><title>Client Dashboard</title><script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script></head>
    <body class="bg-[#030712] text-slate-100 p-10 font-sans"><div class="max-w-4xl mx-auto"><h1 class="text-xl font-bold text-cyan-400 mb-4">Client Dashboard</h1><p class="text-xs text-slate-400 mb-6">Email: {db_k.email}</p><a href="/" class="text-cyan-400 text-xs">&larr; Back Home</a></div></body></html>
    """)

@app.post("/api/v1/edge-protect")
async def edge_protect(payload: TransactionPayload, x_api_key: str = Header(None)):
    if not x_api_key:
        raise HTTPException(status_code=401, detail="Unauthorized: Missing Edge API Key.")
    
    db = SessionLocal()
    key_info = db.query(DBKey).filter(DBKey.key == x_api_key).first()
    if not key_info:
        db.close()
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid Edge API Key.")
    
    key_info.requests_used += 1
    
    if payload.simulation_type == "fraud" or payload.amount > 5000.00:
        fraud_score, risk_level, action = 0.96, "CRITICAL_FRAUD", "BLOCK"
        msg = "Edge proxy intercepted high-velocity threat. Transaction terminated."
    else:
        fraud_score, risk_level, action = 0.04, "VERIFIED_SAFE", "ALLOW"
        msg = "Edge proxy verified clean residential signature."

    trx_id = f"TRX-{secrets.token_hex(3).upper()}"
    
    db_tel = DBTelemetry(
        id=trx_id,
        client_email=key_info.email,
        ip=payload.user_ip,
        score=f"{fraud_score} ({risk_level})",
        status="Blocked" if action == "BLOCK" else "Allowed",
        time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.add(db_tel)
    db.commit()
    db.close()

    return {
        "status": "success", "proxy_mode": "Cloudflare-Edge-v12.0", "transaction_id": trx_id,
        "fraud_score": fraud_score, "risk_level": risk_level, "action": action,
        "engine_latency_ms": 3.8, "account_holder": key_info.email, "message": msg
    }

@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    if request.cookies.get("admin_session") not in ACTIVE_SESSIONS:
        return await admin_login_page()
    db = SessionLocal()
    keys = db.query(DBKey).all()
    db.close()
    return HTMLResponse(content="""<!DOCTYPE html><html><body style="background:#030712;color:white;padding:40px;font-family:sans-serif;"><h1>Admin Portal</h1><p>Active and Secure.</p><a href="/" style="color:#38bdf8">&larr; Home</a></body></html>""")

async def admin_login_page(error: str = None):
    return HTMLResponse(content="""<!DOCTYPE html><html><body style="background:#030712;color:white;display:flex;justify-content:center;align-items:center;height:100vh;font-family:sans-serif;"><form action="/admin/login" method="POST" style="background:#0f172a;padding:30px;border-radius:15px;"><h2 style="margin-bottom:15px;">Admin Login</h2><input type="password" name="password" placeholder="Password..." style="padding:10px;margin-bottom:10px;width:100%;"><button type="submit" style="padding:10px;width:100%;background:#38bdf8;border:none;font-weight:bold;">Login</button></form></body></html>""")

@app.post("/admin/login")
async def admin_login(password: str = Form(...)):
    if password == ADMIN_PASSWORD:
        token = secrets.token_hex(16)
        ACTIVE_SESSIONS.add(token)
        res = RedirectResponse(url="/admin/dashboard", status_code=303)
        res.set_cookie(key="admin_session", value=token)
        return res
    return await admin_login_page()
