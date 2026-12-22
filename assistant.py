from __future__ import annotations

from datetime import datetime
import platform
import subprocess

import psutil
import requests


class Assistant:
    def __init__(self):
        self.use_ollama = False
        self.ollama_base_url = "http://localhost:11434"
        self.ollama_url = f"{self.ollama_base_url}/api/chat"
        self.model = "qwen2.5:3b"

    def check_ollama_status(self) -> tuple[str, str]:
        """Return a short state and a user-facing explanation for the local AI connection."""
        try:
            response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=1.5)
            response.raise_for_status()
            models = response.json().get("models", [])
            installed = {
                str(item.get("name", "")).strip()
                for item in models if isinstance(item, dict)
            }
            if self.model in installed or any(
                name.split(":")[0] == self.model.split(":")[0] for name in installed
            ):
                return ("ready", f"AI ready · {self.model}")
            return ("missing", f"Ollama is running · {self.model} isn't downloaded")
        except requests.ConnectionError:
            return ("offline", "AI unavailable · Ollama isn't running")
        except (requests.RequestException, ValueError, TypeError):
            return ("error", "AI status unavailable · check Ollama")

    def system_info(self) -> str:
        memory = psutil.virtual_memory()
        try:
            disk = psutil.disk_usage("C:\\")
            disk_line = f"C: drive: {disk.percent}% used ({disk.free // (1024**3)} GB free)"
        except (OSError, ValueError):
            disk_line = "C: drive: unavailable"
        return (
            f"System: {platform.system()} {platform.release()}\n"
            f"Computer: {platform.node()}\n"
            f"Processor: {platform.processor() or 'Not reported'}\n"
            f"Memory: {memory.percent}% used ({memory.used // (1024**3)} / {memory.total // (1024**3)} GB)\n"
            f"{disk_line}"
        )

    def respond(self, prompt: str) -> str:
        command = prompt.lower().strip().rstrip(".!?")
        if command in {"help", "what can you do", "commands"}:
            return (
                "I can tell you the current time and date, open Notepad or Calculator, "
                "show system information, and chat with a local Ollama model when enabled."
            )
        if command in {"what time is it", "time", "current time", "tell me the time"}:
            now = datetime.now().astimezone()
            return f"It's {now.strftime('%I:%M %p').lstrip('0')}."
        if command in {"what date is it", "what is the date", "date", "today's date", "todays date"}:
            now = datetime.now().astimezone()
            return f"Today is {now.strftime('%A, %B')} {now.day}, {now.year}."
        if command in {"show system info", "system info", "computer info", "pc info"}:
            return self.system_info()
        if command in {"open notepad", "launch notepad", "start notepad"}:
            try:
                subprocess.Popen(["notepad.exe"])
                return "Opening Notepad."
            except OSError as exc:
                return f"I couldn't open Notepad: {exc}"
        if command in {"open calculator", "launch calculator", "start calculator"}:
            try:
                subprocess.Popen(["calc.exe"])
                return "Opening Calculator."
            except OSError as exc:
                return f"I couldn't open Calculator: {exc}"
        if self.use_ollama:
            return self.ask_ollama(prompt)
        return (
            "I'm in offline-command mode. Try 'what time is it', 'what date is it', "
            "'help', 'open Notepad', 'open Calculator', or 'show system info'. "
            "Select Ollama mode for local AI conversations."
        )

    def ask_ollama(self, prompt: str) -> str:
        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.model,
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "You are Carson Cortana, a concise and helpful Windows desktop assistant. "
                                "Never claim an action happened unless it did. "
                                "Never ask users to run arbitrary shell commands."
                            ),
                        },
                        {"role": "user", "content": prompt},
                    ],
                    "stream": False,
                },
                timeout=90,
            )
            response.raise_for_status()
            return response.json()["message"]["content"].strip()
        except requests.ConnectionError:
            return "I can't connect to Ollama. Start Ollama, then try again. Offline commands still work."
        except requests.Timeout:
            return "Ollama took too long to respond. Try again in a moment."
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 404:
                return f"The model {self.model} isn't installed in Ollama yet. Download it in Ollama, then try again."
            return f"Ollama returned an HTTP error: {exc}"
        except requests.RequestException:
            return "I couldn't communicate with Ollama. Check that it's running and try again."
        except (KeyError, ValueError, TypeError):
            return "Ollama returned a response I couldn't understand."
