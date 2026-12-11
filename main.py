from datetime import datetime, timedelta
import hashlib
import ipaddress
import secrets
from typing import Dict, List, Optional
from fastapi import FastAPI, Form, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

app = FastAPI(
    title="ZEAL-GRID™ FraudShield Enterprise",
    description="Sovereign AI Heuristics & Freemium API Gateway",
    version="3.0.0",
)

# In-Memory Databases (For production, connect to PostgreSQL/MongoDB)
API_KEYS_DB: Dict[str, dict] = {}  # key -> {email, expiry, tier, ip}
IP_TRIAL_TRACKER: Dict[str, str] = (
    string_ip_or_device -> api_key
)  # ip -> key
AUDIT_LOGS: List[dict] = []

# Admin Master Password (Change if needed)
ADMIN_PASSWORD = "shahbaz999"


# --- MODELS ---
class FraudCheckRequest(BaseModel):
    api_key: str
    user_id: str
    amount: float
    location: str
    device_type: str


# --- HELPER: GET CLIENT IP ---
def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "127.0.0.1"


# ==========================================
# 1. PUBLIC UNIFIED DASHBOARD (ROOT "/")
# ==========================================
@app.get("/", response_class=HTMLResponse)
def public_dashboard(request: Request):
    client_ip = get_client_ip(request)
    existing_key = IP_TRIAL_TRACKER.get(client_ip)

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>ZEAL-GRID™ FraudShield - AI Risk Intelligence</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&display=swap" rel="stylesheet">
        <style>
            body {{ font-family: 'Space Grotesk', sans-serif; background-color: #0b0f19; color: #f3f4f6; }}
            .glass {{ background: rgba(17, 24, 39, 0.7); backdrop-filter: blur(12px); border: 1px solid rgba(255, 255, 255, 0.1); }}
        </style>
    </head>
    <body class="min-h-screen p-4 md:p-8">
        <div class="max-w-6xl mx-auto space-y-6">
            
            <!-- Header -->
            <div class="glass p-6 rounded-2xl flex flex-col md:flex-row justify-between items-center shadow-2xl">
                <div>
                    <h1 class="text-3xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">ZEAL-GRID™ FraudShield</h1>
                    <p class="text-xs text-gray-400 mt-1">Principal Architect: Shaikh Shahbaz | Enterprise AI Heuristics</p>
                </div>
                <div class="mt-4 md:mt-0 flex gap-3">
                    <a href="#tester" class="px-4 py-2 bg-blue-600 hover:bg-blue-500 rounded-xl text-sm font-semibold transition">Live Engine</a>
                    <a href="#pricing" class="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 rounded-xl text-sm font-semibold transition">Pricing & Wallets</a>
                    <a href="/admin" target="_blank" class="px-4 py-2 bg-purple-600 hover:bg-purple-500 rounded-xl text-sm font-semibold transition">Admin Portal</a>
                </div>
            </div>

            <!-- Trial Banner / Generator -->
            <div class="glass p-6 rounded-2xl border-cyan-500/30">
                <h2 class="text-xl font-bold text-cyan-400 mb-2">🎁 Get Your Free 3-Day Enterprise API Key</h2>
                <p class="text-sm text-gray-300 mb-4">Every unique network/device gets 1 instant free trial. No credit card required.</p>
                
                <div id="trial-box">
                    {"<div class='p-4 bg-emerald-950/50 border border-emerald-500/40 rounded-xl text-emerald-300 text-sm'><strong>Active Trial Key for your IP (" + client_ip + "):</strong> <code class='bg-black/50 px-2 py-1 rounded text-cyan-300'>" + existing_key + "</code> (Copy this to test below)</div>" if existing_key else """
                    <form onclaim id="trial-form" class="flex flex-col sm:flex-row gap-3">
                        <input type="email" id="trial-email" placeholder="Enter your business email" required class="flex-1 bg-black/40 border border-white/10 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-cyan-500">
                        <button type="submit" class="px-6 py-2.5 bg-cyan-500 hover:bg-cyan-400 text-black font-bold rounded-xl text-sm transition">Generate Free API Key</button>
                    </form>
                    <div id="trial-result" class="mt-3"></div>
                    """}
                </div>
            </div>

            <!-- Main Workspace Tabs -->
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6" id="tester">
                
                <!-- Fraud Tester Panel -->
                <div class="glass p-6 rounded-2xl lg:col-span-1 space-y-4">
                    <h3 class="text-lg font-bold text-cyan-300">⚡ Test Transaction API</h3>
                    <form id="fraud-form" class="space-y-3">
                        <div>
                            <label class="text-xs text-gray-400">API KEY</label>
                            <input type="text" id="api_key" value="{existing_key if existing_key else ''}" placeholder="Paste your API key" required class="w-full bg-black/40 border border-white/10 rounded-xl p-2.5 text-sm focus:outline-none focus:border-cyan-500">
                        </div>
                        <div>
                            <label class="text-xs text-gray-400">USER ID</label>
                            <input type="text" id="user_id" value="USER_SHAIKH_99" required class="w-full bg-black/40 border border-white/10 rounded-xl p-2.5 text-sm focus:outline-none focus:border-cyan-500">
                        </div>
                        <div>
                            <label class="text-xs text-gray-400">AMOUNT ($)</label>
                            <input type="number" id="amount" value="7500.00" required class="w-full bg-black/40 border border-white/10 rounded-xl p-2.5 text-sm focus:outline-none focus:border-cyan-500">
                        </div>
                        <div>
                            <label class="text-xs text-gray-400">LOCATION</label>
                            <input type="text" id="location" value="Dubai, UAE" required class="w-full bg-black/40 border border-white/10 rounded-xl p-2.5 text-sm focus:outline-none focus:border-cyan-500">
                        </div>
                        <div>
                            <label class="text-xs text-gray-400">DEVICE TYPE</label>
                            <select id="device_type" class="w-full bg-black/40 border border-white/10 rounded-xl p-2.5 text-sm focus:outline-none focus:border-cyan-500">
                                <option>Mobile App</option>
                                <option>Web Browser</option>
                                <option>API Script</option>
                            </select>
                        </div>
                        <button type="submit" class="w-full py-3 bg-gradient-to-r from-cyan-500 to-blue-600 hover:opacity-90 font-bold rounded-xl text-black text-sm transition">RUN FRAUD ANALYSIS</button>
                    </form>
                </div>

                <!-- Analysis Output & Live Audit -->
                <div class="glass p-6 rounded-2xl lg:col-span-2 space-y-6">
                    <div>
                        <h3 class="text-lg font-bold text-cyan-300 mb-3">📊 Analysis Output</h3>
                        <div id="output-box" class="p-6 bg-black/40 border border-white/10 rounded-xl flex items-center justify-between">
                            <div>
                                <p class="text-xs text-gray-400">STATUS</p>
                                <h4 class="text-2xl font-bold text-yellow-400" id="out-status">AWAITING INPUT</h4>
                            </div>
                            <div class="text-right">
                                <p class="text-xs text-gray-400">RISK SCORE</p>
                                <h4 class="text-2xl font-bold text-cyan-400" id="out-score">--</h4>
                            </div>
                        </div>
                    </div>

                    <div>
                        <h3 class="text-lg font-bold text-cyan-300 mb-3">📜 Live Audit Trail</h3>
                        <div class="overflow-x-auto">
                            <table class="w-full text-left text-sm">
                                <thead class="border-b border-white/10 text-gray-400 text-xs">
                                    <tr>
                                        <th class="p-2">TIME</th>
                                        <th class="p-2">USER</th>
                                        <th class="p-2">AMOUNT</th>
                                        <th class="p-2">RISK</th>
                                        <th class="p-2">STATUS</th>
                                    </tr>
                                </thead>
                                <tbody id="audit-table">
                                    <tr><td colspan="5" class="p-4 text-center text-gray-500">No transactions recorded yet in session.</td></tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>

            </div>

            <!-- Pricing & Global Wallets Section -->
            <div id="pricing" class="glass p-8 rounded-2xl space-y-6">
                <div class="text-center max-w-2xl mx-auto">
                    <h2 class="text-2xl font-bold text-white">💎 Upgrade to Unlimited Enterprise Tier</h2>
                    <p class="text-sm text-gray-400 mt-1">Choose your preferred global payment gateway below, pay securely, and send the TXID/Receipt to Shaikh Shahbaz to instantly receive your permanent API key.</p>
                </div>

                <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                    <div class="glass p-6 rounded-xl border-cyan-500/20 text-center space-y-4">
                        <h4 class="font-bold text-cyan-400 text-lg">USD Wallet / Crypto</h4>
                        <p class="text-2xl font-bold">$99<span class="text-xs text-gray-400">/month</span></p>
                        <p class="text-xs text-gray-300 bg-black/40 p-3 rounded-lg font-mono">USDT (TRC20):<br><code>TYbZ...ShahbazVault...99</code></p>
                    </div>
                    <div class="glass p-6 rounded-xl border-blue-500/20 text-center space-y-4">
                        <h4 class="font-bold text-blue-400 text-lg">PayPal Secure</h4>
                        <p class="text-2xl font-bold">$99<span class="text-xs text-gray-400">/month</span></p>
                        <p class="text-xs text-gray-300 bg-black/40 p-3 rounded-lg font-mono">PayPal ID:<br><code>paypal@zealgrid.com</code></p>
                    </div>
                    <div class="glass p-6 rounded-xl border-emerald-500/20 text-center space-y-4">
                        <h4 class="font-bold text-emerald-400 text-lg">UPI / Indian Gateway</h4>
                        <p class="text-2xl font-bold">₹7,999<span class="text-xs text-gray-400">/month</span></p>
                        <p class="text-xs text-gray-300 bg-black/40 p-3 rounded-lg font-mono">UPI ID:<br><code>shahbaz@okaxis</code></p>
                    </div>
                </div>
            </div>

        </div>

        <script>
            // Trial Form Handler
            const trialForm = document.getElementById('trial-form');
            if(trialForm) {{
                trialForm.addEventListener('submit', async (e) => {{
                    e.preventDefault();
                    const email = document.getElementById('trial-email').value;
                    const res = await fetch('/api/claim-trial', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/x-www-form-urlencoded' }},
                        body: 'email=' + encodeURIComponent(email)
                    }});
                    const data = await res.json();
                    if(res.ok) {{
                        document.getElementById('trial-result').innerHTML = `
                            <div class="p-4 bg-emerald-950/60 border border-emerald-500/50 rounded-xl text-emerald-300 text-sm space-y-2">
                                <p><strong>🎉 Success!</strong> ${data.message}</p>
                                <p><strong>Your API Key:</strong> <code class="bg-black/50 px-2 py-1 rounded text-cyan-300">${data.api_key}</code></p>
                                <p class="text-xs text-gray-400">📬 A welcome email has been simulated and sent to <b>${email}</b>.</p>
                            </div>
                        `;
                        document.getElementById('api_key').value = data.api_key;
                    }} else {{
                        document.getElementById('trial-result').innerHTML = `<p class="text-red-400 text-sm">${data.detail}</p>`;
                    }}
                }});
            }}

            // Fraud Form Handler
            document.getElementById('fraud-form').addEventListener('submit', async (e) => {{
                e.preventDefault();
                const payload = {{
                    api_key: document.getElementById('api_key').value,
                    user_id: document.getElementById('user_id').value,
                    amount: parseFloat(document.getElementById('amount').value),
                    location: document.getElementById('location').value,
                    device_type: document.getElementById('device_type').value
                }};

                const res = await fetch('/api/v1/analyze', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify(payload)
                }});
                const data = await res.json();
                if(res.ok) {{
                    document.getElementById('out-status').innerText = data.status;
                    document.getElementById('out-status').className = "text-2xl font-bold " + (data.status === 'BLOCKED' ? 'text-red-500' : data.status === 'REVIEW' ? 'text-yellow-400' : 'text-emerald-400');
                    document.getElementById('out-score').innerText = data.risk_score + '%';

                    // Add to table
                    const table = document.getElementById('audit-table');
                    if(table.innerHTML.includes('No transactions')) table.innerHTML = '';
                    table.insertAdjacentHTML('afterbegin', `
                        <tr class="border-b border-white/5">
                            <td class="p-2 text-xs text-gray-400">${{new Date().toLocaleTimeString()}}</td>
                            <td class="p-2">${{payload.user_id}}</td>
                            <td class="p-2">$${{payload.amount}}</td>
                            <td class="p-2 text-cyan-400">${{data.risk_score}}%</td>
                            <td class="p-2"><span class="px-2 py-1 rounded text-xs font-bold ${{data.status === 'REVIEW' ? 'bg-yellow-500/20 text-yellow-400' : 'bg-emerald-500/20 text-emerald-400'}}">${{data.status}}</span></td>
                        </tr>
                    `);
                }} else {{
                    alert(data.detail);
                }}
            }));
        </script>
    </body>
    </html>
    """


# ==========================================
# 2. CLAIM TRIAL ENDPOINT (IP-TRACKED)
# ==========================================
@app.post("/api/claim-trial")
def claim_trial(request: Request, email: str = Form(...)):
    client_ip = get_client_ip(request)

    if client_ip in IP_TRIAL_TRACKER:
        raise HTTPException(
            status_code=400,
            detail="⚠️ Free trial already claimed from this network/device IP address. Please upgrade to Pro!",
        )

    # Generate Trial API Key
    trial_key = "ZG-TRIAL-" + secrets.token_hex(8)
    expiry = datetime.utcnow() + timedelta(days=3)

    API_KEYS_DB[trial_key] = {
        "email": email,
        "expiry": expiry,
        "tier": "Free Trial (3 Days)",
        "ip": client_ip,
    }
    IP_TRIAL_TRACKER[client_ip] = trial_key

    # Simulated Email Dispatch Notice
    welcome_msg = (
        f"Hello! Your 3-Day Trial Key has been successfully generated."
    )

    return {
        "success": True,
        "api_key": trial_key,
        "message": f"Welcome aboard! Key generated successfully. Valid until {expiry.strftime('%Y-%m-%d %H:%M')} UTC.",
        "simulated_email_sent_to": email,
    }


# ==========================================
# 3. FRAUD ANALYSIS API ENDPOINT
# ==========================================
@app.post("/api/v1/analyze")
def analyze_transaction(data: FraudCheckRequest):
    if data.api_key not in API_KEYS_DB:
        raise HTTPException(
            status_code=401,
            detail="❌ Invalid or expired API Key. Please claim a free trial or purchase a Pro plan.",
        )

    key_info = API_KEYS_DB[data.api_key]
    if (
        "expiry" in key_info
        and datetime.utcnow() > key_info["expiry"]
        and key_info["tier"] != "Enterprise Lifetime"
    ):
        raise HTTPException(
            status_code=403,
            detail="⏳ Your 3-day free trial has expired. Please upgrade via the pricing section.",
        )

    # Heuristic Risk Calculation
    score = 15.0
    if data.amount > 5000:
        score += 45.0
    if "Dubai" in data.location or "HighRisk" in data.location:
        score += 30.0
    if data.device_type == "API Script":
        score += 10.0

    status = (
        "APPROVED" if score < 40 else ("REVIEW" if score < 75 else "BLOCKED")
    )

    AUDIT_LOGS.insert(
        0,
        {
            "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            "user": data.user_id,
            "amount": data.amount,
            "risk": f"{score}%",
            "status": status,
        },
    )

    return {"risk_score": score, "status": status, "currency": "USD"}


# ==========================================
# 4. SOVEREIGN ADMIN PORTAL ("/admin")
# ==========================================
@app.get("/admin", response_class=HTMLResponse)
def admin_login_page():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Admin Fortress - ZEAL-GRID™</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&display=swap" rel="stylesheet">
        <style>body { font-family: 'Space Grotesk', sans-serif; background-color: #05070c; color: #fff; }</style>
    </head>
    <body class="flex items-center justify-center min-h-screen">
        <div class="bg-gray-900 p-8 rounded-2xl border border-white/10 w-full max-w-md shadow-2xl space-y-6">
            <h2 class="text-2xl font-bold text-center text-purple-400">🛡️ Admin Fortress</h2>
            <form action="/admin/dashboard" method="POST" class="space-y-4">
                <div>
                    <label class="text-xs text-gray-400">MASTER PASSWORD</label>
                    <input type="password" name="password" required class="w-full bg-black/50 border border-white/10 rounded-xl p-3 text-sm focus:outline-none focus:border-purple-500 mt-1">
                </div>
                <button type="submit" class="w-full py-3 bg-purple-600 hover:bg-purple-500 font-bold rounded-xl text-sm transition">ACCESS CONTROL ROOM</button>
            </form>
        </div>
    </body>
    </html>
    """


@app.post("/admin/dashboard", response_class=HTMLResponse)
def admin_dashboard(password: str = Form(...)):
    if password != ADMIN_PASSWORD:
        return "<h2 style='color:red; text-align:center; margin-top:20vh;'>Access Denied. Incorrect Master Password!</h2><p style='text-align:center;'><a href='/admin'>Try Again</a></p>"

    keys_html = ""
    for k, v in API_KEYS_DB.items():
        keys_html += f"""
        <tr class="border-b border-white/5">
            <td class="p-3 font-mono text-cyan-400 text-xs">{k}</td>
            <td class="p-3">{v.get('email')}</td>
            <td class="p-3">{v.get('tier')}</td>
            <td class="p-3 font-mono text-xs">{v.get('ip')}</td>
        </tr>
        """

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Sovereign Control Room</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&display=swap" rel="stylesheet">
        <style>body {{ font-family: 'Space Grotesk', sans-serif; background-color: #0b0f19; color: #f3f4f6; }}</style>
    </head>
    <body class="p-8 max-w-6xl mx-auto space-y-6">
        <div class="flex justify-between items-center bg-gray-900 p-6 rounded-2xl border border-white/10">
            <div>
                <h1 class="text-2xl font-bold text-purple-400">👑 Sovereign Admin Control Room</h1>
                <p class="text-xs text-gray-400">Welcome back, Shaikh Shahbaz</p>
            </div>
            <a href="/" class="px-4 py-2 bg-gray-800 hover:bg-gray-700 rounded-xl text-sm font-semibold transition">Logout to Public App</a>
        </div>

        <div class="bg-gray-900 p-6 rounded-2xl border border-white/10 space-y-4">
            <h3 class="text-lg font-bold text-purple-300">🔑 Active Client API Keys & Trials</h3>
            <div class="overflow-x-auto">
                <table class="w-full text-left text-sm">
                    <thead class="border-b border-white/10 text-gray-400 text-xs">
                        <tr>
                            <th class="p-3">API KEY</th>
                            <th class="p-3">CLIENT EMAIL</th>
                            <th class="p-3">TIER</th>
                            <th class="p-3">IP ADDRESS</th>
                        </tr>
                    </thead>
                    <tbody>
                        {keys_html if keys_html else "<tr><td colspan='4' class='p-4 text-center text-gray-500'>No active keys yet.</td></tr>"}
                    </tbody>
                </table>
            </div>
        </div>
    </body>
    </html>
    """
