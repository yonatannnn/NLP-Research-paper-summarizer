"""
TF-IDF Sentence Representation Module
Converts sentences into numerical TF-IDF vectors.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np


class TFIDFRepresentation:
    """Handles TF-IDF vectorization of sentences."""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer()
        self.tfidf_matrix = None
        self.vocabulary = None
    
    def fit_transform(self, processed_sentences):
        """
        Fit TF-IDF vectorizer and transform sentences.
        
        Args:
            processed_sentences: List of lists of words (preprocessed)
            
        Returns:
            numpy array: TF-IDF matrix (n_sentences x n_features)
        """
        # Convert processed sentences back to strings for TfidfVectorizer
        sentence_strings = [' '.join(sentence) for sentence in processed_sentences]
        
        # Fit and transform
        self.tfidf_matrix = self.vectorizer.fit_transform(sentence_strings)
        self.vocabulary = self.vectorizer.vocabulary_
        
        return self.tfidf_matrix
    
    def transform(self, processed_sentences):
        """
        Transform new sentences using fitted vectorizer.
        
        Args:
            processed_sentences: List of lists of words (preprocessed)
            
        Returns:
            numpy array: TF-IDF matrix
        """
        sentence_strings = [' '.join(sentence) for sentence in processed_sentences]
        return self.vectorizer.transform(sentence_strings)
    
    def get_sentence_vectors(self):
        """Get the TF-IDF matrix as a dense array."""
        if self.tfidf_matrix is not None:
            return self.tfidf_matrix.toarray()
        return None
