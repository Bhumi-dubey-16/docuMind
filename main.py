from fastapi import FastAPI
from pydantic import BaseModel
from guardrails import safe_ask
import logging
import time

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("documind")

app = FastAPI()

class Question(BaseModel):
    question: str

@app.post("/ask")
def ask(body: Question):
    start = time.perf_counter()              # start the stopwatch
    answer = safe_ask(body.question)         # do the work
    seconds = time.perf_counter() - start    # time now minus start time
    log.info("took %.2f seconds",seconds)      # write it down
    return {"answer":answer }
