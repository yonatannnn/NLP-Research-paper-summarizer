"""
FastAPI Backend for Paper Summarization
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import sys
import os
from pathlib import Path
import tempfile
import shutil

# Add backend/nlp to path
backend_path = Path(__file__).parent
nlp_path = backend_path / "nlp"
sys.path.insert(0, str(nlp_path))

from preprocessing import TextPreprocessor
from tfidf_representation import TFIDFRepresentation
from sentence_scoring import SentenceScorer
from summarizer import Summarizer

app = FastAPI(title="Paper Summarization API")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_pdf_file(file_path):
    """Load text from a PDF file with better extraction."""
    try:
        import PyPDF2
        import re
        text = ""
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        # Clean up extracted text
        # Remove excessive newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        # Remove page numbers and headers that are just numbers
        text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
        # Remove very short lines that are likely artifacts
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            line = line.strip()
            # Keep substantial lines
            if len(line) > 15 or ('.' in line and len(line) > 8):
                cleaned_lines.append(line)
        text = ' '.join(cleaned_lines)
        
        # Remove excessive spaces
        text = ' '.join(text.split())
        
        return text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading PDF: {str(e)}")


def load_text_file(file_path):
    """Load text from a text file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")


def run_summarization(text, method_name="tfidf_position", top_percent=0.3):
    """Run summarization on text."""
    try:
        # Preprocessing
        preprocessor = TextPreprocessor()
        sentences, processed_sentences = preprocessor.preprocess_text(text)
        
        if len(sentences) == 0:
            return {"summary": "", "num_sentences": 0, "method": method_name}
        
        # TF-IDF Representation
        tfidf = TFIDFRepresentation()
        tfidf_matrix = tfidf.fit_transform(processed_sentences)
        
        # Sentence Scoring
        scorer = SentenceScorer(tfidf_matrix.toarray())
        
        # Select scoring method
        if method_name == "first_n":
            scores = scorer.baseline_first_n(n=5)
        elif method_name == "random":
            scores = scorer.baseline_random(n=5)
        elif method_name == "tfidf_only":
            scores = scorer.tfidf_sum()
        elif method_name == "tfidf_position":
            scores = scorer.tfidf_position_bias()
        elif method_name == "tfidf_length":
            scores = scorer.tfidf_length_normalization()
        else:
            scores = scorer.tfidf_position_bias()
        
        # Generate Summary
        summarizer = Summarizer(sentences, scores)
        summary = summarizer.generate_summary(top_percent=top_percent)
        
        return {
            "summary": summary,
            "num_sentences": len(sentences),
            "num_summary_sentences": len(summary.split('. ')),
            "method": method_name
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization error: {str(e)}")


@app.get("/")
def read_root():
    """Health check endpoint."""
    return {"status": "ok", "message": "Paper Summarization API"}


@app.post("/api/summarize")
async def summarize_paper(
    file: UploadFile = File(...),
    method: str = Form("tfidf_position"),
    top_percent: float = Form(0.3)
):
    """
    Upload a paper (PDF or TXT) and get a summary.
    
    Methods: first_n, random, tfidf_only, tfidf_position, tfidf_length
    """
    # Validate file type
    if not (file.filename.endswith('.pdf') or file.filename.endswith('.txt')):
        raise HTTPException(status_code=400, detail="File must be PDF or TXT")
    
    # Validate method
    valid_methods = ["first_n", "random", "tfidf_only", "tfidf_position", "tfidf_length"]
    if method not in valid_methods:
        raise HTTPException(status_code=400, detail=f"Method must be one of: {', '.join(valid_methods)}")
    
    # Validate top_percent
    if not (0 < top_percent <= 1):
        raise HTTPException(status_code=400, detail="top_percent must be between 0 and 1")
    
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp_file:
        try:
            # Copy uploaded file to temp file
            shutil.copyfileobj(file.file, tmp_file)
            tmp_path = tmp_file.name
            
            # Read file content
            if file.filename.endswith('.pdf'):
                text = load_pdf_file(tmp_path)
            else:
                text = load_text_file(tmp_path)
            
            if not text or len(text.strip()) < 100:
                raise HTTPException(status_code=400, detail="File appears to be empty or too short")
            
            # Run summarization
            result = run_summarization(text, method, top_percent)
            result["filename"] = file.filename
            result["original_length"] = len(text)
            
            return JSONResponse(content=result)
            
        finally:
            # Clean up temp file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)


@app.post("/api/summarize-text")
async def summarize_text(
    text: str,
    method: str = "tfidf_position",
    top_percent: float = 0.3
):
    """
    Summarize text directly (without file upload).
    """
    if not text or len(text.strip()) < 100:
        raise HTTPException(status_code=400, detail="Text must be at least 100 characters")
    
    valid_methods = ["first_n", "random", "tfidf_only", "tfidf_position", "tfidf_length"]
    if method not in valid_methods:
        raise HTTPException(status_code=400, detail=f"Method must be one of: {', '.join(valid_methods)}")
    
    if not (0 < top_percent <= 1):
        raise HTTPException(status_code=400, detail="top_percent must be between 0 and 1")
    
    result = run_summarization(text, method, top_percent)
    return JSONResponse(content=result)


@app.get("/api/methods")
def get_methods():
    """Get list of available summarization methods."""
    return {
        "methods": [
            {
                "id": "first_n",
                "name": "First-N Baseline",
                "description": "Selects first 5 sentences"
            },
            {
                "id": "random",
                "name": "Random Baseline",
                "description": "Randomly selects 5 sentences"
            },
            {
                "id": "tfidf_only",
                "name": "TF-IDF Only",
                "description": "Scores by sum of TF-IDF values"
            },
            {
                "id": "tfidf_position",
                "name": "TF-IDF + Position",
                "description": "Adds bias for intro/conclusion sentences (Recommended)"
            },
            {
                "id": "tfidf_length",
                "name": "TF-IDF + Length Normalization",
                "description": "Normalizes scores by sentence length"
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
