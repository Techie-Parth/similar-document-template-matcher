# Similar Document Template Matching System

A full-stack project that stores document templates and finds the most similar saved template for a newly uploaded document.

## Tech Stack

- Frontend: React + Vite
- Backend: FastAPI
- Database: SQLite
- Algorithm: TF-IDF Vectorization + Cosine Similarity
- Document support: TXT, PDF, DOCX

## Project Structure

```text
backend/
  app/
    database.py
    document_parser.py
    main.py
    matcher.py
    models.py
  requirements.txt
frontend/
  src/
    App.jsx
    main.jsx
    styles.css
  index.html
  package.json
```

## How To Run

### One-Click Start On Windows

Double-click this file:

```text
start-app.bat
```

It starts the backend, starts the frontend, and opens the app in your browser.

Keep the two terminal windows open while using the project.

### 1. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Backend runs at:

```text
http://localhost:8000
```

API docs:

```text
http://localhost:8000/docs
```

### 2. Frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend runs at:

```text
http://localhost:5173
```

## Main Features

- Upload document templates with name and category.
- Extract text from TXT, PDF, and DOCX files.
- Store template metadata and extracted text in SQLite.
- Upload a new document for matching.
- Compare uploaded document with stored templates.
- Show best match, similarity percentage, and top matches.
- Delete saved templates.

## Algorithm

The backend extracts text from uploaded files, preprocesses the text, converts documents into TF-IDF vectors, and calculates cosine similarity between the uploaded document and each saved template.

```text
Final result = template with the highest cosine similarity score
```

## College Report Summary

This project helps legal, academic, and administrative users avoid manually searching through many document templates. The system automatically identifies similar document templates and improves document management efficiency.
