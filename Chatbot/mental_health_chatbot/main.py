import os
import threading
import time
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

from chatbot_engine import ChatBotEngine
from memory import MemoryManager
from mood_tracker import MoodTracker

CONVERSATION_FILE = os.path.join(os.path.dirname(__file__), "conversations.json")


class MindMateApp:
    """Tkinter GUI for the MindMate mental wellness chatbot."""

    def __init__(self, root):
        self.root = root
        self.root.title("MindMate - AI Mental Wellness Assistant")
        self.root.geometry("820x700")
        self.root.minsize(760, 640)
        self.root.configure(bg="#11131a")

        self.memory = MemoryManager(CONVERSATION_FILE)
        self.engine = ChatBotEngine()
        self.tracker = MoodTracker()
        self.user_name = self.memory.get_user_name()
        self.theme = "dark"
        self.voice_engine = None

        self._setup_voice_engine()
        self._build_ui()
        self._show_welcome_cards()

    def _setup_voice_engine(self):
        if pyttsx3:
            try:
                self.voice_engine = pyttsx3.init()
                self.voice_engine.setProperty("rate", 165)
                self.voice_engine.setProperty("volume", 0.85)
            except Exception:
                self.voice_engine = None

    def _build_ui(self):
        self._build_header()
        self._build_chat_area()
        self._build_controls()
        self._apply_theme()

    def _build_header(self):
        header_frame = tk.Frame(self.root, bg="#11131a")
        header_frame.pack(fill="x", padx=14, pady=(12, 6))

        self.title_label = tk.Label(
            header_frame,
            text="MindMate",
            font=("Helvetica", 22, "bold"),
            fg="#f2f4f8",
            bg="#11131a"
        )
        self.title_label.pack(side="left")

        self.subtitle_label = tk.Label(
            header_frame,
            text="AI Mental Wellness Assistant",
            font=("Helvetica", 12),
            fg="#8a92a6",
            bg="#11131a"
        )
        self.subtitle_label.pack(side="left", padx=(12, 0), pady=6)

        button_frame = tk.Frame(header_frame, bg="#11131a")
        button_frame.pack(side="right")

        self.export_button = tk.Button(
            button_frame,
            text="Export Chat",
            command=self._export_chat,
            bg="#1f2330",
            fg="#f7f9fd",
            activebackground="#33394d",
            relief="flat",
            padx=12,
            pady=8
        )
        self.export_button.pack(side="right", padx=6)

        self.theme_button = tk.Button(
            button_frame,
            text="Light Mode",
            command=self._toggle_theme,
            bg="#1f2330",
            fg="#f7f9fd",
            activebackground="#33394d",
            relief="flat",
            padx=12,
            pady=8
        )
        self.theme_button.pack(side="right", padx=6)

    def _build_chat_area(self):
        self.chat_container = tk.Frame(self.root, bg="#11131a")
        self.chat_container.pack(fill="both", expand=True, padx=14, pady=(0, 6))

        self.chat_canvas = tk.Canvas(
            self.chat_container,
            bg="#11131a",
            highlightthickness=0,
            bd=0
        )
        self.chat_canvas.pack(side="left", fill="both", expand=True)

        self.scrollbar = tk.Scrollbar(
            self.chat_container,
            command=self.chat_canvas.yview,
            bg="#11131a",
            troughcolor="#11131a",
            activebackground="#5e6d8a"
        )
        self.scrollbar.pack(side="right", fill="y")

        self.chat_canvas.configure(yscrollcommand=self.scrollbar.set)
        self.chat_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self.chat_frame = tk.Frame(self.chat_canvas, bg="#11131a")
        self.chat_canvas.create_window((0, 0), window=self.chat_frame, anchor="nw")
        self.chat_frame.bind("<Configure>", lambda event: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all")))

        self.typing_label = tk.Label(
            self.chat_container,
            text="",
            fg="#9aa3b7",
            bg="#11131a",
            font=("Helvetica", 10, "italic")
        )
        self.typing_label.pack(anchor="w", padx=16, pady=(0, 4))

    def _build_controls(self):
        mood_frame = tk.Frame(self.root, bg="#11131a")
        mood_frame.pack(fill="x", padx=14, pady=(0, 8))

        moods = [
            ("😊", "happy"),
            ("😔", "sad"),
            ("😟", "stressed"),
            ("😡", "angry"),
            ("😴", "tired"),
        ]
        for emoji, mood in moods:
            button = tk.Button(
                mood_frame,
                text=emoji,
                command=lambda m=mood: self._handle_mood_button(m),
                bg="#1f2330",
                fg="#f7f9fd",
                relief="flat",
                padx=12,
                pady=8,
                font=("Helvetica", 14)
            )
            button.pack(side="left", padx=4)

        control_frame = tk.Frame(self.root, bg="#11131a")
        control_frame.pack(fill="x", padx=14, pady=(0, 12))

        self.message_entry = tk.Text(
            control_frame,
            height=3,
            bg="#161821",
            fg="#f7f9fd",
            insertbackground="#f7f9fd",
            wrap="word",
            relief="flat",
            font=("Helvetica", 12)
        )
        self.message_entry.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.message_entry.bind("<Return>", self._enter_pressed)

        side_buttons = tk.Frame(control_frame, bg="#11131a")
        side_buttons.pack(side="right", fill="y")

        self.send_button = tk.Button(
            side_buttons,
            text="Send",
            command=self._send_message,
            bg="#3f82ff",
            fg="#ffffff",
            padx=20,
            pady=12,
            relief="flat",
            font=("Helvetica", 11, "bold")
        )
        self.send_button.pack(fill="x", pady=(0, 8))

        self.clear_button = tk.Button(
            side_buttons,
            text="Clear Chat",
            command=self._confirm_clear,
            bg="#252b40",
            fg="#f7f9fd",
            padx=20,
            pady=12,
            relief="flat",
            font=("Helvetica", 11)
        )
        self.clear_button.pack(fill="x")

        if sr is not None:
            self.voice_button = tk.Button(
                side_buttons,
                text="Voice",
                command=self._capture_voice,
                bg="#2f374e",
                fg="#f7f9fd",
                padx=20,
                pady=12,
                relief="flat",
                font=("Helvetica", 11)
            )
            self.voice_button.pack(fill="x", pady=(8, 0))

    def _show_welcome_cards(self):
        previous_mood = self.memory.data.get("last_mood", "neutral")
        if self.user_name and self.user_name != "Guest":
            greeting = f"Welcome back, {self.user_name}. Last time you mentioned feeling {previous_mood}. How are you feeling today?"
        else:
            greeting = "Hi there! I'm MindMate, your mental wellness assistant. How are you feeling today?"

        self._display_bot_message(greeting)
        self._display_bot_message("You can type your emotions, choose an emoji mood, ask for a breathing exercise, or request a motivational quote.")

    def _on_mousewheel(self, event):
        self.chat_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _enter_pressed(self, event):
        if event.state & 0x0001:
            return
        self._send_message()
        return "break"

    def _handle_mood_button(self, mood_key):
        mood_message = {
            "happy": "I'm feeling happy today.",
            "sad": "I'm feeling sad.",
            "stressed": "I'm feeling stressed and overwhelmed.",
            "angry": "I'm feeling angry right now.",
            "tired": "I'm feeling tired.",
        }.get(mood_key, "I'm sharing my mood.")
        self.message_entry.delete("1.0", tk.END)
        self.message_entry.insert(tk.END, mood_message)
        self._send_message()

    def _send_message(self):
        message = self.message_entry.get("1.0", tk.END).strip()
        if not message:
            return
        self.message_entry.delete("1.0", tk.END)
        self._display_user_message(message)
        self.memory.add_message("user", message)
        self._process_with_typing(message)

    def _process_with_typing(self, message):
        self._show_typing(True)

        def worker():
            time.sleep(0.9)
            response = self.engine.generate_response(message, self.user_name)
            bot_message = response["message"]
            mood = response.get("mood", "neutral")
            self.engine.user_name = self.engine.user_name or self.user_name
            if "user_name" in response:
                self.user_name = response["user_name"]
            if self.engine.user_name and self.engine.user_name != "Guest":
                self.memory.update_user_name(self.engine.user_name)
                self.user_name = self.engine.user_name
            self.memory.update_last_mood(mood)
            self.memory.add_message("bot", bot_message, mood=mood)
            self.tracker.update_mood(mood)
            self.root.after(300, lambda: self._display_bot_message(bot_message))
            self.root.after(300, lambda: self._show_typing(False))
            if pyttsx3 and self.voice_engine:
                self._speak_text(bot_message)

        threading.Thread(target=worker, daemon=True).start()

    def _show_typing(self, active: bool):
        if active:
            self.typing_label.config(text="MindMate is typing...")
        else:
            self.typing_label.config(text="")

    def _display_user_message(self, message: str):
        self._create_message_bubble(message, sender="user")

    def _display_bot_message(self, message: str):
        self._create_message_bubble(message, sender="bot")

    def _create_message_bubble(self, message: str, sender: str = "bot"):
        bubble_frame = tk.Frame(self.chat_frame, bg="#11131a")
        bubble_frame.pack(fill="x", pady=6)

        is_user = sender == "user"
        bg_color = "#3f51b5" if is_user else "#1e2433"
        fg_color = "#ffffff"
        anchor = "e" if is_user else "w"

        bubble_container = tk.Frame(bubble_frame, bg="#11131a")
        bubble_container.pack(anchor=anchor, padx=8)

        bubble = tk.Label(
            bubble_container,
            text=message,
            bg=bg_color,
            fg=fg_color,
            justify="left",
            wraplength=520,
            font=("Helvetica", 12),
            padx=14,
            pady=12,
            bd=0,
            relief="solid"
        )
        bubble.pack(anchor=anchor)

        timestamp = datetime.now().strftime("%I:%M %p")
        time_label = tk.Label(
            bubble_container,
            text=timestamp,
            bg="#11131a",
            fg="#8a92a6",
            font=("Helvetica", 8)
        )
        time_label.pack(anchor=anchor, pady=(4, 0))

        self.root.after(10, lambda: self.chat_canvas.yview_moveto(1.0))

    def _confirm_clear(self):
        if messagebox.askyesno("Clear Chat", "Are you sure you want to clear the chat history?"):
            self._clear_chat()

    def _clear_chat(self):
        for widget in self.chat_frame.winfo_children():
            widget.destroy()
        self.memory.clear_conversations()
        self.tracker = MoodTracker()
        self._show_welcome_cards()

    def _export_chat(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            title="Export chat history"
        )
        if not path:
            return
        success = self.memory.export_conversations(path)
        if success:
            messagebox.showinfo("Export Complete", f"Chat history exported to {path}")
        else:
            messagebox.showerror("Export Failed", "Unable to export chat history.")

    def _toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        self.theme_button.config(text="Dark Mode" if self.theme == "light" else "Light Mode")
        self._apply_theme()

    def _apply_theme(self):
        dark = self.theme == "dark"
        bg = "#11131a" if dark else "#f2f3f8"
        fg = "#f7f9fd" if dark else "#22222a"
        input_bg = "#161821" if dark else "#ffffff"
        button_bg = "#1f2330" if dark else "#d1d6e0"
        button_fg = "#f7f9fd" if dark else "#242734"

        self.root.configure(bg=bg)
        self.chat_container.configure(bg=bg)
        self.chat_canvas.configure(bg=bg)
        self.chat_frame.configure(bg=bg)
        self.typing_label.configure(bg=bg, fg="#9aa3b7" if dark else "#6b7280")
        self.title_label.configure(bg=bg, fg=fg)
        self.subtitle_label.configure(bg=bg, fg="#8a92a6" if dark else "#5b627d")
        self.export_button.configure(bg=button_bg, fg=button_fg)
        self.theme_button.configure(bg=button_bg, fg=button_fg)
        self.message_entry.configure(bg=input_bg, fg=fg)
        self.send_button.configure(bg="#3f82ff", fg="#ffffff")
        self.clear_button.configure(bg=button_bg, fg=button_fg)
        if sr is not None and hasattr(self, "voice_button"):
            self.voice_button.configure(bg=button_bg, fg=button_fg)

    def _capture_voice(self):
        if sr is None:
            messagebox.showwarning("Voice Input", "SpeechRecognition is not installed.")
            return

        recognizer = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                self.typing_label.config(text="Listening for your voice...")
                self.root.update_idletasks()
                audio = recognizer.listen(source, timeout=6)
                self.typing_label.config(text="")
            message = recognizer.recognize_google(audio)
            self.message_entry.delete("1.0", tk.END)
            self.message_entry.insert(tk.END, message)
        except Exception as exc:
            messagebox.showerror("Voice Input", f"Unable to capture voice input: {exc}")
            self.typing_label.config(text="")

    def _speak_text(self, text: str):
        if not self.voice_engine:
            return
        try:
            self.voice_engine.say(text)
            self.voice_engine.runAndWait()
        except Exception:
            pass


def run_app():
    root = tk.Tk()
    app = MindMateApp(root)
    root.mainloop()


if __name__ == "__main__":
    run_app()
