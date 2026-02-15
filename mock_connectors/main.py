"""Mock connectors service — standalone FastAPI app on port 9100."""

from fastapi import FastAPI

from geocoding import router as geocoding_router
from stock import router as stock_router
from qr_code import router as qr_router
from sms import router as sms_router
from email_connector import router as email_router
from image_gen import router as image_gen_router
from web_proxy import router as web_proxy_router
from tts import router as tts_router

app = FastAPI(title="UAP Mock Connectors", version="2.0.0")

# Health endpoint
@app.get("/health")
async def health():
    return {"status": "ok"}

# Mount all connector routes
app.include_router(geocoding_router)
app.include_router(stock_router)
app.include_router(qr_router)
app.include_router(sms_router)
app.include_router(email_router)
app.include_router(image_gen_router)
app.include_router(web_proxy_router)
app.include_router(tts_router)
