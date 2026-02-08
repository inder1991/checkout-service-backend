from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import httpx
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Checkout Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs
INVENTORY_URL = os.getenv("INVENTORY_SERVICE_URL", "http://inventory-service:8002")
PAYMENT_URL = os.getenv("PAYMENT_SERVICE_URL", "http://payment-service:8003")
NOTIFICATION_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://notification-service:8004")
USER_URL = os.getenv("USER_SERVICE_URL", "http://user-service:8001")

class Item(BaseModel):
    item_id: str
    quantity: int

class CheckoutRequest(BaseModel):
    user_email: str
    items: List[Item]
    payment_method: str

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/checkout")
async def checkout(request: CheckoutRequest):
    logger.info(f"Processing checkout for {request.user_email}")
    
    async with httpx.AsyncClient() as client:
        try:
            # Call inventory service
            inv_response = await client.post(
                f"{INVENTORY_URL}/checkout",
                json=request.dict(),
                timeout=10.0
            )
            inv_response.raise_for_status()
            result = inv_response.json()
            
            logger.info(f"Checkout successful: {result}")
            return result
            
        except httpx.HTTPError as e:
            logger.error(f"Checkout failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
