import pytest
from app.models.chat_models import MessagePart
from app.services.nlp_service import NLPService


def test_intent_detection_coding():
    query = "Write a python function to compute the fibonacci sequence"
    intent, confidence = NLPService.detect_intent(query)
    assert intent == "coding"
    assert confidence >= 0.70


def test_intent_detection_college_faq():
    query = "What courses are available in college and what are the library timings?"
    intent, confidence = NLPService.detect_intent(query)
    assert intent == "college_faq"
    assert confidence >= 0.70


def test_intent_detection_college_faq_placements():
    query = "Tell me about campus placements and internships for final year students"
    intent, confidence = NLPService.detect_intent(query)
    assert intent == "college_faq"
    assert confidence >= 0.70


def test_intent_detection_greeting():
    query = "Hello, good morning!"
    intent, confidence = NLPService.detect_intent(query)
    assert intent == "greeting"
    assert confidence >= 0.65


def test_intent_detection_reasoning():
    query = "Why does ice float on water? Explain the molecular difference"
    intent, confidence = NLPService.detect_intent(query)
    assert intent == "reasoning"
    assert confidence >= 0.65


def test_intent_detection_creative():
    query = "Draft a polite email to a client requesting project status update"
    intent, confidence = NLPService.detect_intent(query)
    assert intent == "creative"
    assert confidence >= 0.65


def test_system_prompt_enrichment():
    base = "You are a helpful assistant"
    enriched_code = NLPService.build_system_prompt(base, "coding")
    assert "clean, modern, and production-ready code" in enriched_code

    enriched_college = NLPService.build_system_prompt(base, "college_faq")
    assert "College FAQ Knowledge" in enriched_college


def test_conversation_memory_pruning():
    history = [
        MessagePart(role="user", content=f"Message {i}" * 50)
        for i in range(30)
    ]
    pruned = NLPService.prune_conversation_memory(history, max_turns=10)
    assert len(pruned) <= 10
    assert pruned[-1].content.startswith("Message 29")

