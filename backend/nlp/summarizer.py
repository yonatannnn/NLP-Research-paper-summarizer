"""
Summary Generation Module
Selects top sentences and generates the final summary.
"""

import numpy as np


class Summarizer:
    """Handles summary generation from sentence scores."""
    
    def __init__(self, sentences, scores):
        """
        Initialize with sentences and their scores.
        
        Args:
            sentences: List of original sentences
            scores: numpy array of scores for each sentence
        """
        self.sentences = sentences
        self.scores = scores
        self.n_sentences = len(sentences)
    
    def generate_summary(self, top_n=None, top_percent=None):
        """
        Generate summary by selecting top sentences.
        
        Args:
            top_n: Number of top sentences to select (if specified)
            top_percent: Percentage of sentences to select (if specified, e.g., 0.3 for 30%)
            
        Returns:
            str: Generated summary
        """
        if top_n is None and top_percent is None:
            # Default to top 30%
            top_percent = 0.3
        
        # Determine number of sentences to select
        if top_n is not None:
            n_select = min(top_n, self.n_sentences)
        else:
            n_select = max(1, int(self.n_sentences * top_percent))
        
        # Rank sentences by score (highest to lowest)
        ranked_indices = np.argsort(self.scores)[::-1]
        
        # Select top N sentences
        selected_indices = ranked_indices[:n_select]
        
        # Reorder by original position in document
        selected_indices = np.sort(selected_indices)
        
        # Combine selected sentences with proper spacing
        summary_sentences = [self.sentences[i] for i in selected_indices]
        
        # Join sentences properly - ensure proper spacing and punctuation
        summary = ''
        for i, sent in enumerate(summary_sentences):
            sent = sent.strip()
            if not sent:
                continue
            # Ensure sentence ends with punctuation
            if not sent[-1] in '.!?':
                sent += '.'
            # Add space before sentence if not first
            if i > 0:
                summary += ' '
            summary += sent
        
        return summary.strip()
    
    def get_selected_indices(self, top_n=None, top_percent=None):
        """
        Get indices of selected sentences (for analysis).
        
        Args:
            top_n: Number of top sentences to select
            top_percent: Percentage of sentences to select
            
        Returns:
            numpy array: Indices of selected sentences (sorted by original position)
        """
        if top_n is None and top_percent is None:
            top_percent = 0.3
        
        if top_n is not None:
            n_select = min(top_n, self.n_sentences)
        else:
            n_select = max(1, int(self.n_sentences * top_percent))
        
        ranked_indices = np.argsort(self.scores)[::-1]
        selected_indices = ranked_indices[:n_select]
        selected_indices = np.sort(selected_indices)
        
        return selected_indices
