"""Information Retrieval (IR) Service for Food Names and Culinary Synonyms.

Provides:
1. Tokenization and culinary-aware stemming (e.g. rotis -> roti, curries -> curry).
2. Indian culinary synonym and alias resolution (e.g. bhindi <-> okra, aloo <-> batata <-> potato).
3. Token overlap and Jaccard / F1 similarity scoring.
4. Fast zero-token lookup against past user logs and favorites.
"""
import re
import logging
from typing import List, Set, Dict, Optional, Any

logger = logging.getLogger(__name__)

# Indian culinary synonym bidirectional dictionary (single token stems)
INDIAN_CULINARY_SYNONYMS: Dict[str, Set[str]] = {
    "bhindi": {"okra", "ladyfinger", "bendakaya", "bhendi"},
    "okra": {"bhindi", "ladyfinger", "bendakaya", "bhendi"},
    "ladyfinger": {"bhindi", "okra", "bendakaya", "bhendi"},
    "bhendi": {"bhindi", "okra", "ladyfinger"},
    
    "aloo": {"potato", "batata", "alu"},
    "potato": {"aloo", "batata", "alu"},
    "batata": {"aloo", "potato", "alu"},
    "alu": {"aloo", "potato", "batata"},
    
    "gobi": {"cauliflower", "gobhi", "phoolgobi"},
    "gobhi": {"cauliflower", "gobi", "phoolgobi"},
    "cauliflower": {"gobi", "gobhi", "phoolgobi"},
    
    "palak": {"spinach", "keerai"},
    "spinach": {"palak", "keerai"},
    
    "paneer": {"paneer"},
    
    "chana": {"chole", "chickpea", "chickpeas"},
    "chole": {"chana", "chickpea", "chickpeas"},
    "chickpea": {"chana", "chole", "chickpeas"},
    "chickpeas": {"chana", "chole", "chickpea"},
    
    "rajma": {"rajma"},
    
    "baingan": {"brinjal", "eggplant", "vangi", "aubergine"},
    "brinjal": {"baingan", "eggplant", "vangi", "aubergine"},
    "eggplant": {"baingan", "brinjal", "vangi", "aubergine"},
    "vangi": {"baingan", "brinjal", "eggplant", "aubergine"},
    
    "matar": {"muttar", "pea", "peas"},
    "muttar": {"matar", "pea", "peas"},
    "pea": {"matar", "muttar", "peas"},
    "peas": {"matar", "muttar", "pea"},
    
    "pyaz": {"onion", "kanda"},
    "onion": {"pyaz", "kanda"},
    "kanda": {"pyaz", "onion"},
    
    "tamatar": {"tomato"},
    "tomato": {"tamatar"},
    
    "dahi": {"curd", "yogurt", "yoghurt"},
    "curd": {"dahi", "yogurt", "yoghurt"},
    "yogurt": {"dahi", "curd", "yoghurt"},
    
    "roti": {"chapati", "phulka", "rotli"},
    "chapati": {"roti", "phulka", "rotli"},
    "phulka": {"roti", "chapati", "rotli"},
    
    "chawal": {"rice", "bhat"},
    "rice": {"chawal", "bhat"},
    "bhat": {"rice", "chawal"},
    
    "poha": {"pohe", "aval", "avalakki"},
    "pohe": {"poha"},
    
    "dal": {"daal", "dhal", "lentil", "lentils"},
    "daal": {"dal", "dhal", "lentil", "lentils"},
    
    "methi": {"fenugreek"},
    "fenugreek": {"methi"},
}

# Common culinary stop words that don't differentiate dishes
CULINARY_STOP_WORDS = {
    "and", "with", "in", "of", "style", "authentic", "fresh", "hot", "homemade",
    "home-made", "plate", "bowl", "cup", "serving", "special", "tasty", "delicious"
}


class IRService:
    """Provides Information Retrieval algorithms for matching food descriptions."""

    @staticmethod
    def stem_word(word: str) -> str:
        """Lightweight Porter-like culinary suffix stemmer."""
        w = word.lower().strip()
        if len(w) <= 3:
            return w

        # Common plurals
        if w.endswith("ies") and len(w) > 4:
            return w[:-3] + "y"
        if w.endswith("es") and not w.endswith("pes") and len(w) > 4:
            if w.endswith(("ches", "shes", "sses", "axes", "zoes", "toes")):
                return w[:-2]
        if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
            return w[:-1]

        return w

    @classmethod
    def tokenize(cls, text: str) -> List[str]:
        """Cleans, stems, and tokenizes food name strings into standard terms."""
        if not text:
            return []
        # Replace hyphens and slashes with space, remove symbols
        cleaned = re.sub(r"[^a-zA-Z0-9\s]", " ", text.lower())
        tokens = []
        for word in cleaned.split():
            if word in CULINARY_STOP_WORDS or len(word) < 2:
                continue
            tokens.append(cls.stem_word(word))
        return tokens

    @classmethod
    def expand_synonyms(cls, token: str) -> Set[str]:
        """Returns the token and all known culinary synonyms/aliases."""
        results = {token}
        if token in INDIAN_CULINARY_SYNONYMS:
            for syn in INDIAN_CULINARY_SYNONYMS[token]:
                results.add(cls.stem_word(syn))
        return results

    @classmethod
    def are_tokens_equivalent(cls, t1: str, t2: str) -> bool:
        """Checks if two tokens are identical, stems of each other, or known synonyms."""
        if t1 == t2:
            return True
        st1 = cls.stem_word(t1)
        st2 = cls.stem_word(t2)
        if st1 == st2:
            return True
        syns1 = cls.expand_synonyms(st1)
        if st2 in syns1:
            return True
        syns2 = cls.expand_synonyms(st2)
        return st1 in syns2

    @classmethod
    def calculate_ir_similarity(cls, query: str, target: str) -> float:
        """
        Computes synonym-aware F1 token similarity between query and candidate food string.
        Returns a float between 0.0 and 1.0.
        """
        q_tokens = cls.tokenize(query)
        t_tokens = cls.tokenize(target)

        if not q_tokens or not t_tokens:
            return 0.0

        if q_tokens == t_tokens:
            return 1.0

        # Match tokens with synonyms
        matched_q = 0
        used_target_indices: Set[int] = set()

        for q in q_tokens:
            for idx, t in enumerate(t_tokens):
                if idx in used_target_indices:
                    continue
                if cls.are_tokens_equivalent(q, t):
                    matched_q += 1
                    used_target_indices.add(idx)
                    break

        if matched_q == 0:
            return 0.0

        precision = matched_q / len(q_tokens)
        recall = matched_q / len(t_tokens)
        f1 = (2.0 * precision * recall) / (precision + recall)
        return round(f1, 4)

    @classmethod
    def find_best_match_in_logs(
        cls,
        query: str,
        past_logs: List[Dict[str, Any]],
        threshold: float = 0.65
    ) -> Optional[Dict[str, Any]]:
        """
        Searches past user food logs for the closest semantic food match.
        Returns the best matching food log dict if similarity >= threshold, else None.
        """
        if not query or not past_logs:
            return None

        best_score = 0.0
        best_match = None

        for log in past_logs:
            log_food_name = log.get("food_name") or log.get("name") or ""
            score = cls.calculate_ir_similarity(query, log_food_name)
            if score >= threshold and score > best_score:
                best_score = score
                best_match = dict(log)
                best_match["ir_score"] = score

        return best_match
