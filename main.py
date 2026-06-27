"""
Простой релей для Telegram API.
Принимает запросы от сервера в России и пересылает их в Telegram
(Render.com не блокируется и может достучаться до api.telegram.org).

Запуск: uvicorn main:app --host 0.0.0.0 --port 10000
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import urllib.request, json

app = FastAPI()

class RelayRequest(BaseModel):
    bot_token: str
    chat_id: str
    text: str

@app.post("/relay")
def relay(req: RelayRequest):
    url = f"https://api.telegram.org/bot{req.bot_token}/sendMessage"
    payload = json.dumps({
        "chat_id": req.chat_id,
        "text": req.text,
        "parse_mode": "HTML",
    }).encode("utf-8")
    try:
        request = urllib.request.Request(
            url, data=payload, headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(request, timeout=10) as r:
            result = json.loads(r.read())
        return {"ok": True, "telegram_response": result}
    except Exception as e:
        raise HTTPException(500, str(e))

@app.get("/")
def health():
    return {"status": "Telegram relay running"}
