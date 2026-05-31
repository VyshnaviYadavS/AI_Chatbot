from collections import Counter

class MoodTracker:
    """Tracks mood history and provides simple dashboard data."""

    def __init__(self):
        self.history = []
        self.stats = Counter()

    def update_mood(self, mood: str):
        mood_key = mood or "neutral"
        self.history.append(mood_key)
        self.stats[mood_key] += 1

    def get_recent_moods(self, limit: int = 5):
        return self.history[-limit:]

    def get_statistics(self):
        return dict(self.stats)

    def get_progress_summary(self) -> str:
        if not self.history:
            return "No mood history has been recorded yet."
        latest = self.history[-1]
        counts = self.stats.most_common()
        summary = [f"Latest mood: {latest.capitalize()}"]
        summary.extend([f"{mood.capitalize()}: {count}" for mood, count in counts[:4]])
        return " | ".join(summary)
