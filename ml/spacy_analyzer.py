import spacy
from typing import Dict, List
from collections import Counter


class SpacyAnalyzer:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except Exception as e:
            print(f"spaCy model load failed: {e}")
            self.nlp = None

    def analyze_text(self, text: str) -> Dict:
        if not self.nlp or not text.strip():
            return {"status": "error"}

        doc = self.nlp(text)

        errors = self._style_checks(doc)
        stats = self._stats(doc)
        suggestions = self._suggestions(stats)

        return {
            "status": "success",
            "errors": errors,
            "stats": stats,
            "suggestions": suggestions,
        }

    def _style_checks(self, doc) -> List[Dict]:
        errors = []
        sentences = list(doc.sents)

        for i, sent in enumerate(sentences, 1):
            words = [t for t in sent if t.is_alpha]
            if len(words) <= 2:
                errors.append({
                    "type": "short_sentence",
                    "message": f"Sentence {i} is too short ({len(words)} words)",
                })
            if len(words) > 35:
                errors.append({
                    "type": "long_sentence",
                    "message": f"Sentence {i} is too long ({len(words)} words)",
                })

        content_words = [
            t.text.lower()
            for t in doc
            if t.is_alpha and not t.is_stop and len(t.text) > 3
        ]

        counts = Counter(content_words)
        for word, c in counts.items():
            if c >= 3:
                errors.append({
                    "type": "repetition",
                    "message": f'Word "{word}" repeated {c} times',
                })

        return errors

    def _stats(self, doc) -> Dict:
        words = [t for t in doc if t.is_alpha]
        sentences = list(doc.sents)

        if not words or not sentences:
            return {}

        avg_sentence = len(words) / len(sentences)
        lexical_div = len(set(t.text.lower() for t in words)) / len(words) * 100

        readability = max(
            1,
            min(10, round(10 - (avg_sentence * 0.2), 1))
        )

        return {
            "total_words": len(words),
            "total_sentences": len(sentences),
            "avg_sentence_length": avg_sentence,
            "lexical_diversity": round(lexical_div, 1),
            "readability_score": readability,
        }

    def _suggestions(self, stats: Dict) -> List[str]:
        suggestions = []

        if stats.get("avg_sentence_length", 0) < 8:
            suggestions.append("Try combining short sentences.")

        if stats.get("avg_sentence_length", 0) > 20:
            suggestions.append("Consider splitting long sentences.")

        if stats.get("lexical_diversity", 100) < 40:
            suggestions.append("Increase vocabulary variety.")

        if stats.get("readability_score", 10) < 5:
            suggestions.append("Simplify sentence structure.")

        return suggestions
