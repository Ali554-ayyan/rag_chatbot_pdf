import os
import re
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import fitz  # PyMuPDF
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI(title="PDF-Based Chatbot Backend")

# ==========================================================
# CORS
# ==========================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================================
# CONFIGURATION
# ==========================================================
PDF_NAME = "MedBridge FYP2 REPORT_Final.pdf"
PDF_PATH = r"E:\MedBridge FYP2 REPORT_Final.pdf"

# ==========================================================
# GLOBAL VARIABLES
# ==========================================================
document_chunks = []
vectorizer = TfidfVectorizer(stop_words="english")
tfidf_matrix = None

pdf_metadata = {
    "file_name": "",
    "full_path": "",
    "total_pages": 0
}

# ==========================================================
# HELPER FUNCTIONS
# ==========================================================
def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 150):
    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


# ==========================================================
# PDF INITIALIZATION
# ==========================================================
def initialize_chatbot():
    global document_chunks
    global tfidf_matrix
    global vectorizer
    global pdf_metadata

    print("\n" + "=" * 60)
    print("PDF STARTUP CHECK")
    print("=" * 60)
    print("PDF PATH:", PDF_PATH)
    print("FILE EXISTS:", os.path.exists(PDF_PATH))
    print("=" * 60)

    if not os.path.exists(PDF_PATH):
        print(f"ERROR: PDF NOT FOUND -> {PDF_PATH}")
        return

    raw_text = ""

    try:
        with fitz.open(PDF_PATH) as pdf:

            pdf_metadata = {
                "file_name": os.path.basename(PDF_PATH),
                "full_path": PDF_PATH,
                "total_pages": len(pdf)
            }

            print("PDF LOADED SUCCESSFULLY")
            print("FILE NAME :", pdf_metadata["file_name"])
            print("TOTAL PAGES :", pdf_metadata["total_pages"])

            for page in pdf:
                raw_text += page.get_text() + " "

    except Exception as e:
        print("PDF READ ERROR:", e)
        return

    cleaned_text = clean_text(raw_text)

    if not cleaned_text:
        print("ERROR: NO TEXT EXTRACTED FROM PDF")
        return

    document_chunks = chunk_text(
        cleaned_text,
        chunk_size=900,
        overlap=150
    )

    print("TOTAL CHUNKS:", len(document_chunks))

    tfidf_matrix = vectorizer.fit_transform(document_chunks)

    print("TF-IDF VECTORIZER READY")
    print("=" * 60 + "\n")


# ==========================================================
# STARTUP EVENT
# ==========================================================
@app.on_event("startup")
async def startup_event():
    initialize_chatbot()


# ==========================================================
# REQUEST MODEL
# ==========================================================
class QueryRequest(BaseModel):
    question: str


# ==========================================================
# ROOT
# ==========================================================
@app.get("/")
async def root():
    return {
        "status": "running",
        "pdf_loaded": len(document_chunks) > 0,
        "file_name": pdf_metadata["file_name"],
        "pages": pdf_metadata["total_pages"]
    }


# ==========================================================
# PDF INFO ENDPOINT
# ==========================================================
@app.get("/pdf-info")
async def pdf_info():
    return pdf_metadata


# ==========================================================
# CHAT ENDPOINT
# ==========================================================
@app.post("/api/chat")
async def chat_endpoint(request: QueryRequest):

    global document_chunks
    global tfidf_matrix
    global vectorizer

    if not document_chunks or tfidf_matrix is None:
        raise HTTPException(
            status_code=503,
            detail="PDF not loaded."
        )

    query = request.question.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    query_lower = query.lower()

    # ======================================================
    # PDF NAME REQUEST
    # ======================================================
    pdf_name_keywords = [
        "pdf name",
        "file name",
        "filename",
        "document name",
        "exact pdf name",
        "what is the pdf name"
    ]

    if any(keyword in query_lower for keyword in pdf_name_keywords):
        return {
            "answer": f"The exact PDF file name is: {pdf_metadata['file_name']}",
            "confidence_score": 1.0
        }

    # ======================================================
    # PDF INFO REQUEST
    # ======================================================
    pdf_info_keywords = [
        "pdf info",
        "pdf details",
        "file details",
        "document details",
        "pdf path",
        "total pages",
        "how many pages"
    ]

    if any(keyword in query_lower for keyword in pdf_info_keywords):
        return {
            "answer": (
                f"File Name: {pdf_metadata['file_name']}\n"
                f"Pages: {pdf_metadata['total_pages']}\n"
                f"Path: {pdf_metadata['full_path']}"
            ),
            "confidence_score": 1.0
        }

    # ======================================================
    # DOCUMENT SEARCH
    # ======================================================
    query_vector = vectorizer.transform([query])

    similarity_scores = cosine_similarity(
        query_vector,
        tfidf_matrix
    ).flatten()

    best_match_index = similarity_scores.argmax()

    highest_score = similarity_scores[best_match_index]

    if highest_score < 0.12:
        return {
            "answer": "The requested information was not found in the document.",
            "confidence_score": float(highest_score)
        }

    return {
        "answer": document_chunks[best_match_index].strip(),
        "confidence_score": float(highest_score)
    }


# ==========================================================
# MAIN
# ==========================================================
if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )