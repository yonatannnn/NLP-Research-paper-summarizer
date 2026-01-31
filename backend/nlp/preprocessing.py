"""
Text Preprocessing Module
Handles sentence tokenization, word tokenization, lowercasing,
stop-word removal, and lemmatization.
"""

import os
import nltk

# Prefer project-local NLTK data (e.g. from backend/download_nltk_data.py)
_nlp_dir = os.path.dirname(os.path.abspath(__file__))
_nltk_data = os.path.join(os.path.dirname(_nlp_dir), "nltk_data")
if os.path.isdir(_nltk_data):
    nltk.data.path.insert(0, _nltk_data)

from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import string
import re

# Download required NLTK data
# Try punkt_tab first (newer NLTK versions)
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    try:
        nltk.download('punkt_tab', quiet=True)
    except Exception:
        # Fallback to old punkt if punkt_tab is not available
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet', quiet=True)

try:
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger', quiet=True)


class TextPreprocessor:
    """Handles all text preprocessing tasks."""
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        self.punctuation = set(string.punctuation)
    
    def clean_text(self, text):
        """Clean text before processing - remove common PDF artifacts."""
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Remove common PDF artifacts (page numbers, headers, etc.)
        import re
        # Remove standalone numbers (likely page numbers)
        text = re.sub(r'\b\d{1,3}\b(?=\s|$)', '', text)
        # Remove very short lines that are likely headers/footers
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            line = line.strip()
            # Keep lines that are substantial (more than 20 chars or contain sentence structure)
            if len(line) > 20 or ('.' in line and len(line) > 10):
                cleaned_lines.append(line)
        text = ' '.join(cleaned_lines)

        # Re-normalize whitespace after regex removals may have left gaps
        text = ' '.join(text.split())

        return text
    
    def preprocess_text(self, text):
        """
        Main preprocessing function.
        
        Args:
            text: Raw text string
            
        Returns:
            tuple: (sentences, processed_sentences)
                - sentences: List of original sentences
                - processed_sentences: List of preprocessed word lists for each sentence
        """
        # Clean text first
        text = self.clean_text(text)
        
        # Step 1: Sentence Tokenization
        sentences = sent_tokenize(text)
        
        # Filter out very short sentences and sentences that don't look like real sentences
        filtered_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            # Keep sentences that:
            # - Are at least 20 characters long
            # - Contain at least 3 words
            # - Don't start with common PDF artifacts
            words = sentence.split()
            if (len(sentence) >= 20 and 
                len(words) >= 3 and
                not sentence.startswith('©') and
                not sentence.lower().startswith('copyright') and
                not re.match(r'^\d+$', sentence.strip()) and
                (not sentence.isupper() or len(sentence) > 50)):  # Allow short uppercase if it's long enough
                filtered_sentences.append(' '.join(sentence.split()))
        
        sentences = filtered_sentences
        
        # Step 2-5: Process each sentence
        processed_sentences = []
        for sentence in sentences:
            # Word Tokenization
            words = word_tokenize(sentence)
            
            # Lowercasing, Stop-word Removal, and Lemmatization
            processed_words = []
            for word in words:
                # Lowercase
                word_lower = word.lower()
                
                # Remove stop words and punctuation
                if word_lower not in self.stop_words and word_lower not in self.punctuation:
                    # Lemmatization
                    lemmatized = self.lemmatizer.lemmatize(word_lower)
                    if lemmatized:  # Skip empty strings
                        processed_words.append(lemmatized)
            
            processed_sentences.append(processed_words)
        
        return sentences, processed_sentences
    
    def get_original_sentences(self, text):
        """Get just the sentence-tokenized text without preprocessing."""
        return sent_tokenize(text)
