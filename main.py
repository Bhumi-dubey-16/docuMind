from fastapi import FastAPI
from pydantic import BaseModel
from guardrails import safe_ask

app = FastAPI()

class Question(BaseModel):
    question: str

@app.post("/ask")
def ask(body: Question):
    # safe_ask: attack checks -> agent -> hide personal details
    return {"answer": safe_ask(body.question)}
