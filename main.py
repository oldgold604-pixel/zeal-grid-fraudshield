from fastapi import FastAPI, Form, Request, HTTPException
from fastapi.responses import HTMLResponse
from datetime import datetime, timedelta
import secrets
import uuid

app = FastAPI(title="ZEAL-GRID™ FraudShield", version="2.0.0")

# In-memory storage for enterprise keys and telemetry
API_KEYS_DB = {
    "zg_live_demo_key_9988": {
        "email": "architect@zealgrid.com",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "expires_at": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d %H:%M"),
        "status": "Active"
    }
}

TELEMETRY_LOGS = [
    {"id": "TRX-9012", "ip": "192.168.1.45", "score": "0.94 (HIGH RISK)", "status": "Blocked", "time": "Just now"},
    {"id": "TRX-8831", "ip": "10.0.4.12", "score": "0.12 (SAFE)", "status": "Allowed", "time": "2 mins ago"},
    {"id": "TRX-7749", "ip": "172.16.0.8", "score": "0.89 (HIGH RISK)", "status": "Blocked", "time": "5 mins ago"}
]

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, generated_key: str = None, error: str = None):
    key_display_html = ""
    if generated_key:
        key_display_html = f"""
        <div class="mt-6 p-4 rounded-xl bg-emerald-950/60 border border-emerald-500/50 text-emerald-300 animate-pulse">
            <p class="text-xs uppercase tracking-wider font-semibold">🎉 Enterprise API Key Generated Successfully!</p>
            <div class="mt-2 flex items-center justify-between bg-black/60 px-4 py-2 rounded-lg border border-emerald-500/30">
                <code class="text-emerald-400 font-mono text-sm">{generated_key}</code>
                <span class="text-xs text-emerald-500 bg-emerald-900/40 px-2 py-1 rounded">Valid for 3 Days</span>
            </div>
            <p class="mt-2 text-xs text-gray-400">Save this key securely. You can now integrate our FraudShield API endpoints.</p>
        </div>
        """
    elif error:
        key_display_html = f"""
        <div class="mt-6 p-4 rounded-xl bg-rose-950/60 border border-rose-500/50 text-rose-300">
            <p class="text-xs uppercase tracking-wider font-semibold">⚠️ Error</p>
            <p class="mt-1 text-sm">{error}</p>
        </div>
        """

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en" class="dark">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>ZEAL-GRID™ FraudShield | Enterprise AI Heuristics</title>
        <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
        <style>body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}</style>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen selection:bg-cyan-500 selection:text-black">
        
        <!-- Navigation -->
        <nav class="border-b border-slate-800/80 bg-slate-950/80 backdrop-blur-md sticky top-0 z-50">
            <div class="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                <div class="flex items-center space-x-3">
                    <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 to-indigo-600 flex items-center justify-center font-bold text-xl shadow-lg shadow-cyan-500/20">ZG</div>
                    <div>
                        <h1 class="text-lg font-bold tracking-tight bg-gradient-to-r from-cyan-400 to-indigo-400 bg-clip-text text-transparent">ZEAL-GRID™ FraudShield</h1>
                        <p class="text-xs text-slate-400 font-medium">Principal Architect: Shaikh Shahbaz</p>
                    </div>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="/admin/dashboard" class="px-4 py-2 rounded-xl bg-slate-900 border border-slate-700/60 hover:bg-slate-800 text-xs font-semibold text-cyan-400 transition-all shadow-sm">Admin Portal</a>
                </div>
            </div>
        </nav>

        <!-- Hero Section -->
        <section class="max-w-7xl mx-auto px-6 pt-16 pb-12 text-center">
            <div class="inline-flex items-center space-x-2 px-3 py-1.5 rounded-full bg-cyan-950/80 border border-cyan-500/30 text-cyan-400 text-xs font-semibold mb-6">
                <span class="w-2 h-2 rounded-full bg-cyan-400 animate-ping"></span>
                <span>Next-Gen Enterprise AI Heuristics & Fraud Detection</span>
            </div>
            <h2 class="text-4xl md:text-6xl font-extrabold tracking-tight max-w-4xl mx-auto leading-tight">
                Stop Financial Fraud in <span class="bg-gradient-to-r from-cyan-400 via-teal-300 to-indigo-400 bg-clip-text text-transparent">Milliseconds</span> with Autonomous AI.
            </h2>
            <p class="mt-6 text-slate-400 text-lg max-w-2xl mx-auto font-normal">
                ZEAL-GRID™ uses advanced neural pattern recognition, device fingerprinting, and real-time velocity checks to secure modern digital transactions.
            </p>

            <!-- Free Trial Key Generator Box -->
            <div class="mt-10 max-w-xl mx-auto p-6 rounded-2xl bg-gradient-to-b from-slate-900 to-slate-900/60 border border-slate-800 shadow-2xl relative overflow-hidden">
                <div class="absolute -right-12 -top-12 w-32 h-32 bg-cyan-500/10 rounded-full blur-2xl"></div>
                <div class="text-left mb-4 flex items-center space-x-2">
                    <span class="text-xl">🎁</span>
                    <h3 class="font-bold text-sm tracking-wide text-slate-200">Get Your Free 3-Day Enterprise API Key</h3>
                </div>
                <form action="/generate-key" method="POST" class="flex flex-col sm:flex-row gap-3">
                    <input type="email" name="email" required placeholder="Enter your business email..." class="flex-1 bg-slate-950 border border-slate-700/80 rounded-xl px-4 py-3 text-sm text-slate-200 focus:outline-none focus:border-cyan-500 transition-colors">
                    <button type="submit" class="px-6 py-3 rounded-xl bg-gradient-to-r from-cyan-500 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 text-black font-bold text-sm transition-all shadow-lg shadow-cyan-500/25 cursor-pointer">Generate Free API Key</button>
                </form>
                {key_display_html}
            </div>
        </section>

        <!-- Features Grid -->
        <section class="max-w-7xl mx-auto px-6 py-16 border-t border-slate-900">
            <div class="text-center mb-12">
                <h3 class="text-xs uppercase tracking-widest text-cyan-400 font-bold mb-2">Architectural Superiority</h3>
                <h2 class="text-3xl font-bold tracking-tight">How ZEAL-GRID Protects Your Business</h2>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
                <div class="p-8 rounded-2xl bg-slate-900/40 border border-slate-800/80 hover:border-cyan-500/50 transition-all group">
                    <div class="w-12 h-12 rounded-xl bg-cyan-950 border border-cyan-500/30 flex items-center justify-center text-cyan-400 text-xl font-bold mb-6 group-hover:scale-110 transition-transform">⚡</div>
                    <h4 class="text-lg font-bold text-slate-200 mb-2">Sub-10ms Velocity Checks</h4>
                    <p class="text-sm text-slate-400 leading-relaxed">Lightning-fast heuristic evaluation pipelines engineered to inspect payment payloads without adding latency to user checkouts.</p>
                </div>
                <div class="p-8 rounded-2xl bg-slate-900/40 border border-slate-800/80 hover:border-indigo-500/50 transition-all group">
                    <div class="w-12 h-12 rounded-xl bg-indigo-950 border border-indigo-500/30 flex items-center justify-center text-indigo-400 text-xl font-bold mb-6 group-hover:scale-110 transition-transform">🛡️</div>
                    <h4 class="text-lg font-bold text-slate-200 mb-2">Autonomous Neural Heuristics</h4>
                    <p class="text-sm text-slate-400 leading-relaxed">Continuous behavioral anomaly detection that automatically adapts to newly emerged vector attacks and fraudulent syndicates.</p>
                </div>
                <div class="p-8 rounded-2xl bg-slate-900/40 border border-slate-800/80 hover:border-teal-500/50 transition-all group">
                    <div class="w-12 h-12 rounded-xl bg-teal-950 border border-teal-500/30 flex items-center justify-center text-teal-400 text-xl font-bold mb-6 group-hover:scale-110 transition-transform">📊</div>
                    <h4 class="text-lg font-bold text-slate-200 mb-2">Command Center Telemetry</h4>
                    <p class="text-sm text-slate-400 leading-relaxed">Granular oversight dashboards providing instant insights into blocked transaction signatures, risk scores, and audit trails.</p>
                </div>
            </div>
        </section>

        <!-- Footer -->
        <footer class="border-t border-slate-900 py-8 text-center text-xs text-slate-500">
            <p>&copy; {datetime.now().year} ZEAL-GRID™ FraudShield. Built under Principal Architect Shaikh Shahbaz.</p>
        </footer>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.post("/generate-key", response_class=HTMLResponse)
async def generate_key(email: str = Form(...)):
    if not email or "@" not in email:
        return await home(None, error="Please provide a valid business email address.")
    
    new_key = f"zg_live_{secrets.token_hex(12)}"
    API_KEYS_DB[new_key] = {
        "email": email,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "expires_at": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d %H:%M"),
        "status": "Active"
    }
    return await home(None, generated_key=new_key)

@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard():
    keys_rows = ""
    for k, v in API_KEYS_DB.items():
        keys_rows += f"""
        <tr class="border-b border-slate-800 hover:bg-slate-900/40 transition-colors">
            <td class="py-4 px-6 font-mono text-xs text-cyan-400">{k}</td>
            <td class="py-4 px-6 text-sm text-slate-300">{v['email']}</td>
            <td class="py-4 px-6 text-xs text-slate-400">{v['created_at']}</td>
            <td class="py-4 px-6 text-xs text-slate-400">{v['expires_at']}</td>
            <td class="py-4 px-6"><span class="px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-950 text-emerald-400 border border-emerald-500/30">{v['status']}</span></td>
        </tr>
        """

    telemetry_rows = ""
    for t in TELEMETRY_LOGS:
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
        <title>Admin Command Center | ZEAL-GRID™ FraudShield</title>
        <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
        <style>body {{ font-family: 'Plus Jakarta Sans', sans-serif; }}</style>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen">
        
        <!-- Header -->
        <nav class="border-b border-slate-800 bg-slate-950/80 backdrop-blur-md sticky top-0 z-50">
            <div class="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                <div class="flex items-center space-x-3">
                    <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-rose-500 to-indigo-600 flex items-center justify-center font-bold text-xl shadow-lg shadow-rose-500/20">ZG</div>
                    <div>
                        <h1 class="text-lg font-bold tracking-tight text-white">Sovereign Admin Portal</h1>
                        <p class="text-xs text-rose-400 font-semibold">Authorized: Shaikh Shahbaz</p>
                    </div>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="/" class="px-4 py-2 rounded-xl bg-slate-900 border border-slate-700 hover:bg-slate-800 text-xs font-semibold text-slate-300 transition-all">← Back to Landing</a>
                </div>
            </div>
        </nav>

        <!-- Main Content -->
        <main class="max-w-7xl mx-auto px-6 py-10">
            
            <!-- Metrics Row -->
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
                <div class="p-6 rounded-2xl bg-slate-900/60 border border-slate-800">
                    <p class="text-xs text-slate-400 uppercase font-semibold">Active Enterprise Keys</p>
                    <h3 class="text-3xl font-extrabold text-cyan-400 mt-2">{len(API_KEYS_DB)}</h3>
                </div>
                <div class="p-6 rounded-2xl bg-slate-900/60 border border-slate-800">
                    <p class="text-xs text-slate-400 uppercase font-semibold">Blocked Threats (24h)</p>
                    <h3 class="text-3xl font-extrabold text-rose-400 mt-2">1,428</h3>
                </div>
                <div class="p-6 rounded-2xl bg-slate-900/60 border border-slate-800">
                    <p class="text-xs text-slate-400 uppercase font-semibold">System Health</p>
                    <h3 class="text-3xl font-extrabold text-emerald-400 mt-2">100% Green</h3>
                </div>
            </div>

            <!-- Manual Key Generation Form Card -->
            <div class="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 mb-10">
                <h3 class="font-bold text-sm text-slate-200 mb-4 flex items-center space-x-2">
                    <span>⚡</span>
                    <span>Manual Enterprise Key Generation</span>
                </h3>
                <form action="/admin/generate-manual-key" method="POST" class="flex flex-col sm:flex-row gap-3">
                    <input type="email" name="admin_email" required placeholder="Client business email..." class="flex-1 bg-slate-950 border border-slate-700 rounded-xl px-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-cyan-500">
                    <button type="submit" class="px-5 py-2.5 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-black font-bold text-xs transition-all cursor-pointer">Generate Key Now</button>
                </form>
            </div>

            <!-- Active API Keys Table -->
            <div class="mb-12">
                <h3 class="text-lg font-bold text-slate-200 mb-4">Issued Enterprise API Keys</h3>
                <div class="rounded-2xl border border-slate-800 overflow-hidden bg-slate-900/40">
                    <table class="w-full text-left border-collapse">
                        <thead>
                            <tr class="border-b border-slate-800 bg-slate-900/80 text-xs uppercase tracking-wider text-slate-400 font-semibold">
                                <th class="py-4 px-6">API Key</th>
                                <th class="py-4 px-6">Client Email</th>
                                <th class="py-4 px-6">Created</th>
                                <th class="py-4 px-6">Expires</th>
                                <th class="py-4 px-6">Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            {keys_rows}
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Live Telemetry Logs Table -->
            <div>
                <h3 class="text-lg font-bold text-slate-200 mb-4">Live Heuristic Telemetry Logs</h3>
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
                        <tbody>
                            {telemetry_rows}
                        </tbody>
                    </table>
                </div>
            </div>

        </main>
    </body>
    </html>
    """
    return HTMLResponse(content=dashboard_html)

@app.post("/admin/generate-manual-key", response_class=HTMLResponse)
async def admin_generate_manual_key(admin_email: str = Form(...)):
    if admin_email and "@" in admin_email:
        new_key = f"zg_live_{secrets.token_hex(12)}"
        API_KEYS_DB[new_key] = {
            "email": admin_email,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "expires_at": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d %H:%M"),
            "status": "Active"
        }
    return await admin_dashboard()
