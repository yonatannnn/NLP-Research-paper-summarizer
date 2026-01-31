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
    
    def tfidf_combined_statistical(self, tfidf_weight=0.7, position_weight=0.2, length_weight=0.1, 
                                    intro_weight=1.5, conclusion_weight=1.3):
        """
        Approach 1: TF-IDF + Statistical Features (Enhanced)
        Combines TF-IDF score, position bias, and length normalization.
        
        Args:
            tfidf_weight: Weight for TF-IDF component (default 0.7)
            position_weight: Weight for position component (default 0.2)
            length_weight: Weight for length normalization (default 0.1)
            intro_weight: Multiplier for first 3 sentences
            conclusion_weight: Multiplier for last 3 sentences
            
        Returns:
            numpy array: Combined scores for each sentence
        """
        # Normalize weights to sum to 1
        total_weight = tfidf_weight + position_weight + length_weight
        tfidf_weight /= total_weight
        position_weight /= total_weight
        length_weight /= total_weight
        
        # 1. TF-IDF component (normalized)
        tfidf_scores = self.tfidf_sum()
        if tfidf_scores.max() > 0:
            tfidf_scores = tfidf_scores / tfidf_scores.max()
        
        # 2. Position component
        position_scores = np.ones(self.n_sentences)
        # Boost first 3 sentences
        first_n = min(3, self.n_sentences)
        position_scores[:first_n] = intro_weight
        # Boost last 3 sentences
        last_n = min(3, max(0, self.n_sentences - 3))
        if last_n < self.n_sentences:
            position_scores[last_n:] = conclusion_weight
        # Normalize position scores
        if position_scores.max() > 0:
            position_scores = position_scores / position_scores.max()
        
        # 3. Length normalization component (penalize very short/long)
        word_counts = np.array((self.tfidf_matrix > 0).sum(axis=1)).flatten()
        word_counts = np.where(word_counts == 0, 1, word_counts)
        # Ideal length is around median, penalize deviations
        median_length = np.median(word_counts)
        length_scores = 1.0 / (1.0 + np.abs(word_counts - median_length) / median_length)
        # Normalize
        if length_scores.max() > 0:
            length_scores = length_scores / length_scores.max()
        
        # Combine all components
        combined_scores = (tfidf_weight * tfidf_scores + 
                          position_weight * position_scores + 
                          length_weight * length_scores)
        
        return combined_scores