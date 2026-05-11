import tkinter as tk
from tkinter import ttk
import winsound

WORK_MIN = 25
SHORT_BREAK_MIN = 5
LONG_BREAK_MIN = 15
SESSIONS_BEFORE_LONG_BREAK = 4

FONT_TIMER = ("Segoe UI", 48, "bold")
FONT_MODE = ("Segoe UI", 14, "bold")
FONT_LABEL = ("Segoe UI", 11)
FONT_BUTTON = ("Segoe UI", 11)

COLOR_WORK = "#e57373"
COLOR_BREAK = "#f48fb1"
COLOR_BG = "#ffffff"
COLOR_TEXT = "#5d4037"
COLOR_SUBTEXT = "#bcaaa4"
COLOR_BUTTON_BG = "#fce4ec"
COLOR_BUTTON_ACTIVE = "#f8bbd0"
COLOR_PROGRESS = "#ff8a80"


class PomodoroTimer(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Pomodoro Timer")
        self.geometry("360x420")
        self.resizable(False, False)
        self.configure(bg=COLOR_BG)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # State
        self.mode = "work"  # work | short_break | long_break
        self.remaining = WORK_MIN * 60
        self.running = False
        self.session_count = 0  # completed work sessions in current cycle
        self._after_id = None

        self.build_ui()
        self.update_display()

    # ── UI ──────────────────────────────────────────────────────────

    def build_ui(self):
        # Style for colored progress bar
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "TProgressbar", troughcolor="#fff0f3",
            background=COLOR_PROGRESS, bordercolor="#f8bbd0",
            lightcolor=COLOR_PROGRESS, darkcolor=COLOR_PROGRESS
        )

        # Title
        title = tk.Label(
            self, text="Pomodoro Timer", font=("Segoe UI", 16, "bold"),
            bg=COLOR_BG, fg=COLOR_WORK
        )
        title.pack(pady=(20, 8))

        # Mode label
        self.mode_label = tk.Label(
            self, text="", font=FONT_MODE, bg=COLOR_BG
        )
        self.mode_label.pack(pady=(0, 12))

        # Timer display
        self.timer_label = tk.Label(
            self, text="25:00", font=FONT_TIMER,
            bg=COLOR_BG, fg=COLOR_TEXT
        )
        self.timer_label.pack(pady=(0, 16))

        # Button frame
        btn_frame = tk.Frame(self, bg=COLOR_BG)
        btn_frame.pack(pady=(0, 10))

        self.start_btn = tk.Button(
            btn_frame, text="Start", font=FONT_BUTTON, width=10,
            bg=COLOR_BUTTON_ACTIVE, fg="#ffffff", relief="flat",
            cursor="hand2", activebackground=COLOR_PROGRESS,
            activeforeground="#ffffff", borderwidth=0,
            command=self.start_timer
        )
        self.start_btn.pack(side="left", padx=6)

        self.pause_btn = tk.Button(
            btn_frame, text="Pause", font=FONT_BUTTON, width=10,
            bg=COLOR_BUTTON_BG, fg=COLOR_TEXT, relief="flat",
            cursor="hand2", activebackground=COLOR_BUTTON_ACTIVE,
            borderwidth=0, state="disabled", command=self.pause_timer
        )
        self.pause_btn.pack(side="left", padx=6)

        self.reset_btn = tk.Button(
            btn_frame, text="Reset", font=FONT_BUTTON, width=10,
            bg=COLOR_BUTTON_BG, fg=COLOR_TEXT, relief="flat",
            cursor="hand2", activebackground=COLOR_BUTTON_ACTIVE,
            borderwidth=0, command=self.reset_timer
        )
        self.reset_btn.pack(side="left", padx=6)

        # Session info
        self.session_label = tk.Label(
            self, text="", font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_SUBTEXT
        )
        self.session_label.pack(pady=(8, 4))

        # Progress bar
        self.progress = ttk.Progressbar(
            self, length=280, mode="determinate", maximum=100
        )
        self.progress.pack(pady=(4, 12))

        # Always on top checkbox
        self.topmost_var = tk.BooleanVar(value=False)
        topmost_cb = tk.Checkbutton(
            self, text="Always on Top", variable=self.topmost_var,
            font=FONT_LABEL, bg=COLOR_BG, fg=COLOR_SUBTEXT,
            activebackground=COLOR_BG, activeforeground=COLOR_TEXT,
            cursor="hand2", selectcolor="#fff0f3",
            command=self.toggle_topmost
        )
        topmost_cb.pack()

    # ── Timer logic ─────────────────────────────────────────────────

    def start_timer(self):
        if not self.running:
            self.running = True
            self.start_btn.config(state="disabled")
            self.pause_btn.config(state="normal", text="Pause")
            self._tick()

    def pause_timer(self):
        if self.running:
            self.running = False
            self.pause_btn.config(text="Resume")
            self.start_btn.config(state="normal")
            if self._after_id:
                self.after_cancel(self._after_id)
                self._after_id = None
        else:
            # Resume
            self.running = True
            self.pause_btn.config(text="Pause")
            self.start_btn.config(state="disabled")
            self._tick()

    def reset_timer(self):
        self.running = False
        if self._after_id:
            self.after_cancel(self._after_id)
            self._after_id = None
        self.mode = "work"
        self.session_count = 0
        self.remaining = WORK_MIN * 60
        self.start_btn.config(state="normal")
        self.pause_btn.config(state="disabled", text="Pause")
        self.update_display()

    def _tick(self):
        if not self.running:
            return

        if self.remaining > 0:
            self.remaining -= 1
            self.update_display()
            self._after_id = self.after(1000, self._tick)
        else:
            self.play_sound()
            self.switch_mode()

    def switch_mode(self):
        if self.mode == "work":
            self.session_count += 1
            if self.session_count >= SESSIONS_BEFORE_LONG_BREAK:
                self.mode = "long_break"
                self.remaining = LONG_BREAK_MIN * 60
                self.session_count = 0
            else:
                self.mode = "short_break"
                self.remaining = SHORT_BREAK_MIN * 60
        else:
            self.mode = "work"
            self.remaining = WORK_MIN * 60

        self.update_display()
        self.running = True
        self._after_id = self.after(1000, self._tick)

    # ── Display ─────────────────────────────────────────────────────

    def update_display(self):
        mm = self.remaining // 60
        ss = self.remaining % 60
        self.timer_label.config(text=f"{mm:02d}:{ss:02d}")

        if self.mode == "work":
            self.mode_label.config(text="WORK", fg=COLOR_WORK)
            total = WORK_MIN * 60
        elif self.mode == "short_break":
            self.mode_label.config(text="SHORT BREAK", fg=COLOR_BREAK)
            total = SHORT_BREAK_MIN * 60
        else:
            self.mode_label.config(text="LONG BREAK", fg=COLOR_BREAK)
            total = LONG_BREAK_MIN * 60

        elapsed = total - self.remaining
        pct = int(elapsed / total * 100) if total > 0 else 0
        self.progress["value"] = pct

        if self.mode == "work":
            count = self.session_count + 1
            self.session_label.config(
                text=f"Session: {count}/{SESSIONS_BEFORE_LONG_BREAK}"
            )
        else:
            self.session_label.config(text="")

    # ── Misc ────────────────────────────────────────────────────────

    def toggle_topmost(self):
        self.wm_attributes("-topmost", self.topmost_var.get())

    def play_sound(self):
        for _ in range(3):
            winsound.Beep(880, 200)

    def on_close(self):
        if self._after_id:
            self.after_cancel(self._after_id)
        self.destroy()


if __name__ == "__main__":
    app = PomodoroTimer()
    app.mainloop()
