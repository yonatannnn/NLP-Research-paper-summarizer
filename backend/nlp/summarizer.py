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
    
    def _select_sentences(self, top_n=None, top_percent=None):
        """
        Select top sentences by score, ordered by original position.

        Args:
            top_n: Number of top sentences to select (if specified)
            top_percent: Percentage of sentences to select (if specified, e.g., 0.3 for 30%)

        Returns:
            list[str]: Selected sentences in document order, with proper punctuation
        """
        if top_n is None and top_percent is None:
            top_percent = 0.3

        if top_n is not None:
            n_select = min(top_n, self.n_sentences)
        else:
            n_select = max(1, int(self.n_sentences * top_percent))

        ranked_indices = np.argsort(self.scores)[::-1]
        selected_indices = np.sort(ranked_indices[:n_select])

        sentences = []
        for i in selected_indices:
            sent = self.sentences[i].strip()
            if not sent:
                continue
            if sent[-1] not in '.!?':
                sent += '.'
            sentences.append(sent)

        return sentences

    def generate_summary(self, top_n=None, top_percent=None):
        """
        Generate summary by selecting top sentences.

        Args:
            top_n: Number of top sentences to select (if specified)
            top_percent: Percentage of sentences to select (if specified, e.g., 0.3 for 30%)

        Returns:
            str: Generated summary as a single joined string
        """
        sentences = self._select_sentences(top_n, top_percent)
        return ' '.join(sentences)

    def get_summary_sentences(self, top_n=None, top_percent=None):
        """
        Get the individual summary sentences as a list.

        Args:
            top_n: Number of top sentences to select (if specified)
            top_percent: Percentage of sentences to select (if specified, e.g., 0.3 for 30%)

        Returns:
            list[str]: Selected sentences in document order
        """
        return self._select_sentences(top_n, top_percent)
    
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
