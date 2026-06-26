"""
backend/utils/ai_triage.py
Complaint priority and sentiment analysis.
Stub implementation — replace with your NLP/ML logic.
"""

_HIGH_KEYWORDS = [
    "fire", "smoke", "accident", "injury", "assault", "harassment",
    "theft", "robbery", "medical", "emergency", "danger", "unsafe",
    "broken", "flood", "derail",
]

_NEGATIVE_KEYWORDS = [
    "terrible", "worst", "horrible", "disgusting", "unacceptable",
    "awful", "pathetic", "rude", "useless", "dirty", "broken",
    "failed", "never", "fraud", "scam",
]

_POSITIVE_KEYWORDS = ["good", "great", "excellent", "thank", "helpful", "clean", "smooth"]


def triage_complaint(description: str, category: str) -> dict:
    """
    Returns:
      {
        "priority": "high" | "medium" | "low",
        "sentiment": "negative" | "neutral" | "positive"
      }
    """
    text = (description + " " + category).lower()

    # Priority
    if any(kw in text for kw in _HIGH_KEYWORDS):
        priority = "high"
    elif category in ("Security", "Coach Maintenance"):
        priority = "high"
    elif len(description) > 200:
        priority = "medium"
    else:
        priority = "low"

    # Sentiment
    neg = sum(1 for kw in _NEGATIVE_KEYWORDS if kw in text)
    pos = sum(1 for kw in _POSITIVE_KEYWORDS if kw in text)
    if neg > pos:
        sentiment = "negative"
    elif pos > neg:
        sentiment = "positive"
    else:
        sentiment = "neutral"

    return {"priority": priority, "sentiment": sentiment}
