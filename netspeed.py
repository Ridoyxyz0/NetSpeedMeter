"""
Net Speed Meter - Windows
- Taskbar এর ডান কোণে, system tray এর ঠিক বাঁ পাশে বসে (taskbar এর সাথে নিজে নিজে পজিশন ঠিক রাখে)
- লাইভ Upload (U) / Download (D) speed দেখায়
- মাউস নিলে Month / Today / Session এর data usage দেখায়
- রাইট ক্লিক: লেখার রং (সাদা/কালো), Session reset, Windows এর সাথে চালু, Exit
"""
import ctypes
import json
import os
import sys
import time
import tkinter as tk
from ctypes import wintypes
from datetime import date, timedelta

import psutil

APP_NAME = "NetSpeedMeter"
DATA_DIR = os.path.join(os.getenv("APPDATA", os.path.expanduser("~")), APP_NAME)
DATA_FILE = os.path.join(DATA_DIR, "usage.json")

KEY = "#010203"          # এই রংটা স্বচ্ছ হয়ে যায়, তাই taskbar এর উপর শুধু লেখা ভাসে
UP_COLOR = "#ff9f68"
DOWN_COLOR = "#6fe3a1"
APP_TITLE = "Net Speed Meter"
APP_VERSION = "1.0"
CREDIT = "Developed by @iRidoy"

PANEL = "#f7f9fc"
BORDER = "#b9c4d2"
TITLE = "#1d5fa6"
TEXT = "#1f2933"
GRAY = "#8a97a3"
SEP = "#d5dbe3"
SENT_C = "#d9730d"
RECV_C = "#12985f"

LOGO_B64 = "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"
PHOTO_B64 = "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"

user32 = ctypes.windll.user32 if os.name == "nt" else None


# ---------- helpers ----------
def fmt_speed(b):
    if b < 1024:
        return f"{b:.0f} B/s"
    if b < 1024 ** 2:
        return f"{b / 1024:.2f} kB/s"
    return f"{b / 1024 ** 2:.2f} MB/s"


def fmt_size(b):
    if b < 1024 ** 2:
        return f"{b / 1024:.1f} KB"
    if b < 1024 ** 3:
        return f"{b / 1024 ** 2:.1f} MB"
    return f"{b / 1024 ** 3:.2f} GB"


def enable_dpi_awareness():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            user32.SetProcessDPIAware()
        except Exception:
            pass


def get_rect(hwnd):
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    return r.left, r.top, r.right, r.bottom


def taskbar_geometry():
    """(taskbar rect, tray rect) ফেরত দেয়"""
    if user32 is None:
        return None
    tb = user32.FindWindowW("Shell_TrayWnd", None)
    if not tb:
        return None
    tray = user32.FindWindowExW(tb, None, "TrayNotifyWnd", None)
    return get_rect(tb), (get_rect(tray) if tray else None)


# ---------- Windows startup ----------
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def _startup_command():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    pyw = sys.executable.replace("python.exe", "pythonw.exe")
    return f'"{pyw}" "{os.path.abspath(__file__)}"'


def autostart_enabled():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, APP_NAME)
            return True
    except Exception:
        return False


def set_autostart(on):
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            if on:
                winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, _startup_command())
            else:
                winreg.DeleteValue(k, APP_NAME)
    except Exception:
        pass


# ---------- main app ----------
class NetSpeedMeter:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self.data = self.load()

        self.session_sent = self.session_recv = 0
        self.up_speed = self.down_speed = 0.0

        c = psutil.net_io_counters()
        self.last_sent, self.last_recv = c.bytes_sent, c.bytes_recv
        self.last_time = time.time()
        self.last_save = time.time()

        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=KEY)
        try:
            self.root.attributes("-transparentcolor", KEY)
        except tk.TclError:
            pass
        try:
            self.root.iconbitmap(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "logo.ico"))
        except Exception:
            pass

        self.logo_img = tk.PhotoImage(data=LOGO_B64)
        self.photo_img = tk.PhotoImage(data=PHOTO_B64)

        frame = tk.Frame(self.root, bg=KEY, padx=2, pady=0)
        frame.pack()
        font = ("Segoe UI", 9, "bold")
        self.up_lbl = tk.Label(frame, text="U:", fg=UP_COLOR, bg=KEY, font=font, anchor="w")
        self.up_val = tk.Label(frame, text="0 B/s", bg=KEY, font=font, anchor="e", width=11)
        self.dn_lbl = tk.Label(frame, text="D:", fg=DOWN_COLOR, bg=KEY, font=font, anchor="w")
        self.dn_val = tk.Label(frame, text="0 B/s", bg=KEY, font=font, anchor="e", width=11)
        self.up_lbl.grid(row=0, column=0)
        self.up_val.grid(row=0, column=1)
        self.dn_lbl.grid(row=1, column=0)
        self.dn_val.grid(row=1, column=1)
        self.apply_text_color()

        self.tip = None
        self.tip_labels = {}

        self.menu = tk.Menu(self.root, tearoff=0)
        self.color_var = tk.StringVar(value=self.data["text"])
        self.menu.add_radiobutton(label="লেখা সাদা (dark taskbar)", value="white",
                                  variable=self.color_var, command=self.change_color)
        self.menu.add_radiobutton(label="লেখা কালো (light taskbar)", value="black",
                                  variable=self.color_var, command=self.change_color)
        self.menu.add_separator()
        self.auto_var = tk.BooleanVar(value=autostart_enabled())
        self.menu.add_checkbutton(label="Windows এর সাথে চালু হবে", variable=self.auto_var,
                                  command=lambda: set_autostart(self.auto_var.get()))
        self.menu.add_command(label="Session reset", command=self.reset_session)
        self.menu.add_separator()
        self.menu.add_command(label="Exit", command=self.quit)
        for w in (self.root, frame, self.up_lbl, self.up_val, self.dn_lbl, self.dn_val):
            w.bind("<Button-3>", lambda e: self.menu.tk_popup(e.x_root, e.y_root))

        self.dock()
        self.root.protocol("WM_DELETE_WINDOW", self.quit)
        self.root.after(1000, self.tick)
        self.root.after(150, self.poll_hover)

    # ----- storage -----
    def load(self):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
        except Exception:
            d = {}
        d.setdefault("days", {})
        d.setdefault("text", "white")
        return d

    def save(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.data, f)
        except Exception:
            pass

    # ----- text color -----
    def apply_text_color(self):
        c = "#ffffff" if self.data["text"] == "white" else "#000000"
        self.up_val.config(fg=c)
        self.dn_val.config(fg=c)

    def change_color(self):
        self.data["text"] = self.color_var.get()
        self.apply_text_color()
        self.save()

    # ----- taskbar docking -----
    def dock(self):
        geo = taskbar_geometry()
        self.root.update_idletasks()
        w, h = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()

        if geo is None:  # taskbar পাওয়া না গেলে নিচের ডান কোণ
            x, y = sw - w - 180, sh - h - 48
        else:
            (tl, tt, tr, tb), tray = geo
            # taskbar auto-hide থাকলে (স্ক্রিনের বাইরে) লুকিয়ে রাখো
            if tt >= sh - 3 or tb <= 3 or tl >= sw - 3:
                self.root.withdraw()
                return
            if (tr - tl) >= (tb - tt):            # নিচে/উপরে থাকা taskbar
                right_edge = tray[0] if tray else tr
                x = right_edge - w - 6
                y = tt + ((tb - tt) - h) // 2
            else:                                  # পাশে থাকা taskbar
                x = tl + ((tr - tl) - w) // 2
                y = (tray[1] if tray else tb) - h - 6

        if self.root.state() == "withdrawn":
            self.root.deiconify()
        self.root.geometry(f"+{x}+{y}")
        self.root.attributes("-topmost", True)

    # ----- hover tooltip -----
    def poll_hover(self):
        try:
            px, py = self.root.winfo_pointerxy()
            rx, ry = self.root.winfo_rootx(), self.root.winfo_rooty()
            inside = (self.root.state() != "withdrawn" and
                      rx <= px < rx + self.root.winfo_width() and
                      ry <= py < ry + self.root.winfo_height())
            if inside:
                self.show_tip()
            else:
                self.hide_tip()
        finally:
            self.root.after(150, self.poll_hover)

    def show_tip(self):
        if self.tip:
            return
        self.tip = tk.Toplevel(self.root)
        self.tip.overrideredirect(True)
        self.tip.attributes("-topmost", True)
        self.tip.configure(bg=BORDER)
        body = tk.Frame(self.tip, bg=PANEL, padx=18, pady=12)
        body.pack(padx=1, pady=1)

        # ---- header: logo + নাম + version ----
        head = tk.Frame(body, bg=PANEL)
        head.pack(fill="x")
        tk.Label(head, image=self.logo_img, bg=PANEL).pack(side="left")
        tk.Label(head, text=" " + APP_TITLE, fg=TITLE, bg=PANEL,
                 font=("Segoe UI", 14)).pack(side="left")
        tk.Label(head, text="v" + APP_VERSION, fg=GRAY, bg=PANEL,
                 font=("Segoe UI", 9)).pack(side="right", padx=(28, 0), pady=(6, 0))

        # ---- table ----
        f = ("Segoe UI", 10)
        fb = ("Segoe UI", 10, "bold")
        grid = tk.Frame(body, bg=PANEL)
        grid.pack(fill="x", pady=(10, 0))
        for i, t in enumerate(["", "", "Month", "Today", "Session"]):
            tk.Label(grid, text=t, fg=TEXT, bg=PANEL, font=fb, padx=8).grid(row=0, column=i)
        self.tip_labels = {}
        for r, (name, color) in enumerate([("Sent", SENT_C), ("Recv", RECV_C)], start=1):
            tk.Label(grid, text=name + ":", fg=color, bg=PANEL, font=fb, anchor="w").grid(row=r, column=0, sticky="w")
            for c, key in enumerate(["speed", "month", "today", "session"], start=1):
                lab = tk.Label(grid, text="-", fg=TEXT, bg=PANEL, font=f, padx=8, anchor="e", width=11)
                lab.grid(row=r, column=c)
                self.tip_labels[(name, key)] = lab

        # ---- separator ----
        tk.Frame(body, bg=SEP, height=1).pack(fill="x", pady=(10, 8))

        # ---- footer: গোল ছবি + credit ----
        foot = tk.Frame(body, bg=PANEL)
        foot.pack(fill="x")
        tk.Label(foot, image=self.photo_img, bg=PANEL).pack(side="left")
        txt = tk.Frame(foot, bg=PANEL)
        txt.pack(side="left", padx=(10, 0))
        tk.Label(txt, text=CREDIT, fg=TEXT, bg=PANEL, font=("Segoe UI", 11, "bold"), anchor="w").pack(anchor="w")
        self.uptime_lbl = tk.Label(txt, text="", fg=GRAY, bg=PANEL, font=("Segoe UI", 9), anchor="w")
        self.uptime_lbl.pack(anchor="w")

        self.refresh_tip()
        self.tip.update_idletasks()
        tw, th = self.tip.winfo_reqwidth(), self.tip.winfo_reqheight()
        x = max(0, self.root.winfo_rootx() + self.root.winfo_width() - tw)
        y = max(0, self.root.winfo_rooty() - th - 10)
        self.tip.geometry(f"+{x}+{y}")

    def hide_tip(self):
        if self.tip:
            self.tip.destroy()
            self.tip = None

    def totals(self):
        today = date.today()
        prefix = today.strftime("%Y-%m")
        t = self.data["days"].get(today.isoformat(), [0, 0])
        ms = mr = 0
        for k, (s, r) in self.data["days"].items():
            if k.startswith(prefix):
                ms += s
                mr += r
        return {"month": (ms, mr), "today": tuple(t), "session": (self.session_sent, self.session_recv)}

    def refresh_tip(self):
        if not self.tip:
            return
        tt = self.totals()
        self.tip_labels[("Sent", "speed")].config(text=fmt_speed(self.up_speed))
        self.tip_labels[("Recv", "speed")].config(text=fmt_speed(self.down_speed))
        for key in ("month", "today", "session"):
            self.tip_labels[("Sent", key)].config(text=fmt_size(tt[key][0]))
            self.tip_labels[("Recv", key)].config(text=fmt_size(tt[key][1]))
        up = timedelta(seconds=int(time.time() - psutil.boot_time()))
        h, rem = divmod(up.seconds, 3600)
        m, s = divmod(rem, 60)
        self.uptime_lbl.config(text=f"System Uptime: {up.days} Days {h:02d}:{m:02d}:{s:02d}")

    # ----- main loop -----
    def tick(self):
        now = time.time()
        c = psutil.net_io_counters()
        dt = max(now - self.last_time, 0.001)
        ds = c.bytes_sent - self.last_sent
        dr = c.bytes_recv - self.last_recv
        if ds < 0 or dr < 0:
            ds = dr = 0

        self.up_speed, self.down_speed = ds / dt, dr / dt
        self.session_sent += ds
        self.session_recv += dr
        day = self.data["days"].setdefault(date.today().isoformat(), [0, 0])
        day[0] += ds
        day[1] += dr
        self.last_sent, self.last_recv, self.last_time = c.bytes_sent, c.bytes_recv, now

        self.up_val.config(text=fmt_speed(self.up_speed))
        self.dn_val.config(text=fmt_speed(self.down_speed))
        self.refresh_tip()
        self.dock()   # taskbar সরলে/resolution বদলালে নিজে ঠিক জায়গায় ফিরে আসে

        if now - self.last_save > 30:
            cutoff = (date.today() - timedelta(days=400)).isoformat()
            self.data["days"] = {k: v for k, v in self.data["days"].items() if k >= cutoff}
            self.save()
            self.last_save = now
        self.root.after(1000, self.tick)

    def reset_session(self):
        self.session_sent = self.session_recv = 0

    def quit(self):
        self.save()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    if os.name == "nt":
        enable_dpi_awareness()
    NetSpeedMeter().run()
