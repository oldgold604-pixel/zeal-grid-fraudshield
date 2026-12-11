from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uuid
import time

app = FastAPI(
    title="ZEAL-GRID™ Enterprise FraudShield API",
    description="Architected by Shaikh Shahbaz (Inspired by Dr. Mariya Anjum). Global B2B Fintech Risk Scoring & Fraud Prevention Engine.",
    version="2.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-Memory Database Simulation (Production mein PostgreSQL/Redis use hoga)
API_KEYS = {
    "zg_live_shahbaz_master_key_999": {"client": "Shahbaz FinTech Corp", "tier": "Enterprise", "quota_used": 1420}
}

transactions_db = []

class TransactionRequest(BaseModel):
    transaction_id: str
    user_id: str
    amount: float
    ip_address: str
    device_type: str # mobile, emulator, bot, desktop

@app.get("/")
def home():
    return {
        "system": "ZEAL-GRID™ FraudShield Engine",
        "status": "ONLINE",
        "architect": "Shaikh Shahbaz",
        "inspiration": "Dr. Mariya Anjum",
        "message": "Duniya mein aag lagane ke liye taiyar hai system! 🔥"
    }

@app.post("/api/v1/verify-fraud")
def verify_fraud(tx: TransactionRequest, x_api_key: str = Header(...)):
    # 1. API Key Authentication & Metering (Paisa chhapne ka rasta!)
    if x_api_key not in API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid or Expired API Key. Access Denied.")
    
    API_KEYS[x_api_key]["quota_used"] += 1

    # 2. AI Risk Scoring Engine Algorithm
    risk_score = 0.0
    risk_reasons = []

    if tx.amount > 100000:
        risk_score += 0.4
        risk_reasons.append("High Value Transaction")
    elif tx.amount > 50000:
        risk_score += 0.2
        risk_reasons.append("Moderate Value Warning")

    if tx.ip_address.startswith("192.168.") or tx.ip_address.startswith("10."):
        risk_score += 0.1
    else:
        risk_score += 0.3
        risk_reasons.append("External/Untrusted IP Range")

    if tx.device_type in ["emulator", "bot"]:
        risk_score += 0.5
        risk_reasons.append(f"Suspicious Device Detected: {tx.device_type.upper()}")

    # Cap score to 1.0
    final_score = round(min(risk_score, 1.0), 2)
    decision = "BLOCKED_FRAUD" if final_score >= 0.6 else "APPROVED"

    # 3. Log Transaction
    log_entry = {
        "id": tx.transaction_id,
        "user_id": tx.user_id,
        "amount": tx.amount,
        "score": final_score,
        "status": decision,
        "reasons": risk_reasons,
        "timestamp": time.time()
    }
    transactions_db.append(log_entry)

    return {
        "transaction_id": tx.transaction_id,
        "fraud_risk_score": final_score,
        "decision": decision,
        "flags": risk_reasons,
        "client_quota_used": API_KEYS[x_api_key]["quota_used"],
        "engine": "ZEAL-GRID v2.0 AI Core"
    }

@app.get("/api/v1/audit-logs")
def get_audit_logs(x_api_key: str = Header(...)):
    if x_api_key not in API_KEYS:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"total_scanned": len(transactions_db), "logs": transactions_db[::-1]}