# Research Paper Summarization using TF-IDF

This project implements extractive text summarization for research papers using TF-IDF-based techniques with a React frontend and FastAPI backend.

## Project Structure

```
nlp_assignment/
├── backend/
│   ├── nlp/                      # NLP processing modules
│   │   ├── preprocessing.py      # Text preprocessing (tokenization, lemmatization, etc.)
│   │   ├── tfidf_representation.py # TF-IDF vectorization
│   │   ├── sentence_scoring.py   # Different scoring methods
│   │   ├── summarizer.py         # Summary generation
│   │   └── evaluation.py         # ROUGE metric evaluation
│   ├── api.py                     # FastAPI backend server
│   ├── main.py                    # CLI script for command-line usage
│   ├── run_summarization.py       # Wrapper script for CLI usage
│   ├── requirements.txt           # Python dependencies
│   └── venv/                      # Python virtual environment
├── frontend/
│   ├── src/
│   │   ├── App.js                # Main React component
│   │   ├── components/           # React components
│   │   └── ...
│   └── package.json              # React dependencies
├── data/
│   ├── papers/                   # Input research papers
│   ├── references/               # Reference summaries (for evaluation)
│   └── summaries/                # Generated summaries
└── README.md
```

## Installation

### 1. Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

### 2. Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install Node.js dependencies:
```bash
npm install
```

## Usage

### Option 1: Web Interface (Recommended)

1. **Start the backend server** (from backend directory):
```bash
cd backend
source venv/bin/activate
python api.py
```
The API will run on `http://localhost:8000`

2. **Start the React frontend** (in a new terminal):
```bash
cd frontend
npm start
```
The frontend will open at `http://localhost:3000`

3. **Use the web interface**:
   - Upload a PDF or TXT file
   - Select summarization method
   - Adjust summary length (10-50%)
   - Click "Generate Summary"
   - View and copy the summary

### Option 2: Command Line

Run summarization on a single paper (from backend directory):
```bash
cd backend
source venv/bin/activate
python run_summarization.py ../data/papers/paper1.pdf
```

Or process all PDFs in a directory:
```bash
python run_summarization.py ../data/papers/
```

### Option 3: With Evaluation

If you have reference summaries, evaluate against them:
```bash
python run_summarization.py ../data/papers/paper1.pdf ../data/references/paper1_ref.txt
```

### Programmatic Usage

```python
from nlp.preprocessing import TextPreprocessor
from nlp.tfidf_representation import TFIDFRepresentation
from nlp.sentence_scoring import SentenceScorer
from nlp.summarizer import Summarizer

# Load text (from backend directory)
text = open("../data/papers/paper1.txt").read()

# Preprocess
preprocessor = TextPreprocessor()
sentences, processed_sentences = preprocessor.preprocess_text(text)

# TF-IDF
tfidf = TFIDFRepresentation()
tfidf_matrix = tfidf.fit_transform(processed_sentences)

# Score sentences
scorer = SentenceScorer(tfidf_matrix.toarray())
scores = scorer.tfidf_position_bias()

# Generate summary
summarizer = Summarizer(sentences, scores)
summary = summarizer.generate_summary(top_percent=0.3)
print(summary)
```

## Implemented Methods

1. **First-N Baseline**: Selects first 5 sentences
2. **Random Baseline**: Randomly selects 5 sentences
3. **TF-IDF Only**: Scores by sum of TF-IDF values
4. **TF-IDF + Position**: Adds bias for intro/conclusion sentences (Recommended)
5. **TF-IDF + Length Normalization**: Normalizes scores by sentence length

## Evaluation Metrics

The system uses ROUGE metrics:
- **ROUGE-1**: Unigram overlap
- **ROUGE-2**: Bigram overlap
- **ROUGE-L**: Longest common subsequence

## API Endpoints

When the backend is running, you can access:

- `GET /` - Health check
- `POST /api/summarize` - Upload file and get summary
- `POST /api/summarize-text` - Summarize text directly
- `GET /api/methods` - Get list of available methods

## Workflow

1. **Text Preprocessing**: Sentence and word tokenization, lowercasing, stop-word removal, lemmatization
2. **TF-IDF Representation**: Convert sentences to numerical vectors
3. **Sentence Scoring**: Assign importance scores using different methods
4. **Summary Generation**: Select top sentences and reorder by original position
5. **Evaluation**: Compare against reference summaries using ROUGE

## Data Format

### Input Papers

**Format**: Plain text files (`.txt`) or PDF files (`.pdf`)

**How to prepare your papers**:
1. Create a `.txt` file for each research paper (e.g., `paper1.txt`, `paper2.txt`)
2. Copy and paste the **full text** of the research paper into the file
3. Or upload PDF files directly through the web interface

**Important**:
- Save as plain text (`.txt` format), not PDF, Word, or other formats
- Ensure sentences end with proper punctuation (`.`, `!`, `?`)
- The system will automatically handle sentence splitting and processing
- You can include line breaks and paragraphs - the system processes the full text

### Reference Summaries (Optional)

**Format**: Plain text files (`.txt`)

**Purpose**: Used for evaluation with ROUGE metrics

**How to prepare**:
1. Create a `.txt` file with the reference summary (e.g., `paper1_ref.txt`)
2. The reference summary should be the ground truth summary you want to compare against
3. Match the naming: if your paper is `paper1.txt`, the reference should be `paper1_ref.txt`

Place your papers in `data/papers/` and reference summaries in `data/references/`.

## Notes

- Default summary length is 30% of original sentences
- Position bias gives 1.5x weight to first 20% of sentences and 1.3x to last 20%
- All methods preserve original sentence order in the final summary
- The web interface supports drag-and-drop file uploads
- PDF files are automatically extracted and processed