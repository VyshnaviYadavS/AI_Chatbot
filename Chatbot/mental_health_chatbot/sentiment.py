import nltk
from textblob import TextBlob

try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt")

try:
    nltk.data.find("corpora/stopwords")
except LookupError:
    nltk.download("stopwords")

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

class SentimentAnalyzer:
    """Perform sentiment and keyword analysis on user input."""

    SAFE_KEYWORDS = [
        "happy", "sad", "stress", "anxious", "angry", "tired",
        "lonely", "confused", "motivated", "breathe", "sleep",
        "hydrate", "study", "rest"
    ]

    def __init__(self):
        self.stop_words = set(stopwords.words("english"))

    def analyze(self, text: str) -> dict:
        blob = TextBlob(text)
        polarity = round(blob.sentiment.polarity, 3)
        subjectivity = round(blob.sentiment.subjectivity, 3)
        tokens = self._tokenize(text)
        cleaned = [token.lower() for token in tokens if token.isalpha() and token.lower() not in self.stop_words]
        return {
            "polarity": polarity,
            "subjectivity": subjectivity,
            "tokens": cleaned,
            "sentiment": self._describe_sentiment(polarity)
        }

    def _tokenize(self, text: str):
        try:
            return word_tokenize(text)
        except Exception:
            return text.split()

    def _describe_sentiment(self, polarity: float) -> str:
        if polarity >= 0.35:
            return "positive"
        if polarity <= -0.25:
            return "negative"
        return "neutral"

    def extract_keywords(self, text: str):
        tokens = self._tokenize(text)
        return [token.lower() for token in tokens if token.isalpha() and token.lower() not in self.stop_words]
