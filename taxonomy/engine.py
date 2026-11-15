from typing import List, Dict, Any, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .taxonomy_data import TAXONOMY_DATABASE

class TaxonomyEngine:
    def __init__(self):
        self.domains = list(TAXONOMY_DATABASE.keys())
        self._build_index()

    def _build_index(self):
        # Create corpus for domain and sub-role matching
        self.domain_texts = []
        for domain, roles in TAXONOMY_DATABASE.items():
            combined_role_text = " ".join([f"{r['title']} {r['primary_focus']} {' '.join(r.get('tier1_skills', []))}" for r in roles])
            self.domain_texts.append(f"{domain} {combined_role_text}")
        
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        self.domain_vectors = self.vectorizer.fit_transform(self.domain_texts)

    def resolve_domain(self, user_query: str) -> str:
        """Finds closest matching domain for arbitrary user text."""
        query_vec = self.vectorizer.transform([user_query])
        sims = cosine_similarity(query_vec, self.domain_vectors)[0]
        best_idx = int(np.argmax(sims))
        if sims[best_idx] > 0.05:
            return self.domains[best_idx]
        # Default fallback
        return self.domains[0]

    def branch_roles(self, domain_or_query: str) -> Dict[str, Any]:
        """
        Computes similarity against sub-branches and generates 3-5 probabilistic role profiles.
        """
        matched_domain = self.resolve_domain(domain_or_query)
        roles = TAXONOMY_DATABASE.get(matched_domain, [])
        
        # Rank branches based on similarity if query is specific
        query_vec = self.vectorizer.transform([domain_or_query])
        role_texts = [f"{r['title']} {r['primary_focus']}" for r in roles]
        if role_texts:
            role_vecs = self.vectorizer.transform(role_texts)
            scores = cosine_similarity(query_vec, role_vecs)[0]
            ranked_indices = np.argsort(scores)[::-1]
            ranked_roles = [roles[i] for i in ranked_indices]
        else:
            ranked_roles = roles

        return {
            "domain": matched_domain,
            "branches": ranked_roles[:5]
        }

    def list_all_domains(self) -> List[str]:
        return self.domains
