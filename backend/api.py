"""
FastAPI Backend for Paper Summarization
"""

import sys
import os
from pathlib import Path

# Set NLTK data path first so any nltk import finds backend/nltk_data
_backend_dir = Path(__file__).resolve().parent
_nltk_data = _backend_dir / "nltk_data"
if _nltk_data.is_dir():
    os.environ["NLTK_DATA"] = str(_nltk_data)

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import tempfile
import shutil

# Add backend/nlp to path
backend_path = _backend_dir
nlp_path = backend_path / "nlp"
sys.path.insert(0, str(nlp_path))

# Ensure NLTK path is first (in case nltk was already imported)
import nltk
if _nltk_data.is_dir():
    nltk.data.path.insert(0, str(_nltk_data))

from preprocessing import TextPreprocessor
from tfidf_representation import TFIDFRepresentation
from sentence_scoring import SentenceScorer
from summarizer import Summarizer
from textrank import TextRank
from bert_summarizer import BERTSummarizer
from evaluation import Evaluator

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


def run_all_approaches(text, top_percent=0.3, reference_summary=None):
    """
    Run all three summarization approaches and return results with evaluations.
    
    Args:
        text: Input text to summarize
        top_percent: Percentage of sentences to include in summary
        reference_summary: Optional reference summary for evaluation
        
    Returns:
        dict: Results from all three approaches with evaluations
    """
    try:
        # Preprocessing (shared across all methods)
        preprocessor = TextPreprocessor()
        sentences, processed_sentences = preprocessor.preprocess_text(text)
        
        if len(sentences) == 0:
            return {
                "error": "No sentences found in text",
                "approaches": {}
            }
        
        results = {
            "num_sentences": len(sentences),
            "original_length": len(text),
            "approaches": {}
        }
        
        evaluator = Evaluator() if reference_summary else None
        
        # Approach 1: TF-IDF + Statistical Features
        try:
            tfidf = TFIDFRepresentation()
            tfidf_matrix = tfidf.fit_transform(processed_sentences)
            scorer = SentenceScorer(tfidf_matrix.toarray())
            scores = scorer.tfidf_combined_statistical()
            summarizer = Summarizer(sentences, scores)
            summary_sentences = summarizer.get_summary_sentences(top_percent=top_percent)
            summary = ' '.join(summary_sentences)

            evaluation = None
            if evaluator and reference_summary:
                evaluation = evaluator.evaluate(summary, reference_summary)

            results["approaches"]["tfidf_statistical"] = {
                "name": "TF-IDF + Statistical Features",
                "summary": summary,
                "sentences": summary_sentences,
                "num_summary_sentences": len(summary_sentences),
                "evaluation": evaluation
            }
        except Exception as e:
            results["approaches"]["tfidf_statistical"] = {
                "name": "TF-IDF + Statistical Features",
                "error": str(e)
            }
        
        # Approach 2: TextRank
        try:
            textrank = TextRank()
            scores = textrank.score_sentences(tfidf_matrix.toarray())
            summarizer = Summarizer(sentences, scores)
            summary_sentences = summarizer.get_summary_sentences(top_percent=top_percent)
            summary = ' '.join(summary_sentences)

            evaluation = None
            if evaluator and reference_summary:
                evaluation = evaluator.evaluate(summary, reference_summary)

            results["approaches"]["textrank"] = {
                "name": "TextRank (Graph-Based)",
                "summary": summary,
                "sentences": summary_sentences,
                "num_summary_sentences": len(summary_sentences),
                "evaluation": evaluation
            }
        except Exception as e:
            results["approaches"]["textrank"] = {
                "name": "TextRank (Graph-Based)",
                "error": str(e)
            }
        
        # Approach 3: BERT-based
        try:
            bert_summarizer = BERTSummarizer()
            scores = bert_summarizer.score_sentences(sentences)
            summarizer = Summarizer(sentences, scores)
            summary_sentences = summarizer.get_summary_sentences(top_percent=top_percent)
            summary = ' '.join(summary_sentences)

            evaluation = None
            if evaluator and reference_summary:
                evaluation = evaluator.evaluate(summary, reference_summary)

            results["approaches"]["bert"] = {
                "name": "BERT-based Extractive",
                "summary": summary,
                "sentences": summary_sentences,
                "num_summary_sentences": len(summary_sentences),
                "evaluation": evaluation
            }
        except Exception as e:
            results["approaches"]["bert"] = {
                "name": "BERT-based Extractive",
                "error": str(e)
            }
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization error: {str(e)}")


def run_summarization(text, method_name="tfidf_position", top_percent=0.3):
    """Run summarization on text (legacy method for single approach)."""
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
        elif method_name == "tfidf_statistical":
            scores = scorer.tfidf_combined_statistical()
        else:
            scores = scorer.tfidf_position_bias()
        
        # Generate Summary
        summarizer = Summarizer(sentences, scores)
        summary_sentences = summarizer.get_summary_sentences(top_percent=top_percent)
        summary = ' '.join(summary_sentences)

        return {
            "summary": summary,
            "sentences": summary_sentences,
            "num_sentences": len(sentences),
            "num_summary_sentences": len(summary_sentences),
            "method": method_name
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization error: {str(e)}")


@app.get("/")
def read_root():
    """Health check endpoint."""
    return {"status": "ok", "message": "Paper Summarization API"}


@app.post("/api/summarize-all")
async def summarize_paper_all_approaches(
    file: UploadFile = File(...),
    top_percent: float = Form(0.3),
    reference_file: UploadFile = File(None)
):
    """
    Upload a paper (PDF or TXT) and get summaries from all three approaches.
    Optionally upload a reference summary file for evaluation.
    """
    # Validate file type
    if not (file.filename.endswith('.pdf') or file.filename.endswith('.txt')):
        raise HTTPException(status_code=400, detail="File must be PDF or TXT")
    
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
            
            # Read reference summary if provided
            reference_summary = None
            if reference_file and reference_file.filename:
                with tempfile.NamedTemporaryFile(delete=False, suffix=Path(reference_file.filename).suffix) as ref_tmp_file:
                    shutil.copyfileobj(reference_file.file, ref_tmp_file)
                    ref_tmp_path = ref_tmp_file.name
                    try:
                        if reference_file.filename.endswith('.pdf'):
                            reference_summary = load_pdf_file(ref_tmp_path)
                        else:
                            reference_summary = load_text_file(ref_tmp_path)
                    finally:
                        if os.path.exists(ref_tmp_path):
                            os.unlink(ref_tmp_path)
            
            # Run all approaches
            result = run_all_approaches(text, top_percent, reference_summary)
            result["filename"] = file.filename
            
            return JSONResponse(content=result)
            
        finally:
            # Clean up temp file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)


@app.post("/api/summarize")
async def summarize_paper(
    file: UploadFile = File(...),
    method: str = Form("tfidf_position"),
    top_percent: float = Form(0.3)
):
    """
    Upload a paper (PDF or TXT) and get a summary (legacy endpoint for single method).
    
    Methods: first_n, random, tfidf_only, tfidf_position, tfidf_length, tfidf_statistical
    """
    # Validate file type
    if not (file.filename.endswith('.pdf') or file.filename.endswith('.txt')):
        raise HTTPException(status_code=400, detail="File must be PDF or TXT")
    
    # Validate method
    valid_methods = ["first_n", "random", "tfidf_only", "tfidf_position", "tfidf_length", "tfidf_statistical"]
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
