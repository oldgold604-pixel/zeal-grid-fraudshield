from fastapi import FastAPI, status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(
    title="ZEAL-GRID Enterprise FraudShield API",
    description="Global B2B Fintech Risk Scoring & Fraud Prevention Engine by Shaikh Shahbaz",
    version="2.0.0"
)

class FraudCheckRequest(BaseModel):
    transaction_id: Optional[str] = Field("txn_999", example="txn_12345")
    user_id: Optional[str] = Field("user_123", example="user_123")
    amount: float = Field(..., example=150000.0)
    ip_address: str = Field("192.168.1.1", example="192.168.1.1")
    device_type: str = Field("MOBILE_ANDROID", example="MOBILE_ANDROID")

class FraudCheckResponse(BaseModel):
    status: str
    risk_score: float
    risk_level: str
    message: str

@app.post("/api/v1/verify-fraud", response_model=FraudCheckResponse, status_code=status.HTTP_200_OK)
def verify_fraud(payload: FraudCheckRequest):
    # Risk calculation logic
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

    return {
        "status": fraud_status,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "message": msg
    }

@app.get("/")
def root():
    return {
        "project": "ZEAL-GRID Enterprise FraudShield",
        "creator": "Shaikh Shahbaz",
        "status": "Online & Ready for Business"
    }
