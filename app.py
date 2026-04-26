import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import datetime
import os
import random
import hashlib
import ctypes  

# ======================================================
# WINDOWS TASKBAR FIX (Ensures icon appears in bar)
# ======================================================
try:
    
    myappid = 'cyber.windows.os.v7' 
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except Exception:
    pass

# ======================================================
# CONFIG
# ======================================================
DB = "security.db"
BASE_DIR = "user_data"

ICON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lili.ico")

BG = "#000000"
FG = "#00ff66"
DARK = "#0a0a0a"

os.makedirs(BASE_DIR, exist_ok=True)

# ======================================================
# HASH
# ======================================================
def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

# ======================================================
# DATABASE
# ======================================================
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        time TEXT,
        username TEXT,
        password TEXT,
        status TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        time TEXT,
        username TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        failed_attempts INTEGER DEFAULT 0,
        locked INTEGER DEFAULT 0
    )""")

    c.execute("SELECT * FROM users WHERE username=?", ("mohamed",))
    if not c.fetchone():
        c.execute("""INSERT INTO users (username, password, failed_attempts, locked)
                     VALUES (?,?,0,0)""",
                  ("mohamed", hash_password("admin")))

    conn.commit()
    conn.close()

init_db()

# ======================================================
# FILE SYSTEM
# ======================================================
class FileSystem:
    def user_dir(self, user):
        path = os.path.join(BASE_DIR, user)
        os.makedirs(path, exist_ok=True)
        return path

    def create_file(self, user, folder, name, content):
        path = os.path.join(self.user_dir(user), folder)
        os.makedirs(path, exist_ok=True)

        with open(os.path.join(path, name + ".txt"), "w", encoding="utf-8") as f:
            f.write(content)

fs = FileSystem()

# ======================================================
# MAIN OS
# ======================================================
class CyberOS:

    def __init__(self, root):
        self.root = root
        self.root.title("CYBER WINDOWS OS By Mohamed Ali Mabrouk")
        self.root.geometry("1000x600")
        self.root.configure(bg="black")
        
       
        try:
            if os.path.exists(ICON_PATH):
                self.root.iconbitmap(ICON_PATH)
            else:
                print(f"Icon not found at: {ICON_PATH}")
        except Exception as e:
            print(f"Icon error: {e}")

        self.canvas = None
        self.matrix_running = False
        self.current_user = None

    def clear(self):
        self.matrix_running = False
        for w in self.root.winfo_children():
            w.destroy()

    # ==================================================
    # BIOS
    # ==================================================
    def bios(self):
        self.clear()
        frame = tk.Frame(self.root, bg="black")
        frame.pack(fill="both", expand=True)
        text = tk.Text(frame, bg="black", fg=FG, font=("Courier", 10))
        text.pack(fill="both", expand=True)

        lines = [
            "CYBER BIOS v7.0",
            "CPU CHECK... OK",
            "RAM CHECK... OK",
            "DISK READY...",
            "BOOT SEQUENCE START"
        ]

        def run(i=0):
            if i < len(lines):
                text.insert(tk.END, lines[i] + "\n")
                self.root.after(400, lambda: run(i + 1))
            else:
                self.root.after(600, self.boot)
        run()

    # ==================================================
    # BOOT
    # ==================================================
    def boot(self):
        self.clear()
        frame = tk.Frame(self.root, bg="black")
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="BOOTING CYBER OS...", fg=FG, bg="black").pack(pady=20)
        bar = ttk.Progressbar(frame, length=400)
        bar.pack()
        status = tk.Label(frame, fg=FG, bg="black")
        status.pack()

        steps = ["Kernel", "Drivers", "Security", "UI Engine", "Finalizing"]
        def update(i=0, v=0):
            if i < len(steps):
                status.config(text=steps[i])
                bar["value"] = v
                self.root.after(400, lambda: update(i + 1, v + 20))
            else:
                self.root.after(600, self.login)
        update()

    # ==================================================
    # LOGIN / REGISTER
    # ==================================================
    def login(self):
        self.clear()
        f = tk.Frame(self.root, bg=BG)
        f.pack(expand=True)
        tk.Label(f, text="LOGIN SYSTEM", fg=FG, bg=BG, font=("Courier", 12)).pack(pady=10)
        self.u = tk.Entry(f, bg=DARK, fg=FG, insertbackground=FG)
        self.u.pack(pady=5)
        self.p = tk.Entry(f, bg=DARK, fg=FG, show="*", insertbackground=FG)
        self.p.pack(pady=5)
        tk.Button(f, text="LOGIN", command=self.do_login, bg=DARK, fg=FG, width=15).pack(pady=5)
        tk.Button(f, text="REGISTER", command=self.register, bg=DARK, fg=FG, width=15).pack()

    def register(self):
        u, p = self.u.get(), self.p.get()
        if not u or not p: return
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password, failed_attempts, locked) VALUES (?,?,0,0)",
                      (u, hash_password(p)))
            conn.commit()
            messagebox.showinfo("OK", "USER CREATED")
        except:
            messagebox.showerror("ERROR", "USER ALREADY EXISTS")
        conn.close()

    def do_login(self):
        u, p = self.u.get(), self.p.get()
        now = str(datetime.datetime.now())
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("SELECT username, password, failed_attempts, locked FROM users WHERE username=?", (u,))
        data = c.fetchone()

        if not data:
            conn.close()
            return messagebox.showerror("ERROR", "NOT FOUND")

        user, pw, fails, locked = data
        if locked:
            conn.close()
            return messagebox.showerror("LOCKED", "ACCOUNT LOCKED")

        if hash_password(p) == pw:
            c.execute("UPDATE users SET failed_attempts=0 WHERE username=?", (u,))
            c.execute("INSERT INTO accounts VALUES (NULL,?,?)", (now, u))
            conn.commit()
            conn.close()
            self.current_user = u
            self.desktop()
        else:
            fails += 1
            if fails >= 3:
                c.execute("UPDATE users SET locked=1 WHERE username=?", (u,))
            else:
                c.execute("UPDATE users SET failed_attempts=? WHERE username=?", (fails, u))
            c.execute("INSERT INTO logs VALUES (NULL,?,?,?,?)", (now, u, p, "FAILED"))
            conn.commit()
            conn.close()
            messagebox.showerror("FAILED", f"Attempt {fails}/3")

    # ==================================================
    # DESKTOP
    # ==================================================
    def desktop(self):
        self.clear()
        desktop = tk.Frame(self.root, bg="black")
        desktop.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(desktop, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.matrix_running = True
        self.matrix()

        # TASKBAR
        taskbar = tk.Frame(self.root, bg="#111", height=40)
        taskbar.place(relx=0, rely=0.95, relwidth=1)

        tk.Button(taskbar, text="START", command=self.start_menu, bg="#222", fg=FG, padx=10).pack(side="left")
        tk.Button(taskbar, text="LOGOUT", command=self.login, bg="#222", fg=FG, padx=10).pack(side="right")

        # ICONS
        self.icon(desktop, "TOOLS", self.open_tools, 50, 50)
        self.icon(desktop, "LOGS", self.open_logs, 50, 120)
        self.icon(desktop, "ACCOUNTS", self.open_accounts, 50, 190)
        self.icon(desktop, "FILES", self.open_files, 50, 260)

    def icon(self, parent, name, cmd, x, y):
        tk.Button(parent, text=name, bg="#111", fg=FG, command=cmd, width=10).place(x=x, y=y)

    def start_menu(self):
        m = tk.Frame(self.root, bg="#222", bd=1, relief="raised")
        m.place(x=0, rely=0.6, width=200, height=210)
        tk.Button(m, text="Tools", command=self.open_tools, bg="#111", fg=FG).pack(fill="x")
        tk.Button(m, text="Logs (Full)", command=self.open_logs, bg="#111", fg=FG).pack(fill="x")
        tk.Button(m, text="Accounts", command=self.open_accounts, bg="#111", fg=FG).pack(fill="x")
        tk.Button(m, text="Files", command=self.open_files, bg="#111", fg=FG).pack(fill="x")
        tk.Button(m, text="Shutdown", command=self.root.quit, bg="red", fg="white").pack(fill="x", side="bottom")
        tk.Button(m, text="Close Menu", command=m.destroy, bg="#333", fg="white").pack(fill="x", side="bottom")

    # ==================================================
    # WINDOW SYSTEM
    # ==================================================
    def window(self, title, builder):
        w = tk.Frame(self.root, bg="#111", bd=2, relief="raised")
        w.place(x=250, y=100, width=450, height=350)

        top = tk.Frame(w, bg="#222")
        top.pack(fill="x")
        tk.Label(top, text=title, fg=FG, bg="#222").pack(side="left", padx=5)
        tk.Button(top, text="X", bg="red", command=w.destroy).pack(side="right")

        body = tk.Frame(w, bg="#111")
        body.pack(fill="both", expand=True)
        builder(body)

        def drag(e):
            w.place(x=e.x_root-200, y=e.y_root-20)
        top.bind("<B1-Motion>", drag)

    def fullscreen(self, title, builder):
        w = tk.Frame(self.root, bg="#111")
        w.place(x=0, y=0, relwidth=1, relheight=0.95)
        top = tk.Frame(w, bg="#222", height=40)
        top.pack(fill="x")
        tk.Label(top, text=title, fg=FG, bg="#222").pack(side="left", padx=10)
        tk.Button(top, text="X", bg="red", command=w.destroy).pack(side="right")
        body = tk.Frame(w, bg="black")
        body.pack(fill="both", expand=True)
        builder(body)

    # ==================================================
    # APPS LOGIC
    # ==================================================
    def open_tools(self): self.window("TOOLS", self.tools)
    def open_logs(self): self.fullscreen("SYSTEM LOGS", self.logs)
    def open_accounts(self): self.window("ACCOUNTS", self.accounts)
    def open_files(self): self.window("FILES", self.files)

    def tools(self, f):
        f.configure(bg="black")
        out = tk.Text(f, bg="black", fg=FG, font=("Courier", 9))
        out.pack(fill="both", expand=True)
        btn_f = tk.Frame(f, bg="black")
        btn_f.pack(fill="x")

        def add_tool(name, cmd):
            tk.Button(btn_f, text=name, command=cmd, bg="#222", fg=FG, width=12).pack(side="left", padx=2, pady=2)

        add_tool("PASS GEN", lambda: out.insert(tk.END, "".join(random.choice("abc123!@#XYZ") for _ in range(12))+"\n"))
        add_tool("SCAN", lambda: out.insert(tk.END, "Scanning Ports: 21, 22, 80, 443... [OK]\n"))
        add_tool("HASH", lambda: out.insert(tk.END, hash_password("admin")+"\n"))

    def logs(self, f):
        t = ttk.Treeview(f, columns=("t","u","p","s"), show="headings")
        for c in ("t","u","p","s"): t.heading(c, text=c.upper())
        t.pack(fill="both", expand=True)
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("SELECT time, username, password, status FROM logs")
        for r in c.fetchall(): t.insert("", "end", values=r)
        conn.close()

    def accounts(self, f):
        t = ttk.Treeview(f, columns=("t","u"), show="headings")
        t.heading("t", text="LOGIN TIME")
        t.heading("u", text="USER")
        t.pack(fill="both", expand=True)
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("SELECT time, username FROM accounts")
        rows = c.fetchall()
        for r in rows: t.insert("", "end", values=r)
        conn.close()
        if not rows: tk.Label(f, text="NO LOGIN HISTORY", fg="red", bg="black").pack()

    def files(self, f):
        tk.Label(f, text=f"CURRENT USER: {self.current_user}", fg=FG, bg="black").pack()
        tk.Label(f, text="LOCATION: /user_data/", fg=FG, bg="black").pack()
        tk.Button(f, text="Create Test File", command=lambda: fs.create_file(self.current_user, "docs", "test", "CyberOS Data"), bg="#222", fg=FG).pack(pady=10)

    def matrix(self):
        if not self.matrix_running or not self.canvas: return
        w, h = max(1, self.canvas.winfo_width()), max(1, self.canvas.winfo_height())
        for _ in range(3):
            self.canvas.create_text(random.randint(0, w), random.randint(0, h),
                                    text=random.choice("01ABCDEF"), fill="#003300", font=("Courier", 8))
        if len(self.canvas.find_all()) > 250:
            self.canvas.delete(self.canvas.find_all()[:10])
        self.root.after(50, self.matrix)

# ======================================================
# RUN
# ======================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = CyberOS(root)
    app.bios()
    root.mainloop()