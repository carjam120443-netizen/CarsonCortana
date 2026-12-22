from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QPushButton, QScrollArea, QVBoxLayout, QWidget, QComboBox
)

from assistant import Assistant

APP_DIR = Path(__file__).resolve().parent
ICON_PATH = APP_DIR / "assets" / "carson-cortana.svg"

STYLE = """
QMainWindow, QWidget#root { background: #101318; color: #e8edf5; }
QWidget { font-family: 'Segoe UI'; font-size: 10pt; color: #e8edf5; }
QFrame#sidebar { background: #0b0e13; border-right: 1px solid #202936; }
QLabel#brand { color: #f1f5fb; font-size: 15pt; font-weight: 700; }
QLabel#muted { color: #8492a6; }
QLabel#eyebrow { color: #43a5ff; font-size: 9pt; font-weight: 700; letter-spacing: 2px; }
QLabel#hero { color: #f4f7fc; font-size: 23pt; font-weight: 600; }
QLabel#orb { color: #168cff; font-size: 48pt; }
QLabel#aiStatus { color: #f0c36d; font-size: 9pt; font-weight: 600; padding: 6px 10px; background: #24202a; border: 1px solid #493d2c; border-radius: 8px; }
QPushButton { background: #192331; color: #dce8f8; border: 1px solid #2b3b50; border-radius: 9px; padding: 10px 14px; }
QPushButton:hover { background: #20354d; border-color: #168cff; }
QPushButton#nav { text-align: left; background: transparent; border: 0; padding: 12px; color: #9aa9bd; }
QPushButton#nav:hover { background: #172231; color: #fff; }
QPushButton#primary { background: #087fe5; color: white; border: 0; font-weight: 600; }
QLineEdit, QComboBox { background: #171d27; border: 1px solid #2b394b; border-radius: 10px; padding: 12px; color: #f3f7fc; }
QScrollArea { border: 0; background: #101318; }
QScrollArea QWidget#qt_scrollarea_viewport { background: #101318; }
QFrame#message { background: #171e29; border: 1px solid #263448; border-radius: 12px; }
QFrame#userMessage { background: #102d49; border: 1px solid #174c78; border-radius: 12px; }
"""

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Carson Cortana")
        if ICON_PATH.exists():
            self.setWindowIcon(QIcon(str(ICON_PATH)))
        self.resize(1050, 720)
        self.setMinimumSize(780, 560)
        self.assistant = Assistant()

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(205)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(16, 22, 16, 18)
        brand = QLabel("◉  CARSON")
        brand.setObjectName("brand")
        side.addWidget(brand)
        sub = QLabel("CORTANA  /  1.0")
        sub.setObjectName("eyebrow")
        side.addWidget(sub)
        side.addSpacing(24)
        for label in ("⌂   Home", "◷   Activity", "▦   System status"):
            button = QPushButton(label)
            button.setObjectName("nav")
            side.addWidget(button)
        side.addStretch()
        side.addWidget(QLabel("LOCAL-FIRST • PRIVATE"))
        side.addWidget(QLabel("No API key required"))
        layout.addWidget(sidebar)

        content = QVBoxLayout()
        content.setContentsMargins(30, 24, 30, 24)
        content.setSpacing(16)
        layout.addLayout(content, 1)

        top = QHBoxLayout()
        title = QLabel("Assistant")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.DemiBold))
        top.addWidget(title)
        top.addStretch()
        self.mode = QComboBox()
        self.mode.addItems(["Offline commands", "Ollama (local AI)"])
        self.mode.currentIndexChanged.connect(self.change_mode)
        top.addWidget(self.mode)
        self.ai_status = QLabel("AI: Checking Ollama…")
        self.ai_status.setObjectName("aiStatus")
        top.addWidget(self.ai_status)
        content.addLayout(top)

        hero = QFrame()
        hero.setObjectName("message")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(24, 18, 24, 18)
        hero_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        eyebrow = QLabel("CARSON CORTANA IS ONLINE")
        eyebrow.setObjectName("eyebrow")
        hero_layout.addWidget(eyebrow, alignment=Qt.AlignmentFlag.AlignCenter)
        orb = QLabel("◉")
        orb.setObjectName("orb")
        orb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero_layout.addWidget(orb)
        headline = QLabel("What can I help you with?")
        headline.setObjectName("hero")
        headline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero_layout.addWidget(headline)
        hint = QLabel("Try 'what time is it', 'open Notepad', or 'show system info'.")
        hint.setObjectName("muted")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero_layout.addWidget(hint)
        content.addWidget(hero)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { background: #101318; border: 0; }")
        self.messages = QWidget()
        self.messages.setStyleSheet("background: transparent;")
        self.message_layout = QVBoxLayout(self.messages)
        self.message_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.message_layout.setSpacing(10)
        self.scroll.setWidget(self.messages)
        self.scroll.viewport().setStyleSheet("background: #101318;")
        content.addWidget(self.scroll, 1)

        composer = QHBoxLayout()
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Ask Carson something…")
        self.entry.returnPressed.connect(self.send)
        send_button = QPushButton("Send  ➤")
        send_button.setObjectName("primary")
        send_button.clicked.connect(self.send)
        composer.addWidget(self.entry, 1)
        composer.addWidget(send_button)
        content.addLayout(composer)

        footer = QLabel("Prototype build  •  Local processing by default")
        footer.setObjectName("muted")
        content.addWidget(footer)

        self.status_timer = QTimer(self)
        self.status_timer.setInterval(8000)
        self.status_timer.timeout.connect(self.refresh_ai_status)
        self.status_timer.start()
        self.refresh_ai_status()
        self.add_message(
            "Carson",
            "Hey! I'm Carson Cortana. Try 'help', 'what time is it', 'open Notepad', or 'show system info'.",
        )

    def change_mode(self, index: int):
        self.assistant.use_ollama = index == 1
        if index:
            self.refresh_ai_status()
            self.add_message(
                "Carson",
                "Local AI mode selected. I'll check Ollama before sending messages. "
                "Offline commands remain available.",
            )
        else:
            self.add_message(
                "Carson",
                "Offline command mode selected. Time, date, system info, and app shortcuts work without AI.",
            )

    def refresh_ai_status(self):
        state, message = self.assistant.check_ollama_status()
        colors = {
            "ready": ("#9be7b0", "#14291e", "#285d3b"),
            "offline": ("#f0c36d", "#24202a", "#493d2c"),
            "missing": ("#f0c36d", "#24202a", "#493d2c"),
            "error": ("#f09b9b", "#2b1b20", "#63313b"),
        }
        foreground, background, border = colors[state]
        self.ai_status.setText(message)
        self.ai_status.setStyleSheet(
            f"color: {foreground}; background: {background}; border: 1px solid {border}; "
            "border-radius: 8px; padding: 6px 10px; font-size: 9pt; font-weight: 600;"
        )

    def add_message(self, speaker: str, text: str, user: bool = False):
        card = QFrame()
        card.setObjectName("userMessage" if user else "message")
        box = QVBoxLayout(card)
        box.setContentsMargins(14, 10, 14, 10)
        name = QLabel(speaker.upper())
        name.setObjectName("eyebrow")
        body = QLabel(text)
        body.setStyleSheet("color: #e8edf5; background: transparent;")
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(name)
        box.addWidget(body)
        self.message_layout.addWidget(card)
        QTimer.singleShot(
            30,
            lambda: self.scroll.verticalScrollBar().setValue(
                self.scroll.verticalScrollBar().maximum()
            ),
        )

    def send(self):
        prompt = self.entry.text().strip()
        if not prompt:
            return
        self.entry.clear()
        self.add_message("You", prompt, True)
        self.add_message("Carson", self.assistant.respond(prompt))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    if ICON_PATH.exists():
        app.setWindowIcon(QIcon(str(ICON_PATH)))
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
