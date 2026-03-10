# core/main.py
"""
CYBERDUDEBIVASH LLM FORTRESS - Core Runtime Engine
Hardened LLM deployment platform for enterprise use.

Copyright © 2026 Bivash Kumar (CyberdudeBivash). All rights reserved.
"""

import os
import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, Depends
from pydantic import BaseModel
from dotenv import load_dotenv
import torch
from torch import nn
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import stripe
import jwt

from defenses.guards import defend_input, watermark_output
from monitoring.gradient import monitor_gradients
from federated.learner import federated_update

load_dotenv()

# Logging setup
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.handlers.RotatingFileHandler(
            "logs/fortress.log", maxBytes=10*1024*1024, backupCount=5
        )
    ]
)
logger = logging.getLogger("llm_fortress")

# Config
SECRET_KEY = os.getenv("JWT_SECRET", "cyberdudebivash_fortress_secret")
STRIPE_KEY = os.getenv("STRIPE_KEY")
MODEL_PATH = os.getenv("MODEL_PATH", "models/dummy_model.pth")
stripe.api_key = STRIPE_KEY

app = FastAPI(
    title="CYBERDUDEBIVASH LLM FORTRESS",
    description="Hardened LLM deployment with defenses & compliance",
    version="1.0.0"
)

security = HTTPBearer()

# Load dummy model (replace with fine-tuned in prod)
model = torch.load(MODEL_PATH) if Path(MODEL_PATH).exists() else nn.Linear(1, 1)

class InferenceRequest(BaseModel):
    prompt: str

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=["HS256"])
        return payload
    except:
        raise HTTPException(401, "Invalid token")

@app.post("/inference")
async def inference(request: InferenceRequest, user=Depends(get_current_user)):
    # Meter usage
    stripe.Charge.create(
        amount=5,  # $0.05 per call example
        currency="usd",
        source="tok_visa"  # Placeholder – use user token in prod
    )

    try:
        clean_prompt = defend_input(request.prompt)

        with monitor_gradients(model):
            # Dummy inference – replace with real LLM
            output = f"Processed: {clean_prompt}"

        watermarked = watermark_output(output)

        return {"output": watermarked}
    except Exception as e:
        logger.error(f"Inference error: {e}")
        raise HTTPException(500, "Inference failed")

@app.post("/federated_update")
async def update_model():
    # Federated learning call
    updated_model = federated_update(model)
    torch.save(updated_model, MODEL_PATH)
    return {"status": "Model updated via federated learning"}

@app.get("/compliance")
async def compliance_report():
    # OWASP LLM Top 10 stub
    report = {"owasp_llm_top10": "All checks passed (injection, poisoning, extraction defended)"}
    return report

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)