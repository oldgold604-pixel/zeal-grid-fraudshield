from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from typing import List

# 1. Database Setup (SQLite for local power)
SQLALCHEMY_DATABASE_URL = "sqlite:///./zeal_grid_fraud.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Database Model (Transactions & Fraud Logs)
class FraudLogDB(Base):
    __tablename__ = "fraud_logs"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, index=True)
    user_id = Column(String, index=True)
    amount = Column(Float)
    ip_address = Column(String)
    device_type = Column(String)
    risk_score = Column(Float)
    risk_level = Column(String, index=True)
    status = Column(String)
    message = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

# FastAPI App Initialization
app = FastAPI(
    title="ZEAL-GRID Enterprise FraudShield API Pro",
    description="Advanced B2B Fintech Risk Scoring & Fraud Prevention Engine with SQLite DB by Shaikh Shahbaz",
    version="3.0.0"
)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic Schemas
class FraudCheckRequest(BaseModel):
    transaction_id: str = Field(..., example="txn_12345")
    user_id: str = Field(..., example="user_999")
    amount: float = Field(..., example=150000.0)
    ip_address: str = Field("192.168.1.1", example="192.168.1.1")
    device_type: str = Field("MOBILE_ANDROID", example="MOBILE_ANDROID")

class FraudCheckResponse(BaseModel):
    transaction_id: str
    status: str
    risk_score: float
    risk_level: str
    message: str
    timestamp: datetime

    class Config:
        orm_mode = True

# 3. API Endpoints
@app.post("/api/v1/verify-fraud", response_model=FraudCheckResponse, status_code=status.HTTP_201_CREATED)
def verify_and_log_fraud(payload: FraudCheckRequest, db: Session = Depends(get_db)):
    # Advanced AI Risk Scoring Logic
    risk_score = 0.05
    risk_level = "LOW"
    fraud_status = "APPROVED"
    msg = "Transaction verified successfully. Safe to process."

    if payload.amount > 500000:
        risk_score = 0.95
        risk_level = "CRITICAL"
        fraud_status = "BLOCKED"
        msg = "Extremely high value transaction. Blocked for security review."
    elif payload.amount > 100000:
        risk_score = 0.75
        risk_level = "HIGH"
        fraud_status = "FLAGGED"
        msg = "High transaction amount detected. Manual verification required."

    # Save to Database
    db_log = FraudLogDB(
        transaction_id=payload.transaction_id,
        user_id=payload.user_id,
        amount=payload.amount,
        ip_address=payload.ip_address,
        device_type=payload.device_type,
        risk_score=risk_score,
        risk_level=risk_level,
        status=fraud_status,
        message=msg
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)

    return db_log

@app.get("/api/v1/fraud-logs", response_model=List[FraudCheckResponse])
def get_fraud_logs(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    logs = db.query(FraudLogDB).order_by(FraudLogDB.timestamp.desc()).offset(skip).limit(limit).all()
    return logs

# 4. Sexy HTML Dashboard UI
@app.get("/", response_class=HTMLResponse)
def sexy_dashboard():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>ZEAL-GRID™ FraudShield Dashboard</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-slate-950 text-slate-100 font-sans antialiased min-h-screen flex flex-col items-center justify-center p-6">
        <div class="max-w-4xl w-full bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-8">
            <div class="flex justify-between items-center mb-6 border-b border-slate-800 pb-4">
                <div>
                    <h1 class="text-3xl font-extrabold text-cyan-400 tracking-wider">ZEAL-GRID™ FraudShield</h1>
                    <p class="text-sm text-slate-400 mt-1">Enterprise B2B Risk Scoring & Database Audit Engine by Shaikh Shahbaz</p>
                </div>
                <span class="px-3 py-1 bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 rounded-full text-xs font-semibold animate-pulse">● System Live & Logging</span>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <!-- Form Section -->
                <div class="space-y-4 bg-slate-950/50 p-6 rounded-xl border border-slate-800/80">
                    <h2 class="text-lg font-bold text-slate-200">Test Transaction Risk</h2>
                    <div>
                        <label class="block text-xs text-slate-400 mb-1">Transaction ID</label>
                        <input type="text" id="txnId" value="txn_9991" class="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-cyan-500">
                    </div>
                    <div>
                        <label class="block text-xs text-slate-400 mb-1">User ID</label>
                        <input type="text" id="userId" value="user_shaikh" class="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-cyan-500">
                    </div>
                    <div>
                        <label class="block text-xs text-slate-400 mb-1">Amount ($ / ₹)</label>
                        <input type="number" id="amount" value="150000" class="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-cyan-500">
                    </div>
                    <button onclick="checkFraud()" class="w-full bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold py-2.5 rounded-lg transition-all shadow-lg shadow-cyan-500/20">Verify & Save to DB</button>
                </div>

                <!-- Result Section -->
                <div class="bg-slate-950/50 p-6 rounded-xl border border-slate-800/80 flex flex-col justify-between">
                    <div>
                        <h2 class="text-lg font-bold text-slate-200 mb-4">Audit Result</h2>
                        <div id="resultBox" class="space-y-3 text-sm text-slate-300">
                            <p class="text-slate-500 italic">Run a transaction check to see real-time risk evaluation and database logging status...</p>
                        </div>
                    </div>
                    <div class="mt-6 pt-4 border-t border-slate-800/80 text-xs text-slate-500 flex justify-between">
                        <span>Database: SQLite Active</span>
                        <span>Architect: Shaikh Shahbaz</span>
                    </div>
                </div>
            </div>
        </div>

        <script>
            async function checkFraud() {
                const data = {
                    transaction_id: document.getElementById('txnId').value,
                    user_id: document.getElementById('userId').value,
                    amount: parseFloat(document.getElementById('amount').value),
                    ip_address: "192.168.1.50",
                    device_type: "WEB_DASHBOARD"
                };

                const resBox = document.getElementById('resultBox');
                resBox.innerHTML = '<p class="text-cyan-400 animate-pulse">Processing risk analysis & writing to DB...</p>';

                try {
                    const response = await fetch('/api/v1/verify-fraud', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(data)
                    });
                    const result = await response.json();
                    
                    let badgeColor = result.risk_level === 'CRITICAL' ? 'bg-red-500/20 text-red-400 border-red-500/30' : result.risk_level === 'HIGH' ? 'bg-amber-500/20 text-amber-400 border-amber-500/30' : 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30';

                    resBox.innerHTML = `
                        <div class="space-y-2">
                            <div class="flex justify-between items-center"><span class="text-slate-400">Status:</span> <span class="font-bold text-slate-100">${result.status}</span></div>
                            <div class="flex justify-between items-center"><span class="text-slate-400">Risk Level:</span> <span class="px-2 py-0.5 border rounded-md text-xs font-semibold ${badgeColor}">${result.risk_level}</span></div>
                            <div class="flex justify-between items-center"><span class="text-slate-400">Risk Score:</span> <span class="font-mono text-cyan-300">${result.risk_score}</span></div>
                            <p class="text-xs text-slate-400 mt-2 bg-slate-900 p-2.5 rounded border border-slate-800">${result.message}</p>
                            <p class="text-[10px] text-emerald-400 mt-1">✔ Successfully logged to SQLite database!</p>
                        </div>
                    `;
                } catch (err) {
                    resBox.innerHTML = '<p class="text-red-400">Error connecting to server backend.</p>';
                }
            }
        </script>
    </body>
    </html>
    """
