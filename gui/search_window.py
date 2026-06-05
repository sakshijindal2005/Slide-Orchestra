import tkinter as tk
from tkinter import messagebox
from core.search_engine import search_slides


class SearchWindow(tk.Frame):
    def __init__(self, parent, index, on_results, colors):
        super().__init__(parent, bg=colors["light"])
        self.index = index
        self.on_results = on_results
        self.colors = colors
        self.search_results = []
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=self.colors["white"], pady=20)
        header.pack(fill=tk.X, padx=30, pady=(30, 0))

        tk.Label(
            header,
            text="Find Slides",
            font=("Segoe UI", 22, "bold"),
            fg=self.colors["primary"],
            bg=self.colors["white"]
        ).pack(anchor="w", padx=20)

        tk.Label(
            header,
            text="Search for keywords across all indexed presentations",
            font=("Segoe UI", 10),
            fg=self.colors["text_muted"],
            bg=self.colors["white"]
        ).pack(anchor="w", padx=20, pady=(5, 15))

        tk.Frame(header, bg=self.colors["accent"], height=3).pack(
            fill=tk.X, padx=20
        )

        # Bottom buttons always visible
        btn_frame = tk.Frame(self, bg=self.colors["light"])
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=30, pady=15)

        tk.Button(
            btn_frame,
            text="⬇   Export Selected as Presentation",
            command=self._export_selected,
            bg=self.colors["accent"],
            fg=self.colors["white"],
            font=("Segoe UI", 11, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            btn_frame,
            text="👁   Preview Selected Slides",
            command=self._preview_selected,
            bg=self.colors["primary"],
            fg=self.colors["white"],
            font=("Segoe UI", 11, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2"
        ).pack(side=tk.LEFT)

        # Main card
        card = tk.Frame(self, bg=self.colors["white"])
        card.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        search_frame = tk.Frame(
            card, bg=self.colors["light"],
            pady=15, padx=20
        )
        search_frame.pack(fill=tk.X, padx=20, pady=20)

        tk.Label(
            search_frame,
            text="SEARCH KEYWORD",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["text_muted"],
            bg=self.colors["light"]
        ).pack(anchor="w")

        input_frame = tk.Frame(search_frame, bg=self.colors["light"])
        input_frame.pack(fill=tk.X, pady=(8, 0))

        self.search_entry = tk.Entry(
            input_frame,
            font=("Segoe UI", 12),
            relief=tk.FLAT,
            bg=self.colors["white"],
            fg=self.colors["text_dark"],
            insertbackground=self.colors["primary"]
        )
        self.search_entry.pack(
            side=tk.LEFT, fill=tk.X,
            expand=True, ipady=10, padx=(0, 10)
        )
        self.search_entry.bind("<Return>", lambda e: self._search())

        tk.Button(
            input_frame,
            text="Search",
            command=self._search,
            bg=self.colors["primary"],
            fg=self.colors["white"],
            font=("Segoe UI", 11, "bold"),
            relief=tk.FLAT,
            padx=25,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.RIGHT)

        self.results_label = tk.Label(
            card,
            text="",
            font=("Segoe UI", 10),
            fg=self.colors["text_muted"],
            bg=self.colors["white"]
        )
        self.results_label.pack(anchor="w", padx=20, pady=(0, 10))

        list_frame = tk.Frame(card, bg=self.colors["white"])
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.results_listbox = tk.Listbox(
            list_frame,
            font=("Segoe UI", 10),
            selectmode=tk.MULTIPLE,
            yscrollcommand=scrollbar.set,
            relief=tk.FLAT,
            bg=self.colors["light"],
            fg=self.colors["text_dark"],
            selectbackground=self.colors["primary"],
            selectforeground=self.colors["white"],
            height=14,
            activestyle="none",
            borderwidth=0
        )
        self.results_listbox.pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True
        )
        scrollbar.config(command=self.results_listbox.yview)

    def _search(self):
        keyword = self.search_entry.get().strip()
        if not keyword:
            messagebox.showwarning("Warning", "Please enter a keyword!")
            return
        if not self.index:
            messagebox.showwarning("Warning", "Please scan a folder first!")
            return

        results = search_slides(self.index, keyword)
        self.search_results = results
        self.results_listbox.delete(0, tk.END)

        if not results:
            self.results_label.config(
                text="No results found.",
                fg=self.colors["danger"]
            )
            return

        self.results_label.config(
            text=f"Found {len(results)} matching slides:",
            fg=self.colors["accent"]
        )

        for r in results:
            filename = r["file_path"].split("\\")[-1]
            self.results_listbox.insert(
                tk.END,
                f"   📄  {filename}   —   Slide {r['slide_number']}"
            )

    def _get_selected_slides(self):
        selected = self.results_listbox.curselection()
        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select at least one slide!\nClick on a slide to select it."
            )
            return None
        return [self.search_results[i] for i in selected]

    def _export_selected(self):
        selected_slides = self._get_selected_slides()
        if selected_slides:
            self.on_results(selected_slides)

    def _preview_selected(self):
        selected_slides = self._get_selected_slides()
        if selected_slides:
            self.on_results(selected_slides)