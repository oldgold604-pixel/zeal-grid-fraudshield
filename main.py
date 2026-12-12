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

# In-Memory Databases
API_KEYS_DB: Dict[str, dict] = {}
IP_TRIAL_TRACKER: Dict[str, str] = {}
AUDIT_LOGS: List[dict] = []

ADMIN_PASSWORD = "shahbaz999"


class FraudCheckRequest(BaseModel):
    api_key: str
    user_id: str
    amount: float
    location: str
    device_type: str


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "127.0.0.1"


@app.get("/", response_class=HTMLResponse)
def public_dashboard(request: Request):
    client_ip = get_client_ip(request)
    existing_key = IP_TRIAL_TRACKER.get(client_ip)

    trial_section_html = ""
    if existing_key:
        trial_section_html = f"""
        <div class='p-4 bg-emerald-950/50 border border-emerald-500/40 rounded-xl text-emerald-300 text-sm'>
            <strong>Active Trial Key for your IP ({client_ip}):</strong> 
            <code class='bg-black/50 px-2 py-1 rounded text-cyan-300'>{existing_key}</code>
        </div>
        """
    else:
        trial_section_html = """
        <form id="trial-form" class="flex flex-col sm:flex-row gap-3">
            <input type="email" id="trial-email" placeholder="Enter your business email" required class="flex-1 bg-black/40 border border-white/10 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:border-cyan-500">
            <button type="submit" class="px-6 py-2.5 bg-cyan-500 hover:bg-cyan-400 text-black font-bold rounded-xl text-sm transition">Generate Free API Key</button>
        </form>
        <div id="trial-result" class="mt-3"></div>
        """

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
            <div class="glass p-6 rounded-2xl flex flex-col md:flex-row justify-between items-center shadow-2xl">
                <div>
                    <h1 class="text-3xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">ZEAL-GRID™ FraudShield</h1>
                    <p class="text-xs text-gray-400 mt-1">Principal Architect: Shaikh Shahbaz | Enterprise AI Heuristics</p>
                </div>
                <div class="mt-4 md:mt-0 flex gap-3">
                    <a href="/admin" target="_blank" class="px-4 py-2 bg-purple-600 hover:bg-purple-500 rounded-xl text-sm font-semibold transition">Admin Portal</a>
                </div>
            </div>
            <div class="glass p-6 rounded-2xl border-cyan-500/30">
                <h2 class="text-xl font-bold text-cyan-400 mb-2">🎁 Get Your Free 3-Day Enterprise API Key</h2>
                <div id="trial-box">{trial_section_html}</div>
            </div>
        </div>
        <script>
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
                        document.getElementById('trial-result').innerHTML = `<p class="text-emerald-400 text-sm">Success! Key: <b>${{data.api_key}}</b></p>`;
                    }} else {{
                        document.getElementById('trial-result').innerHTML = `<p class="text-red-400 text-sm">${{data.detail}}</p>`;
                    }}
                }});
            }}
        </script>
    </body>
    </html>
    """


@app.post("/api/claim-trial")
def claim_trial(request: Request, email: str = Form(...)):
    client_ip = get_client_ip(request)
    if client_ip in IP_TRIAL_TRACKER:
        raise HTTPException(
            status_code=400,
            detail="⚠️ Free trial already claimed from this IP address.",
        )

    trial_key = "ZG-TRIAL-" + secrets.token_hex(8)
    expiry = datetime.utcnow() + timedelta(days=3)

    API_KEYS_DB[trial_key] = {
        "email": email,
        "expiry": expiry,
        "tier": "Free Trial",
        "ip": client_ip,
    }
    IP_TRIAL_TRACKER[client_ip] = trial_key
    return {"success": True, "api_key": trial_key}


@app.get("/admin", response_class=HTMLResponse)
def admin_login_page():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head><title>Admin</title><script src="https://cdn.tailwindcss.com"></script></head>
    <body class="bg-black text-white flex items-center justify-center min-h-screen">
        <form action="/admin/dashboard" method="POST" class="bg-gray-900 p-8 rounded-xl space-y-4">
            <h2 class="text-xl font-bold">Admin Login</h2>
            <input type="password" name="password" placeholder="Password" required class="p-2 bg-black border border-gray-700 rounded w-full">
            <button type="submit" class="w-full py-2 bg-purple-600 rounded font-bold">Login</button>
        </form>
    </body>
    </html>
    """


@app.post("/admin/dashboard", response_class=HTMLResponse)
def admin_dashboard(password: str = Form(...)):
    if password != ADMIN_PASSWORD:
        return "<h2 style='color:red; text-align:center;'>Access Denied</h2>"
    return "<h1 style='color:cyan; text-align:center;'>Welcome Sovereign Admin Shaikh Shahbaz! All Systems Green.</h1>"
