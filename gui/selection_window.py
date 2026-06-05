import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import time
from core.indexer import build_index


class SelectionWindow(tk.Frame):
    def __init__(self, parent, on_index_built, colors):
        super().__init__(parent, bg=colors["light"])
        self.on_index_built = on_index_built
        self.colors = colors
        self.folder_path = None
        self._build_ui()

    def _build_ui(self):
        # Page header
        header = tk.Frame(self, bg=self.colors["white"], pady=20)
        header.pack(fill=tk.X, padx=30, pady=(30, 0))

        tk.Label(
            header,
            text="Scan Decks",
            font=("Segoe UI", 22, "bold"),
            fg=self.colors["primary"],
            bg=self.colors["white"]
        ).pack(anchor="w", padx=20)

        tk.Label(
            header,
            text="Select a folder to scan and index all PowerPoint presentations",
            font=("Segoe UI", 10),
            fg=self.colors["text_muted"],
            bg=self.colors["white"]
        ).pack(anchor="w", padx=20, pady=(5, 15))

        tk.Frame(header, bg=self.colors["accent"], height=3).pack(
            fill=tk.X, padx=20
        )

        # Main card
        card = tk.Frame(self, bg=self.colors["white"])
        card.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        # Folder selection
        folder_card = tk.Frame(
            card, bg=self.colors["light"],
            pady=20, padx=20
        )
        folder_card.pack(fill=tk.X, padx=20, pady=20)

        tk.Label(
            folder_card,
            text="PRESENTATION FOLDER",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["text_muted"],
            bg=self.colors["light"]
        ).pack(anchor="w")

        path_frame = tk.Frame(folder_card, bg=self.colors["light"])
        path_frame.pack(fill=tk.X, pady=(8, 0))

        self.folder_label = tk.Label(
            path_frame,
            text="No folder selected",
            font=("Segoe UI", 10),
            fg=self.colors["text_muted"],
            bg=self.colors["white"],
            anchor="w",
            padx=10,
            pady=8,
            width=60,
            relief=tk.FLAT,
            bd=1
        )
        self.folder_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Button(
            path_frame,
            text="Browse Folder",
            command=self._browse_folder,
            bg=self.colors["primary"],
            fg=self.colors["white"],
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.RIGHT, padx=(10, 0))

        # Scan button
        self.scan_btn = tk.Button(
            card,
            text="▶   Start Scanning",
            command=self._start_scan,
            bg=self.colors["accent"],
            fg=self.colors["white"],
            font=("Segoe UI", 12, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=12,
            cursor="hand2",
            state=tk.DISABLED
        )
        self.scan_btn.pack(pady=10)

        # Progress section
        progress_frame = tk.Frame(card, bg=self.colors["white"])
        progress_frame.pack(fill=tk.X, padx=20, pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Corporate.Horizontal.TProgressbar",
            troughcolor=self.colors["light"],
            background=self.colors["primary"],
            thickness=8
        )

        self.progress = ttk.Progressbar(
            progress_frame,
            orient="horizontal",
            length=600,
            mode="determinate",
            style="Corporate.Horizontal.TProgressbar"
        )
        self.progress.pack(fill=tk.X, pady=5)

        self.status_label = tk.Label(
            progress_frame,
            text="Ready to scan",
            font=("Segoe UI", 9),
            fg=self.colors["text_muted"],
            bg=self.colors["white"]
        )
        self.status_label.pack(anchor="w")

        # Live stats frame
        stats_frame = tk.Frame(card, bg=self.colors["white"])
        stats_frame.pack(fill=tk.X, padx=20, pady=(10, 0))

        # PPT count card
        self.ppt_count_frame = tk.Frame(
            stats_frame,
            bg=self.colors["primary"],
            padx=12, pady=8
        )
        self.ppt_count_frame.pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(
            self.ppt_count_frame,
            text="PPTs SCANNED",
            font=("Segoe UI", 7, "bold"),
            fg=self.colors["secondary"],
            bg=self.colors["primary"]
        ).pack()

        self.ppt_count_label = tk.Label(
            self.ppt_count_frame,
            text="0",
            font=("Segoe UI", 20, "bold"),
            fg=self.colors["white"],
            bg=self.colors["primary"]
        )
        self.ppt_count_label.pack()

        tk.Label(
            self.ppt_count_frame,
            text="Total files found",
            font=("Segoe UI", 7),
            fg="#AAAACC",
            bg=self.colors["primary"]
        ).pack()

        # Slide count card
        self.slide_count_frame = tk.Frame(
            stats_frame,
            bg=self.colors["primary"],
            padx=12, pady=8
        )
        self.slide_count_frame.pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(
            self.slide_count_frame,
            text="SLIDES INDEXED",
            font=("Segoe UI", 7, "bold"),
            fg=self.colors["secondary"],
            bg=self.colors["primary"]
        ).pack()

        self.slide_count_label = tk.Label(
            self.slide_count_frame,
            text="0",
            font=("Segoe UI", 20, "bold"),
            fg=self.colors["white"],
            bg=self.colors["primary"]
        )
        self.slide_count_label.pack()

        tk.Label(
            self.slide_count_frame,
            text="Total slides processed",
            font=("Segoe UI", 7),
            fg="#AAAACC",
            bg=self.colors["primary"]
        ).pack()

        # Time taken card
        self.time_frame = tk.Frame(
            stats_frame,
            bg=self.colors["accent"],
            padx=12, pady=8
        )
        self.time_frame.pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(
            self.time_frame,
            text="TOOL TIME",
            font=("Segoe UI", 7, "bold"),
            fg=self.colors["white"],
            bg=self.colors["accent"]
        ).pack()

        self.time_label = tk.Label(
            self.time_frame,
            text="0s",
            font=("Segoe UI", 20, "bold"),
            fg=self.colors["white"],
            bg=self.colors["accent"]
        )
        self.time_label.pack()

        tk.Label(
            self.time_frame,
            text="Time taken by tool",
            font=("Segoe UI", 7),
            fg="#CCFFCC",
            bg=self.colors["accent"]
        ).pack()

        # Manual time card
        self.manual_frame = tk.Frame(
            stats_frame,
            bg="#8B0000",
            padx=12, pady=8
        )
        self.manual_frame.pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(
            self.manual_frame,
            text="MANUAL TIME",
            font=("Segoe UI", 7, "bold"),
            fg="#FFAAAA",
            bg="#8B0000"
        ).pack()

        self.manual_label = tk.Label(
            self.manual_frame,
            text="0s",
            font=("Segoe UI", 20, "bold"),
            fg=self.colors["white"],
            bg="#8B0000"
        )
        self.manual_label.pack()

        tk.Label(
            self.manual_frame,
            text="Est. time if done manually",
            font=("Segoe UI", 7),
            fg="#FFAAAA",
            bg="#8B0000"
        ).pack()

        # Time saved card
        self.saved_frame = tk.Frame(
            stats_frame,
            bg=self.colors["secondary"],
            padx=12, pady=8
        )
        self.saved_frame.pack(side=tk.LEFT)

        tk.Label(
            self.saved_frame,
            text="TIME SAVED",
            font=("Segoe UI", 7, "bold"),
            fg=self.colors["dark"],
            bg=self.colors["secondary"]
        ).pack()

        self.saved_label = tk.Label(
            self.saved_frame,
            text="0%",
            font=("Segoe UI", 20, "bold"),
            fg=self.colors["dark"],
            bg=self.colors["secondary"]
        )
        self.saved_label.pack()

        tk.Label(
            self.saved_frame,
            text="Efficiency vs manual",
            font=("Segoe UI", 7),
            fg=self.colors["dark"],
            bg=self.colors["secondary"]
        ).pack()

    def _browse_folder(self):
        folder = filedialog.askdirectory(title="Select Folder")
        if folder:
            self.folder_path = folder
            self.folder_label.config(
                text=folder,
                fg=self.colors["text_dark"]
            )
            self.scan_btn.config(state=tk.NORMAL)

    def _start_scan(self):
        if not self.folder_path:
            return
        self.scan_btn.config(state=tk.DISABLED)
        self.progress["value"] = 0
        self.ppt_count_label.config(text="0")
        self.slide_count_label.config(text="0")
        self.time_label.config(text="0s")
        self.manual_label.config(text="0s")
        self.saved_label.config(text="0%")
        threading.Thread(target=self._scan, daemon=True).start()

    def _scan(self):
        start_time = time.time()
        total_slides = 0

        def progress_callback(current, total, file_path):
            nonlocal total_slides
            percent = (current / total) * 100
            self.progress["value"] = percent
            filename = file_path.split("\\")[-1]

            try:
                from pptx import Presentation
                prs = Presentation(file_path)
                total_slides += len(prs.slides)
            except:
                pass

            elapsed = time.time() - start_time
            self.ppt_count_label.config(text=str(current))
            self.slide_count_label.config(text=str(total_slides))
            self.time_label.config(text=f"{elapsed:.1f}s")

            manual_seconds = current * 120
            if manual_seconds >= 3600:
                manual_text = f"{manual_seconds/3600:.1f}h"
            elif manual_seconds >= 60:
                manual_text = f"{manual_seconds//60}m {manual_seconds%60}s"
            else:
                manual_text = f"{manual_seconds}s"
            self.manual_label.config(text=manual_text)

            if manual_seconds > 0:
                saved = ((manual_seconds - elapsed) / manual_seconds) * 100
                saved = max(0, min(100, saved))
                self.saved_label.config(text=f"{saved:.1f}%")

            self.status_label.config(
                text=f"Scanning ({current}/{total}): {filename}"
            )

        try:
            index = build_index(self.folder_path, progress_callback)

            elapsed = time.time() - start_time
            total_ppts = len(index)
            total_slides_final = sum(len(s) for s in index.values())
            manual_seconds = total_ppts * 120

            self.ppt_count_label.config(text=str(total_ppts))
            self.slide_count_label.config(text=str(total_slides_final))
            self.time_label.config(text=f"{elapsed:.1f}s")

            if manual_seconds >= 3600:
                manual_text = f"{manual_seconds/3600:.1f}h"
            elif manual_seconds >= 60:
                manual_text = f"{manual_seconds//60}m {manual_seconds%60}s"
            else:
                manual_text = f"{manual_seconds}s"
            self.manual_label.config(text=manual_text)

            saved = ((manual_seconds - elapsed) / manual_seconds) * 100
            saved = max(0, min(100, saved))
            self.saved_label.config(text=f"{saved:.1f}%")

            self.status_label.config(
                text=f"✔ Scan complete — {total_ppts} presentations, {total_slides_final} slides indexed in {elapsed:.1f}s"
            )
            self.on_index_built(index)

        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}")
            self.scan_btn.config(state=tk.NORMAL)