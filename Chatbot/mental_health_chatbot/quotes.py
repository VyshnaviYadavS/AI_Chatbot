import random

class MoodQuotes:
    """Provide motivational quotes and affirmations for each mood."""

    QUOTES = {
        "happy": [
            "Your smile is a source of strength; keep shining.",
            "Happiness is the sign that your heart is in the right place.",
            "Enjoy the small moments—they often make the biggest difference."
        ],
        "sad": [
            "It is okay to feel sad sometimes; this feeling will pass.",
            "Your emotions are real, and you are stronger than this moment.",
            "Even the darkest night will end and the sun will rise again."
        ],
        "stressed": [
            "Breathe deeply; tension rises and falls like the tide.",
            "You are capable of handling this one step at a time.",
            "Progress is progress, even when it feels slow."
        ],
        "anxious": [
            "You can create space for calm, one breath at a time.",
            "It's okay to pause and take a gentle moment for yourself.",
            "You are doing your best, and that is enough right now."
        ],
        "angry": [
            "Your feelings are valid—let them be heard safely.",
            "Strong emotions are part of being human. You can move through them.",
            "Taking a moment to breathe can give your mind a clearer path."
        ],
        "lonely": [
            "You are not alone in how you feel, and you matter greatly.",
            "A small connection can brighten your day, even in quiet moments.",
            "You deserve kindness from others and from yourself."
        ],
        "demotivated": [
            "Small progress is still progress, and you are moving forward.",
            "You have overcome hard days before—you can do it again.",
            "A gentle step today can lead to a brighter tomorrow."
        ],
        "tired": [
            "Rest is productive; your body and mind deserve care.",
            "It is okay to slow down and recharge when you need it.",
            "Even quiet recovery is a meaningful step toward feeling better."
        ],
        "confused": [
            "Uncertainty is part of learning; clarity can follow patience.",
            "You can take time to explore what feels right for you.",
            "Asking questions is a strong way to find your next path."
        ],
    }

    AFFIRMATIONS = [
        "You are capable.",
        "You are stronger than you think.",
        "Small progress is still progress.",
        "Your feelings are valid.",
        "You deserve support and compassion."
    ]

    @classmethod
    def get_quote(cls, mood: str) -> str:
        mood_key = mood if mood in cls.QUOTES else "happy"
        return random.choice(cls.QUOTES[mood_key])

    @classmethod
    def get_affirmation(cls) -> str:
        return random.choice(cls.AFFIRMATIONS)
