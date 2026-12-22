from __future__ import annotations

import platform
import subprocess
import psutil
import requests


class Assistant:
    def __init__(self):
        self.use_ollama = False
        self.ollama_url = "http://localhost:11434/api/chat"
        self.model = "qwen2.5:3b"

    def system_info(self) -> str:
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("C:\\")
        return (
            f"System: {platform.system()} {platform.release()}\\n"
            f"Computer: {platform.node()}\\n"
            f"Processor: {platform.processor() or 'Not reported'}\\n"
            f"Memory: {memory.percent}% used ({memory.used // (1024**3)} / {memory.total // (1024**3)} GB)\\n"
            f"C: drive: {disk.percent}% used ({disk.free // (1024**3)} GB free)"
        )

    def respond(self, prompt: str) -> str:
        command = prompt.lower().strip().rstrip(".!?")
        if command in {"help", "what can you do", "commands"}:
            return "I can open Notepad or Calculator, show system information, and chat with a local Ollama model when enabled."
        if command in {"show system info", "system info", "computer info", "pc info"}:
            return self.system_info()
        if command in {"open notepad", "launch notepad", "start notepad"}:
            subprocess.Popen(["notepad.exe"])
            return "Opening Notepad."
        if command in {"open calculator", "launch calculator", "start calculator"}:
            subprocess.Popen(["calc.exe"])
            return "Opening Calculator."
        if self.use_ollama:
            return self.ask_ollama(prompt)
        return "I'm in offline-command mode. Try 'help', 'open Notepad', 'open Calculator', or 'show system info'. Enable Ollama for local AI conversations."

    def ask_ollama(self, prompt: str) -> str:
        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": "You are Carson Cortana, a concise and helpful Windows desktop assistant. Never claim an action happened unless it did. Never ask users to run arbitrary shell commands."},
                        {"role": "user", "content": prompt},
                    ],
                    "stream": False,
                },
                timeout=90,
            )
            response.raise_for_status()
            return response.json()["message"]["content"].strip()
        except requests.RequestException:
            return "I couldn't reach Ollama. Check that it is installed, running, and that qwen2.5:3b is downloaded."
        except (KeyError, ValueError):
            return "Ollama returned a response I couldn't understand."
