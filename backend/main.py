"""
Main Script
Runs all summarization techniques and generates comparison results.
"""

import os
import sys
from pathlib import Path

from nlp.preprocessing import TextPreprocessor
from nlp.tfidf_representation import TFIDFRepresentation
from nlp.sentence_scoring import SentenceScorer
from nlp.summarizer import Summarizer
from nlp.evaluation import Evaluator


def load_text_file(file_path):
    """Load text from a file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def load_pdf_file(file_path):
    """Load text from a PDF file."""
    try:
        import PyPDF2
        text = ""
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text
    except ImportError:
        print("Error: PyPDF2 is not installed. Please run: pip install PyPDF2")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading PDF {file_path}: {e}")
        return ""


def load_file(file_path):
    """Load text from a file (supports .txt and .pdf)."""
    file_path = Path(file_path)
    if file_path.suffix.lower() == '.pdf':
        return load_pdf_file(file_path)
    else:
        return load_text_file(file_path)


def run_summarization_method(text, method_name, top_percent=0.3):
    """
    Run a single summarization method.
    
    Args:
        text: Input text to summarize
        method_name: Name of the method to use
        top_percent: Percentage of sentences to include in summary
        
    Returns:
        str: Generated summary
    """
    # Preprocessing
    preprocessor = TextPreprocessor()
    sentences, processed_sentences = preprocessor.preprocess_text(text)
    
    if len(sentences) == 0:
        return ""
    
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
        raise ValueError(f"Unknown method: {method_name}")
    
    # Generate Summary
    summarizer = Summarizer(sentences, scores)
    summary = summarizer.generate_summary(top_percent=top_percent)
    
    return summary


def compare_methods(text, reference_summary=None, top_percent=0.3):
    """
    Compare all summarization methods.
    
    Args:
        text: Input text to summarize
        reference_summary: Optional reference summary for evaluation
        top_percent: Percentage of sentences to include in summary
        
    Returns:
        dict: Results for each method
    """
    methods = [
        "first_n",
        "random",
        "tfidf_only",
        "tfidf_position",
        "tfidf_length"
    ]
    
    results = {}
    evaluator = Evaluator()
    
    print("Running summarization methods...")
    for method in methods:
        print(f"  - {method}")
        summary = run_summarization_method(text, method, top_percent)
        results[method] = {
            'summary': summary,
            'scores': None
        }
        
        # Evaluate if reference is provided
        if reference_summary:
            scores = evaluator.evaluate(summary, reference_summary)
            results[method]['scores'] = scores
    
    return results


def print_comparison_table(results):
    """Print a formatted comparison table."""
    print("\n" + "="*70)
    print("COMPARISON OF SUMMARIZATION TECHNIQUES")
    print("="*70)
    print(f"{'Method':<30} {'ROUGE-1':<12} {'ROUGE-2':<12} {'ROUGE-L':<12}")
    print("-"*70)
    
    method_names = {
        'first_n': 'First-N Baseline',
        'random': 'Random Baseline',
        'tfidf_only': 'TF-IDF Only',
        'tfidf_position': 'TF-IDF + Position',
        'tfidf_length': 'TF-IDF + Length Norm'
    }
    
    for method, data in results.items():
        method_display = method_names.get(method, method)
        if data['scores']:
            r1 = f"{data['scores']['rouge1']:.3f}"
            r2 = f"{data['scores']['rouge2']:.3f}"
            rl = f"{data['scores']['rougeL']:.3f}"
            print(f"{method_display:<30} {r1:<12} {r2:<12} {rl:<12}")
        else:
            print(f"{method_display:<30} {'N/A':<12} {'N/A':<12} {'N/A':<12}")
    
    print("="*70)


def process_single_paper(paper_path, reference_path=None, output_dir=None):
    """Process a single paper and optionally save results."""
    print(f"\n{'='*70}")
    print(f"Processing: {Path(paper_path).name}")
    print(f"{'='*70}")
    
    # Load paper
    text = load_file(paper_path)
    if not text or len(text.strip()) < 100:
        print(f"Warning: Could not extract sufficient text from {paper_path}")
        return None
    
    # Load reference if provided
    reference_summary = None
    if reference_path and Path(reference_path).exists():
        reference_summary = load_file(reference_path)
    
    # Run comparison
    results = compare_methods(text, reference_summary, top_percent=0.3)
    
    # Print results
    if reference_summary:
        print_comparison_table(results)
    
    # Save results if output directory specified
    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        paper_name = Path(paper_path).stem
        
        # Save summary for best method (TF-IDF + Position)
        best_summary = results.get('tfidf_position', {}).get('summary', '')
        if best_summary:
            # Ensure output_dir is relative to project root
            if output_dir:
                output_dir = Path(output_dir)
            else:
                project_root = Path(__file__).parent.parent
                output_dir = project_root / "data" / "summaries"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_file = output_dir / f"{paper_name}_summary.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"Summary for: {Path(paper_path).name}\n")
                f.write("="*70 + "\n\n")
                f.write(best_summary)
            print(f"\nSummary saved to: {output_file}")
    
    return results


def main():
    """Main function to run the summarization pipeline."""
    if len(sys.argv) > 1:
        input_path = sys.argv[1]
        
        # Check if it's a directory or single file
        input_path = Path(input_path)
        
        if input_path.is_dir():
            # Process all PDFs in directory
            pdf_files = list(input_path.glob("*.pdf"))
            if not pdf_files:
                print(f"No PDF files found in {input_path}")
                return
            
            print(f"Found {len(pdf_files)} PDF files")
            # Set output directory relative to project root
            project_root = Path(__file__).parent.parent
            output_dir = project_root / "data" / "summaries"
            
            all_results = {}
            for pdf_file in sorted(pdf_files):
                results = process_single_paper(pdf_file, output_dir=output_dir)
                if results:
                    all_results[pdf_file.name] = results
            
            # Print overall summary
            print("\n" + "="*70)
            print("PROCESSING COMPLETE")
            print("="*70)
            print(f"Processed {len(all_results)} papers")
            print(f"Summaries saved to: {output_dir}")
            
        else:
            # Single file
            text = load_file(input_path)
            
            reference_file = None
            if len(sys.argv) > 2:
                reference_file = sys.argv[2]
                reference_summary = load_file(reference_file)
            else:
                reference_summary = None
            
            # Run comparison
            results = compare_methods(text, reference_summary, top_percent=0.3)
            
            # Print results
            if reference_summary:
                print_comparison_table(results)
            
            # Print summaries
            print("\n" + "="*70)
            print("GENERATED SUMMARIES")
            print("="*70)
            for method, data in results.items():
                print(f"\n{method.upper()}:")
                print("-" * 70)
                summary = data['summary']
                if len(summary) > 500:
                    print(summary[:500] + "...")
                else:
                    print(summary)
    else:
        print("Usage: python main.py <input_file_or_directory> [reference_summary_file]")
        print("\nExamples:")
        print("  python main.py ../data/papers/paper1.pdf")
        print("  python main.py ../data/papers/paper1.pdf ../data/references/paper1_ref.txt")
        print("  python main.py ../data/papers/  # Process all PDFs in directory")


if __name__ == "__main__":
    main()
