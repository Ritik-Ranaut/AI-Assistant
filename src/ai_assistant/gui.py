from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk

from .app import AssistantApp
from .speech import SpeechRecognizer
from .tts import Speaker


class AssistantGUI:
    def __init__(self) -> None:
        self.app = AssistantApp()
        self.speaker = Speaker(enabled=True)
        self.speech = SpeechRecognizer()

        self.root = tk.Tk()
        self.root.title("Smart Voice Assistant")
        self.root.geometry("1040x680")
        self.root.minsize(900, 580)
        self.root.configure(bg="#f5f7fb")
        self.voice_enabled = tk.BooleanVar(value=True)
        self.status_text = tk.StringVar(value="Ready")
        self.last_intent_text = tk.StringVar(value="No command yet")
        self.ai_mode_text = tk.StringVar(value=self._ai_mode_label())
        self.command_count_text = tk.StringVar(value="0")
        self.memory_count_text = tk.StringVar(value="0")
        self.safety_text = tk.StringVar(value="On")
        self.command_count = 0

        self._setup_styles()
        self._build_layout()
        self._append_message("Assistant", self.app._help(), "assistant")
        self._refresh_memory()

    def run(self) -> None:
        self.root.mainloop()

    def submit_text(self) -> None:
        text = self.command_var.get().strip()
        if not text:
            return
        self.command_var.set("")
        self._handle(text)

    def listen(self) -> None:
        self.status_text.set("Listening...")
        self._append_message("Assistant", "Listening now.", "assistant")
        threading.Thread(target=self._listen_worker, daemon=True).start()

    def run_quick_command(self, command: str) -> None:
        self.command_var.set(command)
        self.submit_text()

    def _setup_styles(self) -> None:
        self.root.option_add("*Font", "{Segoe UI} 10")
        self.colors = {
            "bg": "#f5f7fb",
            "surface": "#ffffff",
            "surface_alt": "#eef2f7",
            "text": "#18202f",
            "muted": "#667085",
            "border": "#d8dee9",
            "primary": "#2563eb",
            "primary_dark": "#1d4ed8",
            "accent": "#dc2626",
            "gold": "#ca8a04",
            "success": "#0f766e",
            "warning": "#b45309",
        }

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=self.colors["bg"])
        style.configure("Surface.TFrame", background=self.colors["surface"])
        style.configure("Sidebar.TFrame", background="#101828")
        style.configure("TLabel", background=self.colors["bg"], foreground=self.colors["text"])
        style.configure("Surface.TLabel", background=self.colors["surface"], foreground=self.colors["text"])
        style.configure("Muted.TLabel", background=self.colors["surface"], foreground=self.colors["muted"])
        style.configure("Sidebar.TLabel", background="#101828", foreground="#ffffff")
        style.configure("SidebarMuted.TLabel", background="#101828", foreground="#98a2b3")
        style.configure("Primary.TButton", background=self.colors["primary"], foreground="#ffffff", borderwidth=0)
        style.map("Primary.TButton", background=[("active", self.colors["primary_dark"])])
        style.configure("Soft.TButton", background=self.colors["surface_alt"], foreground=self.colors["text"], borderwidth=0)
        style.map("Soft.TButton", background=[("active", "#e2e8f0")])
        style.configure("TCheckbutton", background=self.colors["surface"], foreground=self.colors["text"])

    def _build_layout(self) -> None:
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main()

    def _build_sidebar(self) -> None:
        sidebar = ttk.Frame(self.root, style="Sidebar.TFrame", width=250)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)
        sidebar.columnconfigure(0, weight=1)

        title = ttk.Label(sidebar, text="AI Assistant", style="Sidebar.TLabel", font=("Segoe UI", 18, "bold"))
        title.grid(row=0, column=0, sticky="w", padx=22, pady=(24, 4))
        subtitle = ttk.Label(
            sidebar,
            text="Laptop control and research",
            style="SidebarMuted.TLabel",
        )
        subtitle.grid(row=1, column=0, sticky="w", padx=22, pady=(0, 24))

        status_box = tk.Frame(sidebar, bg="#182230", highlightthickness=1, highlightbackground="#344054")
        status_box.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 18))
        status_box.columnconfigure(0, weight=1)

        tk.Label(status_box, text="STATUS", bg="#182230", fg="#98a2b3", font=("Segoe UI", 8, "bold")).grid(
            row=0, column=0, sticky="w", padx=14, pady=(12, 0)
        )
        tk.Label(status_box, textvariable=self.status_text, bg="#182230", fg="#ffffff", font=("Segoe UI", 12, "bold")).grid(
            row=1, column=0, sticky="w", padx=14, pady=(2, 12)
        )

        ttk.Label(sidebar, text="Quick Actions", style="SidebarMuted.TLabel").grid(
            row=3, column=0, sticky="w", padx=22, pady=(4, 8)
        )
        actions = [
            ("Open Chrome", "open chrome"),
            ("Open VS Code", "open vs code"),
            ("Search AI News", "search latest AI news"),
            ("Research MERN", "research MERN interview questions"),
            ("Screenshot", "take a screenshot"),
        ]
        for index, (label, command) in enumerate(actions, start=4):
            button = tk.Button(
                sidebar,
                text=label,
                command=lambda value=command: self.run_quick_command(value),
                bg="#182230",
                fg="#ffffff",
                activebackground="#243247",
                activeforeground="#ffffff",
                relief=tk.FLAT,
                anchor="w",
                padx=14,
                pady=10,
                cursor="hand2",
            )
            button.grid(row=index, column=0, sticky="ew", padx=16, pady=3)

        footer = ttk.Label(sidebar, text="Risky commands ask first.", style="SidebarMuted.TLabel")
        footer.grid(row=99, column=0, sticky="sw", padx=22, pady=18)
        sidebar.rowconfigure(98, weight=1)

    def _build_main(self) -> None:
        main = ttk.Frame(self.root, style="TFrame")
        main.grid(row=0, column=1, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(2, weight=1)

        self._build_header(main)
        self._build_signal_strip(main)
        content = ttk.Frame(main, style="TFrame")
        content.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        self._build_chat_panel(content)
        self._build_info_panel(content)
        self._build_command_bar(main)

    def _build_header(self, parent: ttk.Frame) -> None:
        header = tk.Frame(parent, bg="#111827", highlightthickness=0)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        header.columnconfigure(0, weight=1)
        header.columnconfigure(1, weight=0)

        canvas = tk.Canvas(header, height=118, bg="#111827", highlightthickness=0)
        canvas.grid(row=0, column=0, columnspan=2, sticky="ew")
        canvas.bind("<Configure>", self._paint_header)

        tk.Label(header, text="Command Deck", bg="#111827", fg="#ffffff", font=("Segoe UI", 24, "bold")).place(x=24, y=20)
        tk.Label(
            header,
            text="Speak or type commands, search the web, store memory, and control your laptop.",
            bg="#111827",
            fg="#cbd5e1",
            font=("Segoe UI", 10),
        ).place(x=26, y=60)

        tk.Label(header, textvariable=self.ai_mode_text, bg="#0f766e", fg="#ffffff", font=("Segoe UI", 9, "bold"), padx=12, pady=6).place(
            relx=1.0, x=-176, y=22
        )
        tk.Checkbutton(
            header,
            text="Speak replies",
            variable=self.voice_enabled,
            bg="#111827",
            fg="#ffffff",
            activebackground="#111827",
            activeforeground="#ffffff",
            selectcolor="#111827",
        ).place(relx=1.0, x=-176, y=66)

    def _paint_header(self, event: tk.Event) -> None:
        canvas = event.widget
        canvas.delete("all")
        width = max(event.width, 1)
        canvas.create_rectangle(0, 0, width, 118, fill="#111827", outline="")
        canvas.create_rectangle(width - 320, 0, width, 118, fill="#0f766e", outline="")
        canvas.create_rectangle(width - 210, 0, width, 118, fill="#ca8a04", outline="")
        canvas.create_rectangle(width - 110, 0, width, 118, fill="#dc2626", outline="")

    def _build_signal_strip(self, parent: ttk.Frame) -> None:
        strip = ttk.Frame(parent, style="TFrame")
        strip.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 16))
        for column in range(4):
            strip.columnconfigure(column, weight=1)

        cards = [
            ("AI Mode", self.ai_mode_text, "#0f766e"),
            ("Commands", self.command_count_text, "#2563eb"),
            ("Memory", self.memory_count_text, "#ca8a04"),
            ("Safety", self.safety_text, "#dc2626"),
        ]
        for column, (label, value, color) in enumerate(cards):
            self._metric_card(strip, column, label, value, color)

    def _metric_card(self, parent: ttk.Frame, column: int, label: str, value: tk.StringVar, color: str) -> None:
        card = tk.Frame(parent, bg=self.colors["surface"], highlightthickness=1, highlightbackground=self.colors["border"])
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 8, 0 if column == 3 else 8))
        card.columnconfigure(1, weight=1)
        tk.Frame(card, bg=color, width=5, height=54).grid(row=0, column=0, rowspan=2, sticky="nsw")
        tk.Label(card, text=label, bg=self.colors["surface"], fg=self.colors["muted"], font=("Segoe UI", 8, "bold")).grid(
            row=0, column=1, sticky="w", padx=12, pady=(10, 0)
        )
        tk.Label(card, textvariable=value, bg=self.colors["surface"], fg=self.colors["text"], font=("Segoe UI", 13, "bold")).grid(
            row=1, column=1, sticky="w", padx=12, pady=(0, 10)
        )

    def _build_chat_panel(self, parent: ttk.Frame) -> None:
        panel = tk.Frame(parent, bg=self.colors["surface"], highlightthickness=1, highlightbackground=self.colors["border"])
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(1, weight=1)

        tk.Label(panel, text="Command History", bg=self.colors["surface"], fg=self.colors["text"], font=("Segoe UI", 13, "bold")).grid(
            row=0, column=0, sticky="w", padx=18, pady=(16, 8)
        )

        self.chat = tk.Text(
            panel,
            wrap=tk.WORD,
            state=tk.DISABLED,
            bg=self.colors["surface"],
            fg=self.colors["text"],
            relief=tk.FLAT,
            padx=18,
            pady=12,
            spacing1=3,
            spacing3=10,
        )
        self.chat.grid(row=1, column=0, sticky="nsew")
        self.chat.tag_configure("you_name", foreground=self.colors["primary"], font=("Segoe UI", 10, "bold"))
        self.chat.tag_configure("assistant_name", foreground=self.colors["success"], font=("Segoe UI", 10, "bold"))
        self.chat.tag_configure("message", foreground=self.colors["text"], lmargin1=10, lmargin2=10)
        self.chat.tag_configure("meta", foreground=self.colors["muted"], font=("Segoe UI", 9))

        scrollbar = ttk.Scrollbar(panel, command=self.chat.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.chat.configure(yscrollcommand=scrollbar.set)

    def _build_info_panel(self, parent: ttk.Frame) -> None:
        panel = tk.Frame(parent, bg=self.colors["surface"], highlightthickness=1, highlightbackground=self.colors["border"])
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)

        tk.Label(panel, text="Assistant State", bg=self.colors["surface"], fg=self.colors["text"], font=("Segoe UI", 13, "bold")).grid(
            row=0, column=0, sticky="w", padx=16, pady=(16, 4)
        )
        tk.Label(panel, textvariable=self.last_intent_text, bg=self.colors["surface"], fg=self.colors["muted"], wraplength=230, justify="left").grid(
            row=1, column=0, sticky="ew", padx=16, pady=(0, 16)
        )

        separator = ttk.Separator(panel)
        separator.grid(row=2, column=0, sticky="ew", padx=16)

        tk.Label(panel, text="Recent Memory", bg=self.colors["surface"], fg=self.colors["text"], font=("Segoe UI", 12, "bold")).grid(
            row=3, column=0, sticky="w", padx=16, pady=(16, 8)
        )
        self.memory_list = tk.Listbox(
            panel,
            height=7,
            bg="#f8fafc",
            fg=self.colors["text"],
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            activestyle="none",
        )
        self.memory_list.grid(row=4, column=0, sticky="ew", padx=16)

        tk.Label(panel, text="Try These", bg=self.colors["surface"], fg=self.colors["text"], font=("Segoe UI", 12, "bold")).grid(
            row=5, column=0, sticky="w", padx=16, pady=(20, 8)
        )
        examples = [
            "remember my favorite IDE is VS Code",
            "what is my favorite IDE",
            "open youtube",
            "create a folder named Projects",
            "what is generative AI?",
        ]
        for row, command in enumerate(examples, start=6):
            link = tk.Button(
                panel,
                text=command,
                command=lambda value=command: self.run_quick_command(value),
                bg=self.colors["surface"],
                fg=self.colors["primary"],
                activebackground=self.colors["surface_alt"],
                activeforeground=self.colors["primary_dark"],
                relief=tk.FLAT,
                anchor="w",
                wraplength=230,
                justify="left",
                cursor="hand2",
            )
            link.grid(row=row, column=0, sticky="ew", padx=12, pady=2)

        panel.rowconfigure(99, weight=1)

    def _build_command_bar(self, parent: ttk.Frame) -> None:
        bar = tk.Frame(parent, bg=self.colors["surface"], highlightthickness=1, highlightbackground=self.colors["border"])
        bar.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        bar.columnconfigure(0, weight=1)

        self.command_var = tk.StringVar()
        entry = tk.Entry(
            bar,
            textvariable=self.command_var,
            relief=tk.FLAT,
            bg=self.colors["surface"],
            fg=self.colors["text"],
            insertbackground=self.colors["primary"],
            font=("Segoe UI", 12),
        )
        entry.grid(row=0, column=0, sticky="ew", padx=16, pady=14)
        entry.bind("<Return>", lambda _event: self.submit_text())
        entry.focus_set()

        tk.Button(
            bar,
            text="Mic",
            command=self.listen,
            bg=self.colors["surface_alt"],
            fg=self.colors["text"],
            activebackground="#e2e8f0",
            relief=tk.FLAT,
            padx=16,
            pady=9,
            cursor="hand2",
        ).grid(row=0, column=1, padx=(0, 8), pady=10)
        tk.Button(
            bar,
            text="Send",
            command=self.submit_text,
            bg=self.colors["primary"],
            fg="#ffffff",
            activebackground=self.colors["primary_dark"],
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=18,
            pady=9,
            cursor="hand2",
        ).grid(row=0, column=2, padx=(0, 12), pady=10)

    def _listen_worker(self) -> None:
        try:
            text = self.speech.listen_once()
        except Exception as exc:
            self.root.after(0, lambda error=exc: self._finish_listening_error(error))
            return
        self.root.after(0, lambda: self._handle(text))

    def _finish_listening_error(self, exc: Exception) -> None:
        self.status_text.set("Ready")
        self._append_message("Assistant", f"Voice input failed: {exc}", "assistant")

    def _handle(self, text: str) -> None:
        self.status_text.set("Working...")
        self._append_message("You", text, "you")
        try:
            response = self.app.handle(text)
        except Exception as exc:
            self.status_text.set("Error")
            self._append_message("Assistant", f"Command failed: {exc}", "assistant")
            return

        self.command_count += 1
        self.command_count_text.set(str(self.command_count))
        self.status_text.set("Waiting for confirmation" if response.requires_confirmation else "Ready")
        self.last_intent_text.set(f"{response.intent.type.value} | {response.intent.action} {response.intent.target}".strip())
        self._append_message("Assistant", response.text, "assistant")
        self._refresh_memory()

        if self.voice_enabled.get():
            threading.Thread(target=self.speaker.speak, args=(response.text,), daemon=True).start()

    def _append_message(self, speaker: str, text: str, role: str) -> None:
        self.chat.configure(state=tk.NORMAL)
        name_tag = "you_name" if role == "you" else "assistant_name"
        self.chat.insert(tk.END, f"{speaker}\n", name_tag)
        self.chat.insert(tk.END, f"{text}\n\n", "message")
        self.chat.configure(state=tk.DISABLED)
        self.chat.see(tk.END)

    def _refresh_memory(self) -> None:
        self.memory_list.delete(0, tk.END)
        memories = self.app.memory.recent()
        self.memory_count_text.set(str(len(memories)))
        if not memories:
            self.memory_list.insert(tk.END, "No saved memories yet")
            return
        for key, value in memories:
            self.memory_list.insert(tk.END, f"{key}: {value}")

    def _ai_mode_label(self) -> str:
        provider = self.app.ai.provider()
        if provider == "openai":
            return "Online AI"
        if provider == "gemini":
            return "Gemini AI"
        return "Offline AI"


def main() -> None:
    AssistantGUI().run()


if __name__ == "__main__":
    main()
