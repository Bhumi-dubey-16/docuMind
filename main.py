from fastapi import Depends, FastAPI
from pydantic import BaseModel
from guardrails import safe_ask
from auth import current_user, router
import logging
import time

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("documind")

app = FastAPI()
app.include_router(router)    # adds /signup and /login

class Question(BaseModel):
    question: str

@app.post("/ask")
def ask(body: Question, user: dict = Depends(current_user)):
    start = time.perf_counter()              # start the stopwatch
    answer = safe_ask(body.question, user["company_id"])         # do the work
    seconds = time.perf_counter() - start    # time now minus start time
    log.info("took %.2f seconds",seconds)      # write it down
    return {"answer":answer }
