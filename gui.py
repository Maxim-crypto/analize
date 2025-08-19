from __future__ import annotations
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from datetime import datetime
import threading
from .parser import LogParser
from .analyzer import LogAnalyzer
from .visualizer import LogVisualizer
from .report import save_json

class LogGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Log Analyzer GUI")
        self.file_var = tk.StringVar()
        self.keyword_var = tk.StringVar()
        self.start_var = tk.StringVar()
        self.end_var = tk.StringVar()
        self.levels_var = tk.StringVar()
        self.summary_text = tk.Text(self.root, height=15)

        self._build()

    def _build(self):
        frm = ttk.Frame(self.root, padding=10)
        frm.pack(fill=tk.BOTH, expand=True)

        # File row
        row1 = ttk.Frame(frm); row1.pack(fill=tk.X, pady=4)
        ttk.Label(row1, text="Log file:").pack(side=tk.LEFT)
        ttk.Entry(row1, textvariable=self.file_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)
        ttk.Button(row1, text="Browse", command=self._browse).pack(side=tk.LEFT)

        # Filters
        row2 = ttk.Frame(frm); row2.pack(fill=tk.X, pady=4)
        ttk.Label(row2, text="Keyword:").pack(side=tk.LEFT)
        ttk.Entry(row2, textvariable=self.keyword_var, width=20).pack(side=tk.LEFT, padx=6)
        ttk.Label(row2, text="Start (YYYY-MM-DD HH:MM:SS):").pack(side=tk.LEFT)
        ttk.Entry(row2, textvariable=self.start_var, width=20).pack(side=tk.LEFT, padx=6)
        ttk.Label(row2, text="End:").pack(side=tk.LEFT)
        ttk.Entry(row2, textvariable=self.end_var, width=20).pack(side=tk.LEFT, padx=6)
        ttk.Label(row2, text="Levels (comma):").pack(side=tk.LEFT)
        ttk.Entry(row2, textvariable=self.levels_var, width=20).pack(side=tk.LEFT, padx=6)

        # Actions
        row3 = ttk.Frame(frm); row3.pack(fill=tk.X, pady=8)
        ttk.Button(row3, text="Analyze", command=self._analyze_async).pack(side=tk.LEFT)
        ttk.Button(row3, text="Save JSON", command=self._save_json).pack(side=tk.LEFT, padx=6)
        ttk.Button(row3, text="Bar Chart", command=lambda: self._save_plot("bar")).pack(side=tk.LEFT, padx=6)
        ttk.Button(row3, text="Timeline", command=lambda: self._save_plot("timeline")).pack(side=tk.LEFT, padx=6)

        # Summary
        ttk.Label(frm, text="Summary:").pack(anchor=tk.W)
        self.summary_text.pack(fill=tk.BOTH, expand=True)

    def _browse(self):
        fp = filedialog.askopenfilename(title="Select log file", filetypes=[("Log files","*.log"), ("All","*.*")])
        if fp:
            self.file_var.set(fp)

    def _parse_dates(self):
        start = self.start_var.get().strip() or None
        end = self.end_var.get().strip() or None
        sdt = datetime.strptime(start, "%Y-%m-%d %H:%M:%S") if start else None
        edt = datetime.strptime(end, "%Y-%m-%d %H:%M:%S") if end else None
        return sdt, edt

    def _analyze_async(self):
        threading.Thread(target=self._analyze, daemon=True).start()

    def _analyze(self):
        try:
            logfile = self.file_var.get().strip()
            if not logfile:
                messagebox.showerror("Error", "Please select a log file")
                return
            parser = LogParser()
            entries = list(parser.parse_file(logfile))

            sdt, edt = self._parse_dates()
            levels = [s.strip() for s in self.levels_var.get().split(",") if s.strip()] or None

            analyzer = LogAnalyzer(entries)
            entries = analyzer.filter(keyword=self.keyword_var.get().strip() or None, start=sdt, end=edt, levels=levels)
            analyzer = LogAnalyzer(entries)

            summary = analyzer.summary()
            self._set_summary(summary)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _set_summary(self, summary: dict):
        import json
        self.summary_text.delete("1.0", tk.END)
        self.summary_text.insert(tk.END, json.dumps(summary, indent=2))

    def _save_json(self):
        try:
            path = filedialog.asksaveasfilename(defaultextension=".json")
            if not path:
                return
            parser = LogParser()
            entries = list(parser.parse_file(self.file_var.get().strip()))
            sdt, edt = self._parse_dates()
            levels = [s.strip() for s in self.levels_var.get().split(",") if s.strip()] or None
            from .analyzer import LogAnalyzer
            analyzer = LogAnalyzer(entries).filter(keyword=self.keyword_var.get().strip() or None, start=sdt, end=edt, levels=levels)
            from .analyzer import LogAnalyzer as LA
            summary = LA(analyzer).summary() if isinstance(analyzer, list) else analyzer.summary()
            save_json(summary, path)
            messagebox.showinfo("Saved", f"JSON saved to {path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _save_plot(self, kind: str):
        try:
            path = filedialog.asksaveasfilename(defaultextension=".png")
            if not path:
                return
            parser = LogParser()
            entries = list(parser.parse_file(self.file_var.get().strip()))
            viz = LogVisualizer(entries)
            if kind == "bar":
                viz.save_counts_bar(path)
            else:
                viz.save_timeline(path)
            messagebox.showinfo("Saved", f"Plot saved to {path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

def launch():
    root = tk.Tk()
    LogGUI(root)
    root.mainloop()

if __name__ == "__main__":
    launch()
