from datetime import datetime
import sqlite3
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse

# Initialize FastAPI Enterprise Beast
app = FastAPI(
    title="ZEAL-GRID™ FraudShield Enterprise",
    description=(
        "Next-Gen AI & Heuristic Fraud Detection Architecture by Shaikh Shahbaz"
    ),
    version="3.0.0",
)

# SQLite Database Setup for Audit Trail
DB_NAME = "fraud_audit.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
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
    conn.commit()
    conn.close()


init_db()

# Master Professional HTML Template (Zero External Template Engine Dependency)
def get_html_page(result_html="", history_rows=""):
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ZEAL-GRID™ FraudShield Enterprise</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-950 text-slate-100 font-sans min-h-screen">
    <div class="max-w-6xl mx-auto px-4 py-10">
        <!-- Header -->
        <header class="flex justify-between items-center mb-10 border-b border-slate-800 pb-5">
            <div>
                <h1 class="text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-600">ZEAL-GRID™ FraudShield</h1>
                <p class="text-sm text-slate-400">Architected by Shaikh Shahbaz | Powered by Enterprise Heuristics</p>
            </div>
            <span class="px-3 py-1 bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 rounded-full text-xs font-semibold uppercase tracking-wider">System Online ⚡</span>
        </header>

        <!-- Main Dashboard Grid -->
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <!-- Form Card -->
            <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-2xl lg:col-span-1">
                <h2 class="text-xl font-bold mb-4 text-cyan-400">Evaluate Transaction</h2>
                <form action="/check" method="POST" class="space-y-4">
                    <div>
                        <label class="block text-xs uppercase tracking-wider text-slate-400 mb-1">User ID</label>
                        <input type="text" name="user_id" required value="USER_9981" class="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-100 focus:outline-none focus:border-cyan-500">
                    </div>
                    <div>
                        <label class="block text-xs uppercase tracking-wider text-slate-400 mb-1">Amount ($)</label>
                        <input type="number" step="0.01" name="amount" required value="4500.00" class="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-100 focus:outline-none focus:border-cyan-500">
                    </div>
                    <div>
                        <label class="block text-xs uppercase tracking-wider text-slate-400 mb-1">Location</label>
                        <input type="text" name="location" required value="Dubai, UAE" class="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-100 focus:outline-none focus:border-cyan-500">
                    </div>
                    <div>
                        <label class="block text-xs uppercase tracking-wider text-slate-400 mb-1">Device Type</label>
                        <select name="device" class="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-100 focus:outline-none focus:border-cyan-500">
                            <option value="Mobile">Mobile App</option>
                            <option value="Desktop">Desktop Web</option>
                            <option value="Unknown">Unknown Proxy / VPN</option>
                        </select>
                    </div>
                    <button type="submit" class="w-full bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-slate-950 font-bold py-3 rounded-xl transition duration-200 shadow-lg shadow-cyan-500/20">Run Fraud Analysis</button>
                </form>
            </div>

            <!-- Result & Latest Stats -->
            <div class="lg:col-span-2 space-y-6">
                {result_html}

                <!-- Live Audit Trail Table -->
                <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-2xl">
                    <h3 class="text-lg font-bold mb-4 text-cyan-400">Live Audit History</h3>
                    <div class="overflow-x-auto">
                        <table class="w-full text-left text-sm text-slate-300">
                            <thead class="bg-slate-950 text-xs uppercase text-slate-400 border-b border-slate-800">
                                <tr>
                                    <th class="px-4 py-3">Time</th>
                                    <th class="px-4 py-3">User</th>
                                    <th class="px-4 py-3">Amount</th>
                                    <th class="px-4 py-3">Risk</th>
                                    <th class="px-4 py-3">Status</th>
                                </tr>
                            </thead>
                            <tbody>
                                {history_rows}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
"""


def fetch_history_html():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM transactions ORDER BY id DESC LIMIT 5")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return '<tr><td colspan="5" class="px-4 py-4 text-center text-slate-500">No transactions evaluated yet. Run an analysis!</td></tr>'

    html = ""
    for tx in rows:
        # tx format: (id, user_id, amount, location, device, risk_score, status, timestamp)
        risk_color = (
            "text-rose-400"
            if tx[5] > 70
            else ("text-amber-400" if tx[5] > 40 else "text-emerald-400")
        )
        badge_bg = (
            "bg-rose-500/10 text-rose-400 border border-rose-500/20"
            if tx[6] == "BLOCKED"
            else (
                "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                if tx[6] == "REVIEW"
                else "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
            )
        )
        html += f"""
        <tr class="border-b border-slate-800/50 hover:bg-slate-800/30 transition">
            <td class="px-4 py-3 text-xs text-slate-400">{tx[7]}</td>
            <td class="px-4 py-3 font-medium text-slate-200">{tx[1]}</td>
            <td class="px-4 py-3">${tx[2]:,.2f}</td>
            <td class="px-4 py-3 font-bold {risk_color}">{tx[5]}%</td>
            <td class="px-4 py-3">
                <span class="px-2.5 py-1 rounded-full text-xs font-semibold {badge_bg}">
                    {tx[6]}
                </span>
            </td>
        </tr>
        """
    return html


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    history_rows = fetch_history_html()
    return HTMLResponse(content=get_html_page("", history_rows))


@app.post("/check", response_class=HTMLResponse)
async def check_fraud(
    request: Request,
    user_id: str = Form(...),
    amount: float = Form(...),
    location: str = Form(...),
    device: str = Form(...),
):
    # Advanced Heuristic Risk Engine
    risk_score = 10.0
    if amount > 5000:
        risk_score += 45.0
    elif amount > 1000:
        risk_score += 20.0

    if device == "Unknown":
        risk_score += 35.0

    if "UAE" in location or "Proxy" in location or "VPN" in location:
        risk_score += 15.0

    risk_score = min(round(risk_score, 2), 100.0)

    # Determine Status & Compliance Message
    if risk_score > 70:
        status = "BLOCKED"
        message = "High risk anomaly detected! Transaction automatically flagged and blocked by ZEAL-GRID heuristic engine."
        border_color = "border-rose-500/40 bg-rose-950/10"
        text_color = "text-rose-400"
    elif risk_score > 40:
        status = "REVIEW"
        message = "Moderate risk pattern. Manual compliance audit recommended before final clearance."
        border_color = "border-amber-500/40 bg-amber-950/10"
        text_color = "text-amber-400"
    else:
        status = "APPROVED"
        message = (
            "Transaction passed all security checks successfully. Clean status."
        )
        border_color = "border-emerald-500/40 bg-emerald-950/10"
        text_color = "text-emerald-400"

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Persist Audit Trail to SQLite
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO transactions (user_id, amount, location, device, risk_score, status, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (user_id, amount, location, device, risk_score, status, timestamp),
    )
    conn.commit()
    conn.close()

    # Generate Result Card Component
    result_card = f"""
    <div class="bg-slate-900 border {border_color} rounded-2xl p-6 shadow-2xl animate-fade-in">
        <div class="flex justify-between items-start">
            <div>
                <span class="text-xs uppercase tracking-widest text-slate-400">Analysis Result</span>
                <h3 class="text-2xl font-black mt-1 {text_color}">{status}</h3>
            </div>
            <div class="text-right">
                <span class="text-xs uppercase tracking-widest text-slate-400">Risk Score</span>
                <p class="text-3xl font-black text-slate-100">{risk_score}%</p>
            </div>
        </div>
        <p class="text-sm text-slate-300 mt-4 border-t border-slate-800/60 pt-3">{message}</p>
    </div>
    """

    history_rows = fetch_history_html()
    return HTMLResponse(content=get_html_page(result_card, history_rows))
