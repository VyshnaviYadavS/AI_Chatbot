import json
import os
from datetime import datetime

class MemoryManager:
    """Load and save user conversation memory and profile data."""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.data = {
            "user_name": "Guest",
            "last_mood": "neutral",
            "recent_context": [],
            "conversations": []
        }
        self.load_memory()

    def load_memory(self):
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as file:
                    self.data = json.load(file)
            except (json.JSONDecodeError, OSError):
                self.data = {
                    "user_name": "Guest",
                    "last_mood": "neutral",
                    "recent_context": [],
                    "conversations": []
                }
        else:
            self.save_memory()

    def save_memory(self):
        try:
            with open(self.file_path, "w", encoding="utf-8") as file:
                json.dump(self.data, file, indent=2, ensure_ascii=False)
        except OSError:
            pass

    def get_user_name(self) -> str:
        return self.data.get("user_name", "Guest")

    def update_user_name(self, user_name: str):
        if user_name and user_name.strip():
            self.data["user_name"] = user_name.strip()
            self.save_memory()

    def update_last_mood(self, mood: str):
        self.data["last_mood"] = mood or "neutral"
        self.save_memory()

    def add_message(self, sender: str, message: str, mood: str = None):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = {
            "sender": sender,
            "message": message,
            "timestamp": timestamp,
            "mood": mood or ""
        }
        self.data["conversations"].append(entry)
        if len(self.data["conversations"]) > 200:
            self.data["conversations"] = self.data["conversations"][-200:]
        self._refresh_recent_context()
        self.save_memory()

    def _refresh_recent_context(self):
        history = self.data.get("conversations", [])
        self.data["recent_context"] = [entry["message"] for entry in history[-10:]]

    def get_recent_context(self, limit: int = 5):
        return self.data.get("recent_context", [])[-limit:]

    def export_conversations(self, output_path: str):
        try:
            with open(output_path, "w", encoding="utf-8") as file:
                json.dump(self.data, file, indent=2, ensure_ascii=False)
            return True
        except OSError:
            return False

    def clear_conversations(self):
        self.data["conversations"] = []
        self.data["recent_context"] = []
        self.save_memory()
