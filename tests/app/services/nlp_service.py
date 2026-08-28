import re
from typing import List, Tuple, Dict, Any
from app.models.chat_models import MessagePart


class NLPService:
    """NLP utility service for intent detection, conversation memory management, and prompt engineering."""

    # Comprehensive College FAQ Knowledge base for domain awareness
    COLLEGE_FAQ: Dict[str, str] = {
        "courses": "We offer undergraduate and postgraduate programs including BCA (Bachelor of Computer Applications), BBA (Bachelor of Business Administration), B.Com (Bachelor of Commerce), MCA, and MBA with specialized electives in AI, Data Science, and Cloud Computing.",
        "timings": "Regular college operational hours are Monday to Friday from 9:00 AM to 4:30 PM. Administrative offices operate until 5:00 PM.",
        "library": "The Central Library is open Monday through Saturday from 8:30 AM to 6:00 PM, featuring high-speed digital research databases, quiet study pods, online journals (IEEE, ACM), and textbook lending services.",
        "admission": "Admissions for undergraduate and postgraduate cycles open annually in Spring. Candidates can submit their application online via the student admissions portal or in person at the Admissions Office. Merit-based and sports scholarships are available.",
        "placements": "Our dedicated Training & Placement Cell collaborates with top tier tech, financial, and consulting organizations. Annual placement drives, internship bootcamps, and mock interviews are conducted throughout the final year.",
        "facilities": "The campus offers state-of-the-art computer labs, high-speed campus-wide Wi-Fi, air-conditioned seminar halls, sports complexes (indoor and outdoor), hostel accommodations, and hygienic cafeteria facilities.",
        "exams": "End-semester examinations are conducted twice a year (November/December for odd semesters and April/May for even semesters). Continuous internal evaluations comprise assignments, mid-terms, and laboratory assessments.",
        "contact": "For general student inquiries, contact the Helpdesk at helpdesk@college.edu or call the campus front desk during working hours at +1 (800) 555-0199.",
    }

    # Intent classification regex patterns
    PATTERNS: Dict[str, List[re.Pattern]] = {
        "coding": [
            re.compile(r"\b(code|function|class|bug|error|script|python|javascript|typescript|html|css|sql|api|fastapi|flask|endpoint|debug|algorithm|async|promise|decorator|git|react|vue|database|query|regex|variable|loop|recursion|stack|array|json)\b", re.IGNORECASE),
            re.compile(r"```", re.IGNORECASE),
            re.compile(r"\b(write a program|create a function|implement|syntax|how to code|build an api|fix this bug|traceback)\b", re.IGNORECASE),
        ],
        "college_faq": [
            re.compile(r"\b(college|campus|course|courses|degree|bca|bba|bcom|mca|mba|timing|timings|library|admission|admissions|scholarship|scholarships|placement|placements|internship|internships|faculty|professor|exam|exams|semester|syllabus|hostel|cafeteria|fee|fees|tuition)\b", re.IGNORECASE),
        ],
        "reasoning": [
            re.compile(r"\b(why|how come|explain|analyze|analysis|compare|comparison|difference between|pros and cons|calculate|solve|proof|derive|step by step|logic|rationale|underlying mechanism)\b", re.IGNORECASE),
        ],
        "creative": [
            re.compile(r"\b(write an email|draft|compose|story|poem|essay|rewrite|summarize|summary|headline|slogan|creative|brainstorm|pitch|blog post|script|dialogue)\b", re.IGNORECASE),
        ],
        "greeting": [
            re.compile(r"^(hi|hello|hey|greetings|good morning|good afternoon|good evening|howdy|what's up|sup)\b", re.IGNORECASE),
        ],
    }

    @classmethod
    def detect_intent(cls, text: str) -> Tuple[str, float]:
        """Classify user query intent and return (intent_label, confidence)."""
        cleaned = text.strip()
        if not cleaned:
            return "general", 1.0

        scores: Dict[str, int] = {}
        for intent, patterns in cls.PATTERNS.items():
            score = sum(len(p.findall(cleaned)) for p in patterns)
            if score > 0:
                scores[intent] = score

        if not scores:
            return "general", 0.85

        best_intent = max(scores, key=scores.get)
        confidence = min(0.98, 0.65 + (scores[best_intent] * 0.12))
        return best_intent, round(confidence, 2)

    @classmethod
    def build_system_prompt(cls, base_prompt: str, intent: str) -> str:
        """Enrich system instruction based on detected intent and knowledge base context."""
        additions = []

        if intent == "coding":
            additions.append(
                "Provide clean, modern, and production-ready code with concise explanations. "
                "Always specify the exact language in markdown fenced code blocks (e.g. ```python, ```javascript). "
                "Include edge-case handling and inline comments where appropriate."
            )
        elif intent == "college_faq":
            faq_summary = " | ".join([f"{k.capitalize()}: {v}" for k, v in cls.COLLEGE_FAQ.items()])
            additions.append(
                f"You are equipped with verified College FAQ Knowledge: [{faq_summary}]. "
                "Answer questions regarding college courses, timings, library, admissions, and campus amenities accurately, courteously, and helpfully."
            )
        elif intent == "reasoning":
            additions.append(
                "Structure your explanation with clear logical steps, intuitive analogies, and systematic reasoning."
            )
        elif intent == "creative":
            additions.append(
                "Use an engaging, vivid, and polished tone suited to the requested format and audience."
            )

        if additions:
            clean_base = base_prompt.rstrip(" .")
            return f"{clean_base}. {' '.join(additions)}"
        return base_prompt

    @classmethod
    def prune_conversation_memory(
        cls,
        history: List[MessagePart],
        max_turns: int = 16,
        estimated_max_chars: int = 24000,
    ) -> List[MessagePart]:
        """Sliding-window conversation memory pruner to keep token consumption optimal."""
        if not history:
            return []

        # Keep last `max_turns` messages
        pruned = list(history[-max_turns:])

        # Enforce character/token limit sliding from recent to older
        total_chars = sum(len(m.content) for m in pruned)
        while total_chars > estimated_max_chars and len(pruned) > 2:
            removed = pruned.pop(0)
            total_chars -= len(removed.content)

        return pruned
