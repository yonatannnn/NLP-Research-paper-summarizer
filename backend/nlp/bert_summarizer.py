"""
BERT-based Extractive Summarization
Uses pre-trained BERT models to get contextual embeddings for sentences.
"""

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class BERTSummarizer:
    """BERT-based extractive summarization using sentence embeddings."""
    
    def __init__(self):
        """Initialize BERT model for sentence embeddings."""
        self.model = None
        self.tokenizer = None
        self._load_model()
    
    def _load_model(self):
        """Load BERT model and tokenizer."""
        try:
            from transformers import AutoModel, AutoTokenizer
            import torch
            
            # Use a lightweight BERT model for sentence embeddings
            # Using 'sentence-transformers/all-MiniLM-L6-v2' which is fast and efficient
            # Alternative: 'bert-base-uncased' for better quality but slower
            model_name = 'sentence-transformers/all-MiniLM-L6-v2'
            
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModel.from_pretrained(model_name)
            self.model.eval()  # Set to evaluation mode
            
            # Use CPU by default (can be changed to GPU if available)
            self.device = torch.device('cpu')
            self.model.to(self.device)
            
        except ImportError as e:
            self.model = None
            self.tokenizer = None
            raise ImportError(
                f"transformers and torch are required for BERT summarization. "
                f"Install with: pip install transformers torch. Error: {str(e)}"
            )
        except Exception as e:
            self.model = None
            self.tokenizer = None
            raise RuntimeError(f"Failed to load BERT model: {str(e)}")
    
    def get_sentence_embeddings(self, sentences):
        """
        Get BERT embeddings for sentences.
        
        Args:
            sentences: List of sentence strings
            
        Returns:
            numpy array: Sentence embeddings of shape (n_sentences, embedding_dim)
        """
        import torch
        
        if self.model is None or self.tokenizer is None:
            raise RuntimeError("BERT model not loaded. Please install transformers and torch.")
        
        if not sentences:
            return np.array([])
        
        # Tokenize and encode sentences
        encoded_input = self.tokenizer(
            sentences,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors='pt'
        )
        
        # Move to device
        encoded_input = {k: v.to(self.device) for k, v in encoded_input.items()}
        
        # Get embeddings
        with torch.no_grad():
            model_output = self.model(**encoded_input)
            # Use mean pooling of token embeddings
            # Shape: (batch_size, seq_len, hidden_size) -> (batch_size, hidden_size)
            embeddings = model_output.last_hidden_state
            # Mean pooling: average over sequence length dimension
            attention_mask = encoded_input['attention_mask']
            embeddings = embeddings * attention_mask.unsqueeze(-1)
            embeddings = embeddings.sum(dim=1) / attention_mask.sum(dim=1, keepdim=True)
        
        # Convert to numpy
        embeddings = embeddings.cpu().numpy()
        
        return embeddings
    
    def score_sentences(self, sentences, use_centroid=True):
        """
        Score sentences using BERT embeddings.
        
        Args:
            sentences: List of sentence strings
            use_centroid: If True, score by similarity to document centroid (default True)
                         If False, use average pairwise similarity
        
        Returns:
            numpy array: Scores for each sentence
        """
        if not sentences:
            return np.array([])
        
        if len(sentences) == 1:
            return np.array([1.0])
        
        # Get sentence embeddings
        embeddings = self.get_sentence_embeddings(sentences)
        
        if use_centroid:
            # Score by similarity to document centroid
            centroid = embeddings.mean(axis=0, keepdims=True)
            scores = cosine_similarity(embeddings, centroid).flatten()
        else:
            # Score by average similarity to all other sentences
            similarity_matrix = cosine_similarity(embeddings)
            # Remove self-similarity (diagonal)
            np.fill_diagonal(similarity_matrix, 0)
            scores = similarity_matrix.mean(axis=1)
        
        # Normalize scores to be non-negative
        scores = scores - scores.min()
        if scores.max() > 0:
            scores = scores / scores.max()
        
        return scores

