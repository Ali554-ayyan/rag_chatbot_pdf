# 📄 Document Verification System

A PDF-based chatbot that lets you query a local PDF document using TF-IDF vector similarity search. Built with **FastAPI** (backend) and a clean **HTML/CSS/JS** chat interface (frontend).

---

## 🚀 Features

- Upload and index any PDF document
- Chat-style interface to query document content
- TF-IDF cosine similarity search for relevant chunk retrieval
- REST API via FastAPI
- Dockerized for easy deployment
- ngrok-compatible for public tunneling

---

## 🗂️ Project Structure

```
├── app.py              # FastAPI backend
├── index.html          # Frontend chat UI
├── requirements.txt    # Python dependencies
├── Dockerfile          # Docker build config
├── .gitignore          # Git ignore rules
└── pdfs/               # Place your PDF here (not committed to git)
```

---

## ⚙️ Configuration

In `app.py`, update the PDF path to match your setup:

```python
PDF_NAME = "MedBridge FYP2 REPORT_Final.pdf"
PDF_PATH = r"E:\MedBridge FYP2 REPORT_Final.pdf"   # Update this path
```

When using Docker, set the path to:

```python
PDF_PATH = "/app/pdfs/MedBridge FYP2 REPORT_Final.pdf"
```

---

## 🛠️ Local Setup (Without Docker)

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/document-verification-system.git
cd document-verification-system
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Place Your PDF

Copy your PDF into the project root or update `PDF_PATH` in `app.py`.

### 5. Run the Backend

```bash
uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```

### 6. Open the Frontend

Open `index.html` directly in your browser, or serve it with any static file server.

---

## 🐳 Docker Setup

### 1. Build the Image

```bash
docker build -t document-verification-system .
```

### 2. Run the Container

Mount your local `pdfs/` folder into the container:

```bash
docker run -d \
  -p 8000:8000 \
  -v $(pwd)/pdfs:/app/pdfs \
  --name doc-verify \
  document-verification-system
```

> **Windows (PowerShell):**
> ```powershell
> docker run -d -p 8000:8000 -v ${PWD}/pdfs:/app/pdfs --name doc-verify document-verification-system
> ```

### 3. Access the API

```
http://localhost:8000
http://localhost:8000/docs      ← Swagger UI
http://localhost:8000/pdf-info  ← PDF metadata
```

---

## 🌐 Public Access via ngrok

To expose the backend publicly (e.g., for the frontend to connect):

```bash
ngrok http 8000
```

Then update the `BACKEND_URL` in `index.html`:

```javascript
const BACKEND_URL = "https://your-ngrok-url.ngrok-free.app/api/chat";
```

---

## 📡 API Endpoints

| Method | Endpoint     | Description                    |
|--------|--------------|--------------------------------|
| GET    | `/`          | Health check + PDF status      |
| GET    | `/pdf-info`  | Returns PDF metadata           |
| POST   | `/api/chat`  | Query the document             |

### POST `/api/chat`

**Request:**
```json
{
  "question": "What is MedBridge?"
}
```

**Response:**
```json
{
  "answer": "MedBridge is a ...",
  "confidence_score": 0.42
}
```

---

## 🧠 How It Works

1. On startup, the PDF is loaded and parsed using **PyMuPDF (fitz)**
2. Text is cleaned, then split into overlapping chunks (900 chars, 150 overlap)
3. Chunks are vectorized using **TF-IDF**
4. On each query, cosine similarity is computed between the query vector and all chunk vectors
5. The best-matching chunk is returned if the score exceeds a threshold (0.12)

---

## 📦 Dependencies

| Package         | Purpose                          |
|-----------------|----------------------------------|
| fastapi         | Web framework                    |
| uvicorn         | ASGI server                      |
| pymupdf         | PDF text extraction              |
| scikit-learn    | TF-IDF vectorization + similarity|
| pydantic        | Request validation               |

---

## 🔒 Notes

- PDF files are excluded from version control via `.gitignore`
- Never commit sensitive documents or `.env` files
- The frontend includes the `ngrok-skip-browser-warning` header to bypass ngrok's browser warning page

---

## 📝 License

MIT License. Feel free to use and modify.
