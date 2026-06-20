from typing import Dict, Any, List, Tuple
import ollama
from config import DEFAULT_CONFIDENCE_THRESHOLD, OLLAMA_MODEL

class ResponseEngine:
    """
    Builds structured responses using Ollama mistral:latest local LLM for context-aware
    natural answers, with fallback support for when the LLM is unavailable.
    """
    def __init__(self, confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD) -> None:
        self.confidence_threshold = confidence_threshold
        self.model_name = OLLAMA_MODEL

    def get_confidence_details(self, score: float) -> Tuple[str, str]:
        """
        Calculates confidence score percentages and returns qualitative ratings.
        """
        percentage = score * 100
        if percentage >= 90:
            return "Excellent Match", "success"
        elif percentage >= 75:
            return "Good Match", "info"
        elif percentage >= 60:
            return "Fair Match", "warning"
        else:
            return "Weak Match", "danger"

    def format_response(self, query: str, scored_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Parses hybrid search results and structures the final response.
        """
        if not scored_results:
            return self._build_empty_response()

        best_result = scored_results[0]
        best_score = best_result["score"]
        best_faq = best_result["faq"]
        
        match_quality, status_color = self.get_confidence_details(best_score)
        
        # Determine follow-ups (other questions in the same category)
        category = best_faq.get("category", "General")
        follow_ups: List[str] = []
        recommendations: List[Dict[str, Any]] = []

        # Find questions in the same category (excluding the matched one)
        for res in scored_results[1:]:
            faq = res["faq"]
            if faq["question"] != best_faq["question"]:
                if len(follow_ups) < 3 and faq.get("category") == category:
                    follow_ups.append(faq["question"])
                if len(recommendations) < 3:
                    recommendations.append({
                        "question": faq["question"],
                        "score": res["score"],
                        "answer": faq["answer"]
                    })

        # Fallback if no matching categories found
        if not follow_ups:
            for res in scored_results[1:4]:
                follow_ups.append(res["faq"]["question"])

        # Check threshold
        low_confidence = best_score < self.confidence_threshold

        # Generate response using local Ollama LLM
        generated_answer = self._generate_ollama_response(query, scored_results, low_confidence)

        if not low_confidence:
            response = {
                "answer": generated_answer,
                "confidence": best_score,
                "match_quality": match_quality,
                "status_color": status_color,
                "best_question": best_faq["question"],
                "category": category,
                "tag": best_faq["tag"],
                "id": best_faq["id"],
                "top_alternatives": recommendations,
                "suggested_follow_ups": follow_ups,
                "low_confidence": False
            }
        else:
            response = {
                "answer": generated_answer,
                "confidence": best_score,
                "match_quality": "Weak Match",
                "status_color": "danger",
                "best_question": None,
                "category": None,
                "tag": None,
                "id": None,
                "top_alternatives": recommendations,
                "suggested_follow_ups": follow_ups,
                "low_confidence": True
            }

        return response

    def _generate_ollama_response(self, query: str, scored_results: List[Dict[str, Any]], low_confidence: bool) -> str:
        """
        Queries the local Ollama LLM to synthesize a natural response.
        """
        try:
            if not low_confidence and scored_results:
                best_match = scored_results[0]["faq"]
                prompt = f"""
You are a helpful customer support assistant for CodeAlpha. You are given a user question and the most relevant official FAQ entry.
Use the official FAQ entry context to write a polite, concise, and helpful response to the user. Keep the response natural and conversational.
Do not make up facts; only rely on the official answer provided.

Context FAQ:
Question: {best_match['question']}
Answer: {best_match['answer']}

User Question: {query}

Answer:"""
            else:
                alternatives = "\n".join([f"- {res['faq']['question']}" for res in scored_results[:3]])
                prompt = f"""
You are a helpful customer support assistant for CodeAlpha. The user's question is not directly covered in our official FAQs.
Answer the user's question politely and helpful based on your general knowledge.
Politely mention that you couldn't find a direct match in the official FAQs, but suggest that they might be interested in these related topics:
{alternatives}

User Question: {query}

Answer:"""

            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt,
                    },
                ]
            )
            return response['message']['content'].strip()
        except Exception as e:
            # Graceful fallback in case Ollama fails or is offline
            if not low_confidence and scored_results:
                return scored_results[0]["faq"]["answer"]
            return "I'm sorry, I could not find a strong match for your question in the knowledge base, and the local AI assistant is currently offline."

    def _build_empty_response(self) -> Dict[str, Any]:
        return {
            "answer": "No FAQs are loaded in the database. Please upload or reload your database.",
            "confidence": 0.0,
            "match_quality": "Weak Match",
            "status_color": "danger",
            "best_question": None,
            "category": None,
            "tag": None,
            "id": None,
            "top_alternatives": [],
            "suggested_follow_ups": [],
            "low_confidence": True
        }
