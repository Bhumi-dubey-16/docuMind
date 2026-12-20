import os
from dotenv import load_dotenv
from groq import Groq
from search import search
from pydantic import BaseModel

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

class LLMAnswer(BaseModel):
    answered: bool
    answer: str
    citations: list[int]

RULES = """You are a company document assistant.
Answer only from the sources given.
Keep the answer short.
Reply in JSON like this:
{"answered": true, "answer": "your answer", "citations": [1]}
In citations, put the numbers of the sources you used.
If the sources do not contain the answer, set answered to false, answer to "I don't know" and citations to []."""
CUTOFF = 0.0
def answer(question, company_id):
    rows = search(question, company_id)
    dont_know = {"answer": "I don't know", "sources": []}

    if rows[0][4] < CUTOFF:
        return dont_know

    sources = ""
    for number, row in enumerate(rows, 1):
        sources += f"[{number}] {row[1]}, {row[2]}: {row[3]}\n\n"

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": RULES},
            {"role": "user", "content": f"Sources:\n{sources}\nQuestion: {question}"},
        ],
    )
    result = LLMAnswer.model_validate_json(response.choices[0].message.content)

    used = []
    for number in result.citations:
        if number < 1 or number > len(rows):
            return dont_know
        row = rows[number - 1]
        used.append(f"{row[1]}: {row[2]}")

    if not result.answered or not used:
        return dont_know

    return {"answer": result.answer, "sources": used}

if __name__ == "__main__":
    print(answer("how many sick leaves do i get ?", 1))