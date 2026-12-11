from fastapi import FastAPI, status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(
    title="FraudShield Enterprise API",
    description="Commercial Fraud Detection System by Shaikh Shahbaz (Inspired by Dr. Mariya Anjum)",
    version="2.0.0"
)

class FraudCheckRequest(BaseModel):
    ip_address: str = Field(..., example="192.168.1.45")
    device_type: str = Field(..., example="MOBILE_ANDROID")
    user_id: Optional[str] = Field(None, example="user_12345")
    transaction_amount: Optional[float] = Field(None, example=1500.0)

class FraudCheckResponse(BaseModel):
    status: str
    risk_score: float
    risk_level: str
    message: str

@app.post("/api/v1/verify-fraud", response_model=FraudCheckResponse, status_code=status.HTTP_200_OK)
def verify_fraud(payload: FraudCheckRequest):
    # Enterprise Business Logic for Fraud Detection
    risk_score = 0.05
    risk_level = "LOW"
    fraud_status = "APPROVED"
    msg = "Transaction verified successfully. Safe to process."

    # Dynamic Risk Evaluation
    if payload.transaction_amount:
        if payload.transaction_amount > 500000:
            risk_score = 0.95
            risk_level = "CRITICAL"
            fraud_status = "BLOCKED"
            msg = "Extremely high value transaction. Blocked for security review."
        elif payload.transaction_amount > 100000:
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
        "project": "FraudShield Enterprise",
        "creator": "Shaikh Shahbaz",
        "mission": "Making digital transactions secure and profitable!",
        "docs_url": "/docs"
    }
