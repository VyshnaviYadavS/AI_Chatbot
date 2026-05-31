import random

class WellnessTips:
    """Wellness tips and suggestions for mental health support."""

    TIPS = {
        "breathing": [
            "Try 4-7-8 breathing: inhale for 4, hold for 7, exhale for 8.",
            "Pause and take three slow, deep breaths to calm your nervous system.",
            "Focus on the air moving in and out of your body for one minute."
        ],
        "relaxation": [
            "Take a short walk outside and notice how your body feels.",
            "Stretch gently and release tension from your shoulders and neck.",
            "Play soft music and focus on one soothing sound at a time."
        ],
        "meditation": [
            "Try a 5-minute guided meditation and let your thoughts settle.",
            "Sit quietly and follow the rhythm of your breath.",
            "Notice sensations in your body without judging them."
        ],
        "sleep": [
            "Create a calm bedtime routine by dimming lights and avoiding screens.",
            "Aim for a consistent sleep schedule, even on weekends.",
            "Limit caffeine in the evening and wind down with a warm drink."
        ],
        "hydration": [
            "Drink a glass of water and notice how refreshed it makes you feel.",
            "Keep a reusable bottle nearby so you can sip frequently.",
            "Staying hydrated can help your mind feel more balanced."
        ],
        "study_break": [
            "Take a five-minute break after every focused study block.",
            "Step away from your desk and stretch your legs for a mental reset.",
            "Use a timer to alternate between work and short rest periods."
        ],
        "coping": [
            "Name three things you can control in this moment.",
            "Write down one small goal and celebrate completing it.",
            "Reach out to someone you trust and share how you're feeling."
        ],
    }

    @classmethod
    def get_tip(cls, category: str) -> str:
        key = category if category in cls.TIPS else "relaxation"
        return random.choice(cls.TIPS[key])

    @classmethod
    def get_random_tip(cls) -> str:
        return random.choice([tip for tips in cls.TIPS.values() for tip in tips])
