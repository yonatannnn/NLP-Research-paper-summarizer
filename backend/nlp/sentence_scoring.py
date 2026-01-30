"""
Sentence Scoring Module
Implements different methods to score sentence importance.
"""

import numpy as np


class SentenceScorer:
    """Handles different sentence scoring methods."""
    
    def __init__(self, tfidf_matrix):
        """
        Initialize with TF-IDF matrix.
        
        Args:
            tfidf_matrix: numpy array of shape (n_sentences, n_features)
        """
        self.tfidf_matrix = tfidf_matrix
        self.n_sentences = tfidf_matrix.shape[0]
    
    def tfidf_sum(self):
        """
        Method A: TF-IDF Sum
        Sum all TF-IDF values for words in each sentence.
        
        Returns:
            numpy array: Scores for each sentence
        """
        # Sum across all features (words) for each sentence
        scores = np.array(self.tfidf_matrix.sum(axis=1)).flatten()
        return scores
    
    def tfidf_position_bias(self, intro_weight=1.5, conclusion_weight=1.3):
        """
        Method B: TF-IDF + Position Bias
        Give bonus points to sentences at the beginning or end.
        
        Args:
            intro_weight: Multiplier for first 20% of sentences
            conclusion_weight: Multiplier for last 20% of sentences
            
        Returns:
            numpy array: Scores for each sentence
        """
        # Start with TF-IDF sum
        scores = self.tfidf_sum()
        
        # Calculate position indices
        intro_end = int(self.n_sentences * 0.2)
        conclusion_start = int(self.n_sentences * 0.8)
        
        # Apply position bias
        for i in range(self.n_sentences):
            if i < intro_end:
                # Introduction sentences
                scores[i] *= intro_weight
            elif i >= conclusion_start:
                # Conclusion sentences
                scores[i] *= conclusion_weight
        
        return scores
    
    def tfidf_length_normalization(self):
        """
        Method C: TF-IDF + Length Normalization
        Divide TF-IDF score by number of words in sentence.
        
        Returns:
            numpy array: Scores for each sentence
        """
        # Get TF-IDF sum
        scores = self.tfidf_sum()
        
        # Count non-zero features (words) in each sentence
        word_counts = np.array((self.tfidf_matrix > 0).sum(axis=1)).flatten()
        
        # Avoid division by zero
        word_counts = np.where(word_counts == 0, 1, word_counts)
        
        # Normalize by length
        normalized_scores = scores / word_counts
        
        return normalized_scores
    
    def baseline_first_n(self, n=5):
        """
        Baseline: First N sentences
        Returns scores where first N sentences get score 1, others get 0.
        
        Args:
            n: Number of sentences to select from the beginning
            
        Returns:
            numpy array: Scores for each sentence
        """
        scores = np.zeros(self.n_sentences)
        scores[:n] = 1.0
        return scores
    
    def baseline_random(self, n=5, seed=42):
        """
        Baseline: Random selection
        Returns scores where n random sentences get score 1, others get 0.
        
        Args:
            n: Number of sentences to randomly select
            seed: Random seed for reproducibility
            
        Returns:
            numpy array: Scores for each sentence
        """
        np.random.seed(seed)
        scores = np.zeros(self.n_sentences)
        random_indices = np.random.choice(self.n_sentences, size=min(n, self.n_sentences), replace=False)
        scores[random_indices] = 1.0
        return scores
