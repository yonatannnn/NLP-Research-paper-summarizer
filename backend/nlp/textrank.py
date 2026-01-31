"""
TextRank Implementation
Graph-based extractive summarization using PageRank algorithm.
"""

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class TextRank:
    """Implements TextRank algorithm for extractive summarization."""
    
    def __init__(self, similarity_threshold=0.1, damping_factor=0.85, max_iter=100, tol=1e-6):
        """
        Initialize TextRank.
        
        Args:
            similarity_threshold: Minimum similarity to create an edge (default 0.1)
            damping_factor: Damping factor for PageRank (default 0.85)
            max_iter: Maximum iterations for PageRank (default 100)
            tol: Convergence tolerance (default 1e-6)
        """
        self.similarity_threshold = similarity_threshold
        self.damping_factor = damping_factor
        self.max_iter = max_iter
        self.tol = tol
    
    def build_similarity_matrix(self, sentence_vectors):
        """
        Build similarity matrix between sentences.
        
        Args:
            sentence_vectors: numpy array of shape (n_sentences, n_features)
            
        Returns:
            numpy array: Similarity matrix of shape (n_sentences, n_sentences)
        """
        n_sentences = len(sentence_vectors)
        
        # Compute cosine similarity between all sentence pairs
        similarity_matrix = cosine_similarity(sentence_vectors)
        
        # Apply threshold - only keep edges above threshold
        similarity_matrix[similarity_matrix < self.similarity_threshold] = 0
        
        # Remove self-loops
        np.fill_diagonal(similarity_matrix, 0)
        
        return similarity_matrix
    
    def pagerank(self, similarity_matrix):
        """
        Apply PageRank algorithm to similarity matrix.
        
        Args:
            similarity_matrix: numpy array of shape (n_sentences, n_sentences)
            
        Returns:
            numpy array: PageRank scores for each sentence
        """
        n_sentences = similarity_matrix.shape[0]
        
        # Normalize similarity matrix to create transition matrix
        # Each row should sum to 1 (or 0 if no outgoing edges)
        row_sums = similarity_matrix.sum(axis=1)
        row_sums[row_sums == 0] = 1  # Avoid division by zero
        transition_matrix = similarity_matrix / row_sums[:, np.newaxis]
        
        # Initialize PageRank scores uniformly
        scores = np.ones(n_sentences) / n_sentences
        
        # Iterate until convergence
        for _ in range(self.max_iter):
            prev_scores = scores.copy()
            
            # PageRank update: (1-d) * uniform + d * transition_matrix^T * scores
            scores = (1 - self.damping_factor) / n_sentences + \
                     self.damping_factor * transition_matrix.T.dot(scores)
            
            # Check convergence
            if np.linalg.norm(scores - prev_scores) < self.tol:
                break
        
        return scores
    
    def score_sentences(self, sentence_vectors):
        """
        Score sentences using TextRank algorithm.
        
        Args:
            sentence_vectors: numpy array of shape (n_sentences, n_features)
            
        Returns:
            numpy array: TextRank scores for each sentence
        """
        if len(sentence_vectors) == 0:
            return np.array([])
        
        if len(sentence_vectors) == 1:
            return np.array([1.0])
        
        # Build similarity matrix
        similarity_matrix = self.build_similarity_matrix(sentence_vectors)
        
        # Apply PageRank
        scores = self.pagerank(similarity_matrix)
        
        return scores



