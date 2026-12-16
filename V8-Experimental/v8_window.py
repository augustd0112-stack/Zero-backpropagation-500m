"""Session-only desktop client. A single worker owns all model state."""
import queue
import sys
import threading
import tkinter as tk
from tkinter import ttk


PAPER = "#FAF8F3"
WHITE = "#FFFEFB"
INK = "#242E2C"
GREEN = "#155948"
HOVER = "#0D4436"
MUTED = "#626B65"
RULE = "#DDDCD2"
OCHRE = "#95622F"
ERROR = "#A33C30"


def _worker(path, jobs, results):
    model = None
    while True:
        action, generation, message = jobs.get()
        if action == "close":
            return
        try:
            if action == "open":
                from v5_engine import Dialogue
                model = Dialogue(path)
                value = (int(model.meta["parameters"]), getattr(model, "board", None))
            elif action == "reset":
                model.reset()
                value = None
            else:
                value = model.reply(message)
                if not value.strip():
                    raise ValueError("The model returned no text.")
                value = (value, getattr(model, "last_reasoning", "") or "")
            results.put((generation, action, value, None))
        except Exception as exc:
            results.put((generation, action, None, str(exc) or type(exc).__name__))


class _Chat:
    def __init__(self, root, path, name, expanded=True):
        self.root = root
        self.name = name
        self.jobs = queue.Queue()
        self.results = queue.Queue()
        self.generation = 0
        self.state = "open"
        self.last_reply = ""
        self.last_reasoning = ""
        self.expanded = expanded
        self.sections = {}
        self.poll_id = self.feedback_id = None
        scale = max(1, root.winfo_fpixels("1i") / 96)
        self.px = p = lambda v: round(v * scale)
        root.configure(bg=PAPER)
        root.title(name)
        w = min(p(780), root.winfo_screenwidth() - p(44))
        h = min(p(772), root.winfo_screenheight() - p(94))
        root.minsize(min(w, p(490)), min(h, p(445)))
        root.geometry(f"{w}x{h}+{(root.winfo_screenwidth()-w)//2}+{max(0,(root.winfo_screenheight()-h)//2-p(18))}")
        root.grid_columnconfigure(0, weight=1)
        root.grid_rowconfigure(1, weight=1)

        self.logo = tk.PhotoImage(width=p(36), height=p(36), master=root)
        for x, y, color in [(0,0,GREEN), (20,0,"#C4874E"), (0,20,"#7BA68D"), (20,20,GREEN)]:
            self.logo.put(color, to=(p(x),p(y),p(x+16),p(y+16)))
        root.iconphoto(True, self.logo)
        head = tk.Frame(root, bg=PAPER)
        head.grid(row=0, column=0, sticky="ew", padx=p(26), pady=(p(19),p(16)))
        head.grid_columnconfigure(1, weight=1)
        tk.Label(head, bg=PAPER, image=self.logo, bd=0).grid(row=0, column=0, rowspan=2, padx=(0,p(14)))
        self.heading = tk.Label(head, text=name, font=("Georgia",18,"bold"), bg=PAPER, fg=INK,
                                padx=0, pady=0, justify="left", anchor="w")
        self.heading.grid(row=0, column=1, sticky="ew", padx=(0,p(8)))
        self.heading.bind("<Configure>", lambda e: self.heading.configure(wraplength=max(1,e.width-4)))
        self.details = tk.StringVar(root, "Offline  ·  Session only")
        tk.Label(head, textvariable=self.details, font=("Segoe UI",9), bg=PAPER, fg=MUTED,
                 padx=0, pady=0).grid(row=1, column=1, sticky="w")
        self.new = tk.Button(head, text="＋  New chat", command=self.new_chat, relief="flat",
                             borderwidth=0, bg="#E6EEE6", fg=GREEN, activebackground="#D7E6DA",
                             activeforeground=HOVER, font=("Segoe UI",10,"bold"),
                             padx=p(13), pady=p(7), cursor="hand2")
        self.new.grid(row=0, column=2, rowspan=2, sticky="e")

        area = tk.Frame(root, bg=PAPER, highlightthickness=0)
        area.grid(row=1, column=0, sticky="nsew")
        area.grid_rowconfigure(1, weight=1)
        area.grid_columnconfigure(0, weight=1)
        tk.Frame(area, bg=RULE, height=1).grid(row=0, column=0, columnspan=2, sticky="ew")
        self.history = tk.Text(area, width=1, height=1, state="disabled", wrap="word",
                               font=("Segoe UI",12), bg=PAPER, fg=INK, bd=0, highlightthickness=0,
                               cursor="xterm", padx=p(30), pady=p(10), exportselection=False,
                               selectbackground="#BCD9CD", selectforeground=INK,
                               inactiveselectbackground="#DCE9E1", takefocus=True)
        self.history.grid(row=1, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(area, orient="vertical", command=self.history.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        def on_scroll(first, last):
            scroll.set(first, last)
            if float(first) <= 0 and float(last) >= 1:
                scroll.grid_remove()
            else:
                scroll.grid()
        self.history.configure(yscrollcommand=on_scroll)
        for tag, color in (("You",OCHRE), (name,GREEN), ("Notice",ERROR)):
            self.history.tag_configure(tag, foreground=color, font=("Segoe UI",9,"bold"),
                                       spacing1=p(14), spacing3=p(3))
        self.history.tag_configure("body", spacing2=p(3), spacing3=p(5))
        self.history.tag_configure("disclosure", spacing1=p(2), spacing3=p(5))
        self.history.tag_configure("steps", foreground="#48665C", background="#EDF2EB",
                                   font=("Segoe UI", 10), lmargin1=p(14), lmargin2=p(14),
                                   rmargin=p(10), spacing1=p(3), spacing2=p(2), spacing3=p(5))
        self.history.tag_configure("warning", foreground=ERROR, spacing2=p(3), spacing3=p(5))
        self.welcome = tk.Frame(area, bg=PAPER)
        tk.Label(self.welcome, text="Start a conversation", fg=INK, bg=PAPER,
                 font=("Georgia",21)).pack()
        tk.Label(self.welcome, text="Your chat stays in memory until you clear it or close the app.",
                 fg=MUTED, bg=PAPER, font=("Segoe UI",10), wraplength=p(380)).pack(pady=(p(7),0))
        self.welcome.place(relx=.5, rely=.47, anchor="center")
        self.context = tk.Menu(root, tearoff=False)
        self.context.add_command(label="Copy selection", command=self.copy_selection, accelerator="Ctrl+C")
        self.context.add_command(label="Copy last reply", command=self.copy_last)
        self.context.add_separator()
        self.context.add_command(label="Select all", command=self.select_all, accelerator="Ctrl+A")
        self.history.bind("<Button-3>", self.popup)
        self.history.bind("<Control-a>", self.select_all)
        self.history.bind("<Control-c>", self.copy_selection)

        footer = tk.Frame(root, bg=PAPER)
        footer.grid(row=2, column=0, sticky="ew", padx=p(24), pady=(p(6),p(15)))
        footer.grid_columnconfigure(0, weight=1)
        self.status = tk.Label(footer, bg=PAPER, font=("Segoe UI",9), anchor="w")
        self.status.grid(row=0, column=0, sticky="w", pady=(0,p(7)))
        self.copy = tk.Button(footer, text="Copy last reply", command=self.copy_last,
                              bg=PAPER, fg=GREEN, activeforeground=HOVER, activebackground=PAPER,
                              font=("Segoe UI",9), bd=0, relief="flat", padx=0, pady=0, cursor="hand2")
        self.copy.grid(row=0, column=1, sticky="e", pady=(0,p(7)))
        self.copy.grid_remove()
        self.box = tk.Frame(footer, bg=WHITE, highlightthickness=1, highlightbackground=RULE)
        self.box.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.box.grid_columnconfigure(0, weight=1)
        self.draft = tk.Text(self.box, width=1, height=3, bg=WHITE, fg=INK, bd=0,
                             highlightthickness=0, insertbackground=GREEN, wrap="word",
                             undo=True, maxundo=100, font=("Segoe UI",12),
                             selectbackground="#BCD9CD", selectforeground=INK)
        self.draft.grid(row=0, column=0, sticky="nsew", padx=p(14), pady=p(12))
        self.send = tk.Button(self.box, text="Send", relief="flat", bd=0, command=self.submit,
                              activebackground=HOVER, activeforeground=WHITE, fg=WHITE,
                              disabledforeground="#64776F", padx=p(17), pady=p(8),
                              font=("Segoe UI",10,"bold"))
        self.send.grid(row=0, column=1, sticky="se", padx=(0,p(12)), pady=p(12))
        tk.Label(footer, text="Enter to send    ·    Shift + Enter for a new line    ·    Ctrl + N for new chat",
                 bg=PAPER, fg=MUTED, font=("Segoe UI",9), padx=0).grid(
                     row=2, column=0, columnspan=2, sticky="w", pady=(p(7),0))
        self.draft.bind("<FocusIn>", lambda e: self.box.configure(highlightbackground=GREEN))
        self.draft.bind("<FocusOut>", lambda e: self.box.configure(highlightbackground=RULE))
        self.draft.bind("<Return>", self._enter)
        self.draft.bind("<KP_Enter>", self._enter)
        self.draft.bind("<<Modified>>", self._edit)
        root.bind("<Control-n>", self.new_chat)
        root.bind("<Control-l>", lambda e: self.draft.focus_set())
        root.protocol("WM_DELETE_WINDOW", self.close)
        threading.Thread(target=_worker, args=(path,self.jobs,self.results), daemon=True).start()
        self._request("open")
        self.poll_id = root.after(45, self._poll)
        self.draft.focus_set()

    def _enter(self, event):
        if event.state & 1:
            if self.draft.tag_ranges("sel"):
                self.draft.delete("sel.first", "sel.last")
            self.draft.insert("insert", "\n")
            self.draft.see("insert")
        else:
            self.submit()
        return "break"

    def _edit(self, event=None):
        if self.draft.edit_modified():
            self.draft.edit_modified(False)
            self._enable_send()

    def _enable_send(self):
        ready = self.state == "ready" and bool(self.draft.get("1.0","end-1c").strip())
        self.send.configure(state="normal" if ready else "disabled",
                            bg=GREEN if ready else "#E3EAE4", cursor="hand2" if ready else "arrow")

    def _request(self, action, text=""):
        self.state = action
        self.status.configure(text={"open":"Opening local model…", "reset":"Clearing conversation…",
                                    "reply":"Thinking…"}[action], fg=OCHRE)
        self.new.configure(state="normal" if action=="reply" else "disabled")
        self._enable_send()
        self.jobs.put((action, self.generation, text))

    def _poll(self):
        try:
            while True:
                generation, action, value, error = self.results.get_nowait()
                if generation != self.generation:
                    continue
                self.state = "ready"
                if error:
                    if action != "reply":
                        self.state = "failed"
                    self.append("Notice", error)
                elif action == "open":
                    count, board = value
                    backend = "R9700 hybrid" if board else "CPU"
                    self.details.set(f"Offline  ·  {count:,} parameters  ·  {backend}")
                elif action == "reply":
                    self.last_reply, self.last_reasoning = value
                    self.append(self.name, self.last_reply, self.last_reasoning)
                    self.copy.grid()
                    self.copy.configure(text="Copy last reply")
                retry = self.state == "failed"
                self.new.configure(state="normal", text="Retry" if retry else "＋  New chat")
                self.status.configure(text="Model unavailable" if retry else "Ready  ·  Chat is not saved",
                                      fg=ERROR if retry else GREEN)
                self._enable_send()
        except queue.Empty:
            pass
        self.poll_id = self.root.after(45, self._poll)

    def _reasoning(self, steps):
        # Each reply has an independent tag. Eliding its text keeps older
        # explanations selectable and aligned as the window changes size.
        tag = f"reasoning-{len(self.sections)}"
        button = tk.Button(self.history, font=("Segoe UI", 9, "bold"), cursor="hand2",
                           relief="flat", borderwidth=0, padx=self.px(10), pady=self.px(4),
                           fg=GREEN, bg="#E6EEE6", activeforeground=HOVER, activebackground="#D7E6DA")
        self.sections[tag] = button
        def show(visible):
            self.history.tag_configure(tag, elide=not visible)
            button.configure(text="▼  Reasoning" if visible else "▶  Reasoning")
        button.configure(command=lambda: show(self.history.tag_cget(tag, "elide") == "1"))
        show(self.expanded)
        self.history.window_create("end", window=button)
        self.history.insert("end", "\n", "disclosure")
        self.history.insert("end", steps.rstrip()+"\n", ("steps", tag))

    def append(self, who, text, reasoning=""):
        self.welcome.place_forget()
        self.history.configure(state="normal")
        self.history.insert("end", (who if who==self.name else who.upper())+"\n", who)
        if reasoning.strip():
            self._reasoning(reasoning)
        self.history.insert("end", text+"\n", "warning" if who=="Notice" else "body")
        self.history.configure(state="disabled")
        self.history.see("end")

    def submit(self):
        message = self.draft.get("1.0","end-1c").strip()
        if not message or self.state != "ready":
            return
        self.draft.delete("1.0","end")
        self.draft.edit_reset()
        self.append("You", message)
        self._request("reply", message)
        self.draft.focus_set()

    def new_chat(self, event=None):
        if self.state in ("open","reset"):
            return "break"
        retry = self.state == "failed"
        self.generation += 1
        self.history.configure(state="normal")
        for tag, button in self.sections.items():
            button.destroy()
            self.history.tag_delete(tag)
        self.sections.clear()
        self.history.delete("1.0","end")
        self.history.configure(state="disabled")
        if not retry:
            self.draft.delete("1.0","end")
            self.draft.edit_reset()
        self.last_reply = ""
        self.last_reasoning = ""
        self.copy.grid_remove()
        self.welcome.place(relx=.5, rely=.47, anchor="center")
        self._request("open" if retry else "reset")
        self.draft.focus_set()
        return "break"

    def select_all(self, event=None):
        self.history.tag_add("sel","1.0","end-1c")
        return "break"

    def _copy(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    def copy_selection(self, event=None):
        if self.history.tag_ranges("sel"):
            self._copy(self.history.tk.call(self.history, "get", "-displaychars", "sel.first", "sel.last"))
        return "break"

    def copy_last(self):
        if self.last_reply:
            self._copy(self.last_reply)
            self.copy.configure(text="Copied")
            if self.feedback_id is not None:
                self.root.after_cancel(self.feedback_id)
            self.feedback_id = self.root.after(1400, lambda: self.copy.configure(text="Copy last reply"))

    def popup(self, event):
        self.context.entryconfigure(0, state="normal" if self.history.tag_ranges("sel") else "disabled")
        self.context.entryconfigure(1, state="normal" if self.last_reply else "disabled")
        self.context.tk_popup(event.x_root, event.y_root)
        return "break"

    def close(self):
        self.jobs.put(("close",self.generation,""))
        for timer in (self.poll_id,self.feedback_id):
            if timer is not None:
                self.root.after_cancel(timer)
        self.root.destroy()


def launch(model_path, name, expanded=True):
    """Open one local chat window with an absolute path to a model archive."""
    if sys.platform == "win32":
        import ctypes
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    _Chat(root,model_path,name,expanded)
    root.mainloop()
