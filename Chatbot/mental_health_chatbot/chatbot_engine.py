import random
import re
from sentiment import SentimentAnalyzer
from quotes import MoodQuotes
from wellness_tips import WellnessTips

class ChatBotEngine:
    """Core AI-style engine for mood detection, intent recognition, and response selection."""

    MOOD_KEYWORDS = {
        "happy": ["happy", "glad", "joy", "excited", "good", "great", "smile", "peaceful"],
        "sad": ["sad", "down", "depressed", "unhappy", "tearful", "lonely", "hurt"],
        "stressed": ["stressed", "stress", "overwhelmed", "pressure", "burned out", "anxious"],
        "anxious": ["anxious", "nervous", "worried", "panic", "fear", "uneasy"],
        "angry": ["angry", "mad", "frustrated", "upset", "annoyed", "resentful"],
        "lonely": ["lonely", "alone", "isolated", "left out", "abandoned"],
        "demotivated": ["unmotivated", "demotivated", "stuck", "drained", "lost", "hopeless"],
        "tired": ["tired", "exhausted", "sleepy", "drained", "fatigued", "worn out"],
        "confused": ["confused", "uncertain", "lost", "unsure", "mixed up", "puzzled"],
    }

    INTENT_KEYWORDS = {
        "breathing": ["breathing", "breathe", "breath", "relaxation exercise"],
        "relaxation": ["relaxation", "calm", "relax", "stress relief", "relaxing"],
        "meditation": ["meditation", "meditate", "mindfulness", "mindful", "guided"],
        "sleep": ["sleep", "rest", "insomnia", "bedtime", "tired"],
        "hydration": ["hydrate", "water", "thirsty", "drinks", "hydration"],
        "study": ["study", "exam", "homework", "focus", "revision", "test"],
        "quote": ["quote", "motivation", "inspiration", "motivational"],
        "affirmation": ["affirmation", "affirm", "positive statement", "encouragement"],
        "tip": ["tip", "advice", "suggestion", "recommendation"],
        "progress": ["progress", "improve", "better", "growth", "change"],
    }

    SELF_HARM_PATTERNS = [
        "i want to die",
        "i want to hurt myself",
        "kill myself",
        "hurt myself",
        "die",
        "suicide",
        "not worth living",
        "end it all",
        "give up",
    ]

    SUPPORTIVE_MESSAGES = {
        "happy": [
            "It's wonderful to hear that you're feeling good. Keep nurturing that energy.",
            "Enjoying positive moments is important — celebrate your progress.",
        ],
        "sad": [
            "I'm sorry you're feeling down. It's okay to take your time and care for yourself.",
            "Sad moments can feel heavy, but you are not alone with them.",
        ],
        "stressed": [
            "That sounds overwhelming. Try one small step to simplify your day.",
            "When stress builds up, a gentle pause and deep breath can help you reset.",
        ],
        "anxious": [
            "Anxiety can be exhausting. Let's focus on comfort and grounding.",
            "A calm moment and some compassionate self-talk may help you feel steadier.",
        ],
        "angry": [
            "Anger is a valid emotion. You can create space to express it safely.",
            "Taking a quiet break may help you see what you need right now.",
        ],
        "lonely": [
            "Feeling lonely is hard. You deserve connection and kindness.",
            "Reaching out to someone you trust can bring warmth and understanding.",
        ],
        "demotivated": [
            "It's okay to feel unmotivated. Small steps still move you forward.",
            "You don't need to be perfect—just gentle with yourself as you continue.",
        ],
        "tired": [
            "Rest is a legitimate need. Your body and mind deserve a pause.",
            "Allow yourself some relaxation before trying to push again.",
        ],
        "confused": [
            "Confusion can be a sign that you're learning something new.",
            "You can take a breath and explore one idea at a time.",
        ],
        "neutral": [
            "I'm here to support you. Tell me more about how you're feeling.",
            "It's okay to share anything on your mind — I'm listening.",
        ],
    }

    def __init__(self):
        self.sentiment = SentimentAnalyzer()
        self.user_name = "Guest"
        self.previous_mood = "neutral"

    def contains_self_harm(self, text: str) -> bool:
        cleaned = text.lower()
        return any(pattern in cleaned for pattern in self.SELF_HARM_PATTERNS)

    def detect_mood(self, text: str, sentiment_data: dict) -> str:
        cleaned = text.lower()
        for mood, tokens in self.MOOD_KEYWORDS.items():
            if any(token in cleaned for token in tokens):
                return mood

        if sentiment_data["sentiment"] == "positive":
            return "happy"
        if sentiment_data["sentiment"] == "negative":
            if sentiment_data["polarity"] <= -0.5:
                return "sad"
            return "stressed"
        return "neutral"

    def detect_intent(self, text: str) -> str:
        cleaned = text.lower()
        for intent, tokens in self.INTENT_KEYWORDS.items():
            if any(token in cleaned for token in tokens):
                return intent
        return "support"

    def detect_name(self, text: str) -> str:
        name_patterns = [r"my name is ([a-zA-Z ]+)", r"i am ([a-zA-Z ]+)", r"i'm ([a-zA-Z ]+)"]
        cleaned = text.lower()
        for pattern in name_patterns:
            match = re.search(pattern, cleaned)
            if match:
                candidate = match.group(1).strip()
                if len(candidate) > 1 and len(candidate.split()) <= 3:
                    return candidate.title()
        return ""

    def safety_response(self) -> str:
        return (
            "Your safety is important. Please contact a trusted friend, family member, counselor, "
            "local emergency service, or mental health professional immediately. You do not have to face this alone."
        )

    def build_support_message(self, mood: str) -> str:
        messages = self.SUPPORTIVE_MESSAGES.get(mood, self.SUPPORTIVE_MESSAGES["neutral"])
        return random.choice(messages)

    def build_resource_message(self, intent: str, mood: str) -> str:
        if intent == "breathing":
            return f"Here's a breathing suggestion: {WellnessTips.get_tip('breathing')}"
        if intent == "relaxation":
            return f"Try this relaxation idea: {WellnessTips.get_tip('relaxation')}"
        if intent == "meditation":
            return f"A meditation suggestion for you: {WellnessTips.get_tip('meditation')}"
        if intent == "sleep":
            return f"Sleep support: {WellnessTips.get_tip('sleep')}"
        if intent == "hydration":
            return f"Hydration reminder: {WellnessTips.get_tip('hydration')}"
        if intent == "study":
            return f"Study break reminder: {WellnessTips.get_tip('study')}"
        if intent == "quote":
            return f"Motivational quote: {MoodQuotes.get_quote(mood)}"
        if intent == "affirmation":
            return f"Positive affirmation: {MoodQuotes.get_affirmation()}"
        if intent == "progress":
            return "Progress is personal. Celebrate the small wins and remember every step counts."
        return self.build_support_message(mood)

    def generate_response(self, text: str, user_name: str = "Guest") -> dict:
        user_name = user_name or "Guest"
        text = text.strip()
        if not text:
            return {
                "message": "Please share how you're feeling or what you'd like help with.",
                "mood": "neutral",
                "intent": "support",
            }

        if self.contains_self_harm(text):
            return {"message": self.safety_response(), "mood": "crisis", "intent": "safety"}

        new_name = self.detect_name(text)
        if new_name:
            self.user_name = new_name
            return {
                "message": f"Nice to meet you, {self.user_name}. I'm MindMate and I'm here to support your wellbeing.",
                "mood": "happy",
                "intent": "support",
            }

        sentiment_data = self.sentiment.analyze(text)
        mood = self.detect_mood(text, sentiment_data)
        intent = self.detect_intent(text)

        response_parts = []
        if intent != "support":
            response_parts.append(self.build_resource_message(intent, mood))
            if intent in ["breathing", "relaxation", "meditation", "sleep", "hydration", "study"]:
                response_parts.append(self.build_support_message(mood))
        else:
            response_parts.append(self.build_support_message(mood))
            response_parts.append(MoodQuotes.get_affirmation())

        if mood == "happy":
            response_parts.append("Would you like a positive quote or a quick wellness tip?")
        elif mood in ["stressed", "anxious", "tired"]:
            response_parts.append("Take a moment to breathe, then tell me what helps you feel safer.")
        elif mood == "lonely":
            response_parts.append("I'm listening and here with you. You can share anything you like.")

        message = " ".join(response_parts).strip()
        self.previous_mood = mood

        return {
            "message": message,
            "mood": mood,
            "intent": intent,
            "sentiment": sentiment_data,
        }
