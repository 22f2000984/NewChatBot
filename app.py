from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from langchain_community.vectorstores import FAISS
# from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings

# import google.generativeai as genai
from google import genai
import os

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
# import os

# ── INIT ─────────────────────────────
app = FastAPI()

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# ── GEMINI SETUP ─────────────────────
# genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Use stable model
# model = genai.GenerativeModel("gemini-1.0-pro")

# ── EMBEDDINGS ───────────────────────
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# ── LOAD VECTORSTORE ─────────────────
print("Loading vectorstore...")

db = FAISS.load_local(
    "vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)

print("Vectorstore loaded successfully")

# ── CORE FUNCTION ────────────────────
def get_answer(query: str) -> str:
    docs = db.similarity_search(query, k=3)

    context = "\n\n".join([d.page_content for d in docs])

    prompt = f"""
You are a helpful assistant for Star Solutions.

Answer clearly and professionally using ONLY the context below.
If the answer is not in the context, say "I don't know".

Context:
{context}

Question:
{query}
"""

    try:
        # response = model.generate_content(prompt)
        # return response.text
        response = client.models.generate_content(
           model="gemini-1.5-flash",
           contents=prompt
      )

        return response.text
    except Exception as e:
        print("Gemini Error:", str(e))
        return "Error generating response. Please try again."


# ── ROUTES ───────────────────────────
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/ask")
def ask(q: str):
    try:
        print("Question:", q)
        answer = get_answer(q)
        print("Answer:", answer)
        return {"answer": answer}

    except Exception as e:
        print("ERROR:", str(e))
        return {"answer": f"Error: {str(e)}"}