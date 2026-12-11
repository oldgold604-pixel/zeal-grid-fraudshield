from datetime import datetime
import io
import sqlite3
from fastapi import FastAPI, Form, Request, Response
from fastapi.responses import HTMLResponse, StreamingResponse

# Initialize Enterprise FraudShield Engine
app = FastAPI(
    title="ZEAL-GRID™ FraudShield Enterprise Ultimate",
    description="Next-Gen Heuristic & Analytics Architecture by Shaikh Shahbaz",
    version="5.0.0",
)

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


def get_analytics_data():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*), SUM(amount), AVG(risk_score) FROM transactions")
    count, total_amt, avg_risk = cursor.fetchone()

    cursor.execute(
        "SELECT COUNT(*) FROM transactions WHERE status = 'BLOCKED'"
    )
    blocked_count = cursor.fetchone()[0]
    conn.close()

    return {
        "total_tx": count or 0,
        "total_amount": total_amt or 0.0,
        "avg_risk": round(avg_risk or 0.0, 1),
        "blocked_count": blocked_count or 0,
    }


def get_html_page(result_html="", history_rows=""):
    stats = get_analytics_data()
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ZEAL-GRID™ FraudShield Enterprise Ultimate</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        .glass-card {{
            background: rgba(15, 23, 42, 0.75);
            backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.08);
        }}
        .glow-cyan {{
            box-shadow: 0 0 25px rgba(6, 182, 212, 0.15);
        }}
    </style>
</head>
<body class="bg-[#030712] text-slate-100 font-sans min-h-screen selection:bg-cyan-500 selection:text-slate-950">
    <div class="max-w-7xl mx-auto px-4 py-8">
        
        <!-- Top Navigation / Header -->
        <header class="glass-card rounded-2xl p-6 mb-8 flex flex-col md:flex-row justify-between items-center gap-4 glow-cyan">
            <div class="flex items-center space-x-4">
                <div class="w-12 h-12 rounded-xl bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center font-black text-xl text-slate-950 shadow-lg shadow-cyan-500/30">ZG</div>
                <div>
                    <h1 class="text-2xl font-black tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 via-sky-300 to-blue-500">ZEAL-GRID™ FraudShield</h1>
                    <p class="text-xs text-slate-400 font-medium">Principal Architect: <span class="text-cyan-400">Shaikh Shahbaz</span> | Enterprise AI Heuristics</p>
                </div>
            </div>
            <div class="flex items-center gap-3">
                <a href="/export" class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-xl text-xs font-bold transition flex items-center gap-2">
                    📥 Export CSV Audit
                </a>
                <span class="px-3.5 py-1.5 bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 rounded-full text-xs font-bold flex items-center gap-1.5">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span> SYSTEM LIVE
                </span>
            </div>
        </header>

        <!-- Analytics Metric Cards -->
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            <div class="glass-card rounded-2xl p-5 border-l-4 border-l-cyan-500">
                <p class="text-xs font-bold text-slate-400 uppercase tracking-wider">Total Evaluated</p>
                <h3 class="text-3xl font-black mt-2 text-slate-100">{stats['total_tx']}</h3>
            </div>
            <div class="glass-card rounded-2xl p-5 border-l-4 border-l-blue-500">
                <p class="text-xs font-bold text-slate-400 uppercase tracking-wider">Total Volume</p>
                <h3 class="text-3xl font-black mt-2 text-slate-100">${stats['total_amount']:,.2f}</h3>
            </div>
            <div class="glass-card rounded-2xl p-5 border-l-4 border-l-rose-500">
                <p class="text-xs font-bold text-slate-400 uppercase tracking-wider">Blocked Threats</p>
                <h3 class="text-3xl font-black mt-2 text-rose-400">{stats['blocked_count']}</h3>
            </div>
            <div class="glass-card rounded-2xl p-5 border-l-4 border-l-amber-500">
                <p class="text-xs font-bold text-slate-400 uppercase tracking-wider">Average Risk Score</p>
                <h3 class="text-3xl font-black mt-2 text-amber-400">{stats['avg_risk']}%</h3>
            </div>
        </div>

        <!-- Main Grid -->
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <!-- Form Input Panel -->
            <div class="glass-card rounded-2xl p-6 lg:col-span-1 shadow-2xl">
                <h2 class="text-lg font-bold mb-5 text-cyan-400 flex items-center gap-2">🛡️ Evaluate Transaction</h2>
                <form action="/check" method="POST" class="space-y-4">
                    <div>
                        <label class="block text-xs uppercase tracking-wider text-slate-400 font-semibold mb-1.5">User ID</label>
                        <input type="text" name="user_id" required value="USER_SHAIKH_99" class="w-full bg-slate-950/80 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-100 focus:outline-none focus:border-cyan-500 transition text-sm">
                    </div>
                    <div>
                        <label class="block text-xs uppercase tracking-wider text-slate-400 font-semibold mb-1.5">Amount ($)</label>
                        <input type="number" step="0.01" name="amount" required value="7500.00" class="w-full bg-slate-950/80 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-100 focus:outline-none focus:border-cyan-500 transition text-sm">
                    </div>
                    <div>
                        <label class="block text-xs uppercase tracking-wider text-slate-400 font-semibold mb-1.5">Location</label>
                        <input type="text" name="location" required value="Dubai, UAE" class="w-full bg-slate-950/80 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-100 focus:outline-none focus:border-cyan-500 transition text-sm">
                    </div>
                    <div>
                        <label class="block text-xs uppercase tracking-wider text-slate-400 font-semibold mb-1.5">Device Type</label>
                        <select name="device" class="w-full bg-slate-950/80 border border-slate-800 rounded-xl px-4 py-2.5 text-slate-100 focus:outline-none focus:border-cyan-500 transition text-sm">
                            <option value="Mobile">Mobile App</option>
                            <option value="Desktop">Desktop Web</option>
                            <option value="Unknown">Unknown / VPN Proxy</option>
                        </select>
                    </div>
                    <button type="submit" class="w-full bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-slate-950 font-black py-3 rounded-xl transition duration-200 shadow-lg shadow-cyan-500/25 tracking-wide text-sm mt-2">RUN FRAUD ANALYSIS</button>
                </form>
            </div>

            <!-- Results & Audit Trail -->
            <div class="lg:col-span-2 space-y-6">
                {result_html}

                <!-- Audit History Table -->
                <div class="glass-card rounded-2xl p-6 shadow-2xl">
                    <h3 class="text-lg font-bold mb-4 text-cyan-400 flex items-center gap-2">📊 Live Audit Trail</h3>
                    <div class="overflow-x-auto">
                        <table class="w-full text-left text-sm text-slate-300">
                            <thead class="bg-slate-950/80 text-xs uppercase text-slate-400 border-b border-slate-800">
                                <tr>
                                    <th class="px-4 py-3">Timestamp</th>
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
    cursor.execute("SELECT * FROM transactions ORDER BY id DESC LIMIT 6")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return '<tr><td colspan="5" class="px-4 py-6 text-center text-slate-500">No transactions recorded yet. Run analysis above!</td></tr>'

    html = ""
    for tx in rows:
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
        <tr class="border-b border-slate-800/40 hover:bg-slate-800/20 transition">
            <td class="px-4 py-3.5 text-xs text-slate-400">{tx[7]}</td>
            <td class="px-4 py-3.5 font-semibold text-slate-200">{tx[1]}</td>
            <td class="px-4 py-3.5 font-medium">${tx[2]:,.2f}</td>
            <td class="px-4 py-3.5 font-black {risk_color}">{tx[5]}%</td>
            <td class="px-4 py-3.5">
                <span class="px-2.5 py-1 rounded-full text-xs font-bold {badge_bg}">
                    {tx[6]}
                </span>
            </td>
        </tr>
        """
    return html


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return HTMLResponse(content=get_html_page("", fetch_history_html()))


@app.post("/check", response_class=HTMLResponse)
async def check_fraud(
    request: Request,
    user_id: str = Form(...),
    amount: float = Form(...),
    location: str = Form(...),
    device: str = Form(...),
):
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

    if risk_score > 70:
        status = "BLOCKED"
        message = "High risk behavioral anomaly detected! Transaction intercepted by ZEAL-GRID engine."
        border_color = "border-rose-500/40 bg-rose-950/10"
        text_color = "text-rose-400"
    elif risk_score > 40:
        status = "REVIEW"
        message = (
            "Suspicious pattern identified. Manual compliance review queued."
        )
        border_color = "border-amber-500/40 bg-amber-950/10"
        text_color = "text-amber-400"
    else:
        status = "APPROVED"
        message = "Transaction cleared all security gates successfully."
        border_color = "border-emerald-500/40 bg-emerald-950/10"
        text_color = "text-emerald-400"

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO transactions (user_id, amount, location, device, risk_score, status, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (user_id, amount, location, device, risk_score, status, timestamp),
    )
    conn.commit()
    conn.close()

    result_card = f"""
    <div class="glass-card border {border_color} rounded-2xl p-6 shadow-2xl">
        <div class="flex justify-between items-start">
            <div>
                <span class="text-xs uppercase tracking-widest text-slate-400 font-bold">Analysis Output</span>
                <h3 class="text-3xl font-black mt-1 {text_color}">{status}</h3>
            </div>
            <div class="text-right">
                <span class="text-xs uppercase tracking-widest text-slate-400 font-bold">Risk Score</span>
                <p class="text-3xl font-black text-slate-100">{risk_score}%</p>
            </div>
        </div>
        <p class="text-sm text-slate-300 mt-4 border-t border-slate-800/60 pt-3">{message}</p>
    </div>
    """

    return HTMLResponse(
        content=get_html_page(result_card, fetch_history_html())
    )


@app.get("/export")
async def export_csv():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM transactions")
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    output.write("ID,User_ID,Amount,Location,Device,Risk_Score,Status,Timestamp\n")
    for row in rows:
        output.write(
            f"{row[0]},{row[1]},{row[2]},{row[3]},{row[4]},{row[5]},{row[6]},{row[7]}\n"
        )

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment;filename=zeal_grid_audit_report.csv"
        },
    )
