import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox
from datetime import datetime
import threading
import random
import webbrowser
import os


# =============================================================
# CONSTANTS
# =============================================================
URL_FILE = "alarm_urls.txt"

COLOR_BG        = "#0a0a0f"
COLOR_PANEL     = "#111118"
COLOR_DISPLAY   = "#0d1117"
COLOR_ACCENT    = "#00d4ff"
COLOR_ACCENT2   = "#ff6b35"
COLOR_TEXT      = "#e0e8f0"
COLOR_TEXT_DIM  = "#5a6a7a"
COLOR_GREEN     = "#00ff88"
COLOR_RED       = "#ff3355"
COLOR_DIVIDER   = "#1a2030"


# =============================================================
# FUNCTION: read_urls
# =============================================================
def read_urls(file_path):
    """
    Reads the URL file and returns a list of valid URLs.
    Ignores empty lines and comments (lines starting with #).
    """
    urls = []
    if not os.path.exists(file_path):
        return urls
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if line and not line.startswith("#"):
                    urls.append(line)
    except Exception as error:
        print(f"Error reading file: {error}")
    return urls


# =============================================================
# MAIN CLASS: AlarmClock
# =============================================================
class AlarmClock:

    def __init__(self, window):
        self.window = window
        self.window.title("Alarm Clock - YouTube")
        self.window.geometry("640x700")
        self.window.minsize(480, 400)       # Minimum size to keep content readable
        self.window.resizable(True, True)
        self.window.configure(bg=COLOR_BG)

        self.alarm_active  = False
        self.alarm_time    = None
        self.alarm_thread  = None
        self.alarm_ringing = False

        self.var_hour   = tk.StringVar(value="07")
        self.var_minute = tk.StringVar(value="00")
        self.var_second = tk.StringVar(value="00")

        self._build_interface()
        self._update_clock()


    # ----------------------------------------------------------
    # INTERFACE BUILDING
    # ----------------------------------------------------------
    def _build_interface(self):
        """
        The window uses the Canvas + Scrollbar pattern to be scrollable.
        All content goes inside an inner Frame embedded in the Canvas.
        When the window resizes, the Canvas updates the inner Frame's width
        so that content stretches correctly.
        """

        # ── VERTICAL SCROLLBAR ────────────────────────────────
        # The scrollbar goes directly on the window, outside the canvas
        self.scrollbar = tk.Scrollbar(self.window, orient="vertical")
        self.scrollbar.pack(side="right", fill="y")

        # ── MAIN CANVAS ───────────────────────────────────────
        # The canvas takes up all remaining space and connects to the scrollbar
        self.canvas = tk.Canvas(
            self.window,
            bg=COLOR_BG,
            highlightthickness=0,
            yscrollcommand=self.scrollbar.set
        )
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.config(command=self.canvas.yview)

        # ── INNER FRAME ───────────────────────────────────────
        # All app content lives inside this frame,
        # which is embedded in the canvas
        self.inner_frame = tk.Frame(self.canvas, bg=COLOR_BG)

        # create_window() places the frame inside the canvas
        # anchor="nw" = top-left corner
        self.window_id = self.canvas.create_window(
            (0, 0),
            window=self.inner_frame,
            anchor="nw"
        )

        # Every time the inner frame resizes (because content is added),
        # we update the canvas scrollregion so the scrollbar knows
        # the total amount of content
        self.inner_frame.bind("<Configure>", self._update_scrollregion)

        # Every time the canvas resizes (user resizes the window),
        # we adjust the inner frame width to match the canvas width.
        # This makes content stretch horizontally.
        self.canvas.bind("<Configure>", self._adjust_frame_width)

        # Scroll with the mouse wheel
        self.canvas.bind_all("<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))
        # Linux uses Button-4 and Button-5 for the scroll wheel
        self.canvas.bind_all("<Button-4>",
            lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>",
            lambda e: self.canvas.yview_scroll(1, "units"))

        # ── BUILD CONTENT INSIDE THE INNER FRAME ─────────────
        self._build_content()


    def _update_scrollregion(self, event=None):
        """
        Updates the canvas scrollregion when the inner frame resizes.
        This keeps the scrollbar working correctly with all the content.
        """
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))


    def _adjust_frame_width(self, event):
        """
        Adjusts the inner frame width to match the current canvas width.
        This way, when the user widens the window, the content also
        widens instead of staying pinned to the left.
        """
        self.canvas.itemconfig(self.window_id, width=event.width)


    def _build_content(self):
        """
        Places all widgets inside self.inner_frame.
        We use fill="x" on all elements so they adapt
        to the available width when the window resizes.
        """
        f = self.inner_frame   # Short alias for readability

        # ── HEADER ────────────────────────────────────────────
        frame_header = tk.Frame(f, bg=COLOR_BG)
        frame_header.pack(fill="x", padx=24, pady=(24, 0))

        tk.Label(
            frame_header,
            text="[~]  ALARM CLOCK",
            font=tkfont.Font(family="Courier", size=14, weight="bold"),
            bg=COLOR_BG, fg=COLOR_ACCENT
        ).pack(side="left")

        tk.Label(
            frame_header,
            text=">> YouTube",
            font=tkfont.Font(family="Courier", size=10),
            bg=COLOR_BG, fg=COLOR_TEXT_DIM
        ).pack(side="right")

        tk.Frame(f, bg=COLOR_DIVIDER, height=1).pack(fill="x", padx=24, pady=(10, 0))

        # ── CLOCK DISPLAY ─────────────────────────────────────
        # fill="x" + expand so it stretches with the window
        frame_display = tk.Frame(f, bg=COLOR_DISPLAY)
        frame_display.pack(fill="x", padx=24, pady=(18, 0))

        self.lbl_current_time = tk.Label(
            frame_display,
            text="00:00:00",
            font=tkfont.Font(family="Courier", size=52, weight="bold"),
            bg=COLOR_DISPLAY, fg=COLOR_ACCENT,
            pady=16
        )
        # expand=True centers the clock horizontally when the window stretches
        self.lbl_current_time.pack(expand=True)

        self.lbl_date = tk.Label(
            frame_display,
            text="",
            font=tkfont.Font(family="Courier", size=11),
            bg=COLOR_DISPLAY, fg=COLOR_TEXT_DIM
        )
        self.lbl_date.pack(expand=True, pady=(0, 12))

        # ── ALARM SETUP ───────────────────────────────────────
        tk.Frame(f, bg=COLOR_DIVIDER, height=1).pack(fill="x", padx=24, pady=(18, 0))

        tk.Label(
            f,
            text="--- SET ALARM ---",
            font=tkfont.Font(family="Courier", size=10),
            bg=COLOR_BG, fg=COLOR_TEXT_DIM
        ).pack(pady=(12, 8))

        frame_time = tk.Frame(f, bg=COLOR_BG)
        frame_time.pack()

        entry_style = {
            "font":             tkfont.Font(family="Courier", size=28, weight="bold"),
            "bg":               COLOR_PANEL,
            "fg":               COLOR_TEXT,
            "insertbackground": COLOR_ACCENT,
            "relief":           "flat",
            "bd":               0,
            "width":            2,
            "justify":          "center"
        }

        tk.Label(frame_time, text="HH",
                 font=tkfont.Font(family="Courier", size=9),
                 bg=COLOR_BG, fg=COLOR_TEXT_DIM).grid(row=0, column=0)
        self.entry_hour = tk.Entry(frame_time, textvariable=self.var_hour, **entry_style)
        self.entry_hour.grid(row=1, column=0, padx=4, ipady=10)

        tk.Label(frame_time, text=":",
                 font=tkfont.Font(family="Courier", size=28, weight="bold"),
                 bg=COLOR_BG, fg=COLOR_ACCENT).grid(row=1, column=1)

        tk.Label(frame_time, text="MM",
                 font=tkfont.Font(family="Courier", size=9),
                 bg=COLOR_BG, fg=COLOR_TEXT_DIM).grid(row=0, column=2)
        self.entry_minute = tk.Entry(frame_time, textvariable=self.var_minute, **entry_style)
        self.entry_minute.grid(row=1, column=2, padx=4, ipady=10)

        tk.Label(frame_time, text=":",
                 font=tkfont.Font(family="Courier", size=28, weight="bold"),
                 bg=COLOR_BG, fg=COLOR_ACCENT).grid(row=1, column=3)

        tk.Label(frame_time, text="SS",
                 font=tkfont.Font(family="Courier", size=9),
                 bg=COLOR_BG, fg=COLOR_TEXT_DIM).grid(row=0, column=4)
        self.entry_second = tk.Entry(frame_time, textvariable=self.var_second, **entry_style)
        self.entry_second.grid(row=1, column=4, padx=4, ipady=10)

        # Quick adjustment buttons
        frame_quick = tk.Frame(f, bg=COLOR_BG)
        frame_quick.pack(pady=(12, 0))

        for label, minutes in [("+5 min", 5), ("+10 min", 10), ("+30 min", 30), ("+1 hour", 60)]:
            tk.Button(
                frame_quick,
                text=label,
                font=tkfont.Font(family="Courier", size=9),
                bg=COLOR_PANEL, fg=COLOR_TEXT_DIM,
                activebackground=COLOR_DIVIDER,
                activeforeground=COLOR_TEXT,
                relief="flat",
                padx=8, pady=4,
                cursor="hand2",
                command=lambda m=minutes: self._quick_adjust(m)
            ).pack(side="left", padx=3)

        # Main button — fill="x" + padx so it stretches with the window
        self.btn_alarm = tk.Button(
            f,
            text=">>  SET ALARM",
            font=tkfont.Font(family="Courier", size=13, weight="bold"),
            bg=COLOR_GREEN, fg=COLOR_BG,
            activebackground="#00cc6a",
            activeforeground=COLOR_BG,
            relief="flat",
            pady=14,
            cursor="hand2",
            command=self._toggle_alarm
        )
        self.btn_alarm.pack(fill="x", padx=24, pady=(18, 0))

        self.lbl_alarm_status = tk.Label(
            f,
            text="No alarm set",
            font=tkfont.Font(family="Courier", size=10),
            bg=COLOR_BG, fg=COLOR_TEXT_DIM
        )
        self.lbl_alarm_status.pack(pady=(10, 0))

        self.lbl_countdown = tk.Label(
            f,
            text="",
            font=tkfont.Font(family="Courier", size=12, weight="bold"),
            bg=COLOR_BG, fg=COLOR_ACCENT2
        )
        self.lbl_countdown.pack(pady=(4, 0))

        # ── URL SECTION ───────────────────────────────────────
        tk.Frame(f, bg=COLOR_DIVIDER, height=1).pack(fill="x", padx=24, pady=(20, 0))

        frame_url_header = tk.Frame(f, bg=COLOR_BG)
        frame_url_header.pack(fill="x", padx=24, pady=(10, 6))

        tk.Label(
            frame_url_header,
            text="--- YOUTUBE URLs ---",
            font=tkfont.Font(family="Courier", size=10),
            bg=COLOR_BG, fg=COLOR_TEXT_DIM
        ).pack(side="left")

        tk.Button(
            frame_url_header,
            text="[Reload]",
            font=tkfont.Font(family="Courier", size=9),
            bg=COLOR_BG, fg=COLOR_TEXT_DIM,
            activebackground=COLOR_PANEL,
            relief="flat",
            cursor="hand2",
            command=self._reload_urls
        ).pack(side="right")

        # URL list with its own internal scrollbar
        frame_urls = tk.Frame(f, bg=COLOR_BG)
        frame_urls.pack(fill="x", padx=24)

        scroll_urls = tk.Scrollbar(frame_urls)
        scroll_urls.pack(side="right", fill="y")

        self.url_list = tk.Text(
            frame_urls,
            height=5,
            font=tkfont.Font(family="Courier", size=9),
            bg=COLOR_PANEL, fg=COLOR_ACCENT,
            relief="flat",
            bd=0,
            padx=10, pady=6,
            state="disabled",
            yscrollcommand=scroll_urls.set,
            wrap="none"   # No wrap so long URLs have horizontal scroll
        )
        self.url_list.pack(fill="x")
        scroll_urls.config(command=self.url_list.yview)

        self.url_list.tag_configure("url",     foreground=COLOR_ACCENT)
        self.url_list.tag_configure("counter", foreground=COLOR_TEXT_DIM)
        self.url_list.tag_configure("empty",   foreground=COLOR_RED)

        self._reload_urls()

        tk.Label(
            f,
            text=f"File: {URL_FILE}  |  Same folder as the script",
            font=tkfont.Font(family="Courier", size=8),
            bg=COLOR_BG, fg=COLOR_TEXT_DIM
        ).pack(pady=(8, 20))


    # ----------------------------------------------------------
    # DIGITAL CLOCK
    # ----------------------------------------------------------
    def _update_clock(self):
        """
        Updates the clock display every second.
        after(1000) schedules its own re-execution without blocking the GUI.
        """
        now      = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%A, %B %d, %Y")

        self.lbl_current_time.config(text=time_str)
        self.lbl_date.config(text=date_str)

        if self.alarm_active and self.alarm_time:
            self._update_countdown(now)

        self.window.after(1000, self._update_clock)


    def _update_countdown(self, now):
        """Calculates and displays the time remaining until the alarm."""
        from datetime import timedelta
        alarm_dt = now.replace(
            hour=self.alarm_time.hour,
            minute=self.alarm_time.minute,
            second=self.alarm_time.second,
            microsecond=0
        )
        if alarm_dt <= now:
            alarm_dt += timedelta(days=1)

        diff          = alarm_dt - now
        total_seconds = int(diff.total_seconds())
        hours         = total_seconds // 3600
        minutes       = (total_seconds % 3600) // 60
        seconds       = total_seconds % 60

        self.lbl_countdown.config(
            text=f"[T-] {hours:02d}h {minutes:02d}m {seconds:02d}s remaining"
        )


    # ----------------------------------------------------------
    # ALARM CONTROL
    # ----------------------------------------------------------
    def _toggle_alarm(self):
        if self.alarm_active:
            self._cancel_alarm()
        else:
            self._activate_alarm()


    def _activate_alarm(self):
        try:
            hour   = int(self.var_hour.get())
            minute = int(self.var_minute.get())
            second = int(self.var_second.get())

            if not (0 <= hour <= 23):
                raise ValueError("Hour must be between 00 and 23")
            if not (0 <= minute <= 59):
                raise ValueError("Minutes must be between 00 and 59")
            if not (0 <= second <= 59):
                raise ValueError("Seconds must be between 00 and 59")

        except ValueError as e_val:
            messagebox.showerror("Error", f"Invalid time:\n{e_val}")
            return

        urls = read_urls(URL_FILE)
        if not urls:
            messagebox.showwarning(
                "No URLs",
                f"No URLs found in '{URL_FILE}'.\n"
                "Add at least one YouTube URL to the file."
            )
            return

        from datetime import time as dtime
        self.alarm_time   = dtime(hour, minute, second)
        self.alarm_active = True

        time_str = f"{hour:02d}:{minute:02d}:{second:02d}"
        self.lbl_alarm_status.config(text=f"[ON] Alarm set for {time_str}", fg=COLOR_GREEN)
        self.btn_alarm.config(text="[X]  CANCEL ALARM", bg=COLOR_RED, activebackground="#cc2244")
        self.lbl_current_time.config(fg=COLOR_ACCENT2)

        for entry in [self.entry_hour, self.entry_minute, self.entry_second]:
            entry.config(state="disabled", fg=COLOR_TEXT_DIM)

        # Background monitoring thread
        # daemon=True: closes automatically when the window is closed
        self.alarm_thread = threading.Thread(target=self._monitor_alarm, daemon=True)
        self.alarm_thread.start()


    def _cancel_alarm(self):
        self.alarm_active  = False
        self.alarm_time    = None
        self.alarm_ringing = False

        self.lbl_alarm_status.config(text="No alarm set", fg=COLOR_TEXT_DIM)
        self.lbl_countdown.config(text="")
        self.btn_alarm.config(text=">>  SET ALARM", bg=COLOR_GREEN, activebackground="#00cc6a")
        self.lbl_current_time.config(fg=COLOR_ACCENT)

        for entry in [self.entry_hour, self.entry_minute, self.entry_second]:
            entry.config(state="normal", fg=COLOR_TEXT)


    def _monitor_alarm(self):
        """
        Runs in a background thread.
        Checks every second whether the current time matches the alarm.
        after(0) ensures _trigger_alarm runs on the main thread.
        """
        import time
        while self.alarm_active:
            now = datetime.now().time().replace(microsecond=0)
            if now == self.alarm_time:
                self.window.after(0, self._trigger_alarm)
                break
            time.sleep(1)


    def _trigger_alarm(self):
        self.alarm_ringing = True
        urls = read_urls(URL_FILE)

        if not urls:
            messagebox.showwarning("No URLs", "No URLs found in the file.")
            self._cancel_alarm()
            return

        # random.choice() picks a random element from the list
        chosen_url = random.choice(urls)

        self.lbl_alarm_status.config(text="[!] ALARM! Opening YouTube...", fg=COLOR_ACCENT2)
        self.lbl_countdown.config(text="")
        self._blink_clock(6)

        # webbrowser.open() opens the URL in the default browser
        webbrowser.open(chosen_url, new=2)

        messagebox.askokcancel(
            "ALARM!",
            f"Time to wake up!\n\nOpening:\n{chosen_url}\n\nPress OK to dismiss."
        )
        self._cancel_alarm()


    def _blink_clock(self, times):
        if times <= 0:
            self.lbl_current_time.config(fg=COLOR_ACCENT2)
            return
        current_color = self.lbl_current_time.cget("fg")
        next_color    = COLOR_BG if current_color == COLOR_ACCENT2 else COLOR_ACCENT2
        self.lbl_current_time.config(fg=next_color)
        self.window.after(300, self._blink_clock, times - 1)


    # ----------------------------------------------------------
    # QUICK ADJUST
    # ----------------------------------------------------------
    def _quick_adjust(self, extra_minutes):
        from datetime import timedelta
        now         = datetime.now()
        target_time = now + timedelta(minutes=extra_minutes)
        self.var_hour.set(f"{target_time.hour:02d}")
        self.var_minute.set(f"{target_time.minute:02d}")
        self.var_second.set(f"{target_time.second:02d}")


    # ----------------------------------------------------------
    # URL MANAGEMENT
    # ----------------------------------------------------------
    def _reload_urls(self):
        urls = read_urls(URL_FILE)

        self.url_list.config(state="normal")
        self.url_list.delete("1.0", tk.END)

        if not urls:
            self.url_list.insert(
                tk.END,
                f"[!] '{URL_FILE}' not found\n"
                f"    Create the file in the same folder\n"
                f"    and add YouTube URLs, one per line.",
                "empty"
            )
        else:
            for i, url in enumerate(urls, 1):
                self.url_list.insert(tk.END, f"  {i:02d}.  ", "counter")
                self.url_list.insert(tk.END, f"{url}\n", "url")

        self.url_list.config(state="disabled")


# =============================================================
# ENTRY POINT
# =============================================================
if __name__ == "__main__":
    window = tk.Tk()
    app = AlarmClock(window)
    window.mainloop()