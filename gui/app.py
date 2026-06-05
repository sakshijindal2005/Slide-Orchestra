import tkinter as tk
from tkinter import ttk, messagebox
from core.indexer import load_index, index_exists
from gui.selection_window import SelectionWindow
from gui.search_window import SearchWindow
from gui.preview_window import PreviewWindow
from gui.chat_window import ChatWindow
from utils.config import APP_TITLE, APP_WIDTH, APP_HEIGHT

# L&T Corporate Color Scheme
COLORS = {
    "primary": "#003087",
    "secondary": "#F5A800",
    "accent": "#00833E",
    "dark": "#001A4E",
    "light": "#F4F6F9",
    "white": "#FFFFFF",
    "text_dark": "#1A1A2E",
    "text_muted": "#6B7280",
    "border": "#E5E7EB",
    "success": "#00833E",
    "danger": "#DC2626",
    "card": "#FFFFFF",
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Slide Orchestra — L&T Enterprise Edition")
        self.geometry("1100x750")
        self.configure(bg=COLORS["light"])
        self.resizable(True, True)
        self.index = {}

        if index_exists():
            self.index = load_index()

        self._build_ui()

    def _build_ui(self):
        # Top header bar
        header = tk.Frame(self, bg=COLORS["primary"], height=65)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        # Logo area
        logo_frame = tk.Frame(header, bg=COLORS["primary"])
        logo_frame.pack(side=tk.LEFT, padx=20)

        logo_text = tk.Label(
            logo_frame,
            text="⬡",
            font=("Segoe UI", 24),
            fg=COLORS["secondary"],
            bg=COLORS["primary"]
        )
        logo_text.pack(side=tk.LEFT)

        title_frame = tk.Frame(logo_frame, bg=COLORS["primary"])
        title_frame.pack(side=tk.LEFT, padx=8)

        tk.Label(
            title_frame,
            text="SLIDE ORCHESTRA",
            font=("Segoe UI", 14, "bold"),
            fg=COLORS["white"],
            bg=COLORS["primary"]
        ).pack(anchor="w")

        tk.Label(
            title_frame,
            text="Enterprise Presentation Intelligence",
            font=("Segoe UI", 8),
            fg=COLORS["secondary"],
            bg=COLORS["primary"]
        ).pack(anchor="w")

        # Divider
        tk.Frame(header, bg=COLORS["secondary"], width=2).pack(
            side=tk.LEFT, fill=tk.Y, pady=10, padx=10
        )

        # Nav buttons
        nav_frame = tk.Frame(header, bg=COLORS["primary"])
        nav_frame.pack(side=tk.LEFT, fill=tk.Y)

        self.nav_buttons = {}
        nav_items = [
            ("scan", "📁  Scan Decks"),
            ("search", "🔍  Find Slides"),
            ("ai", "🤖  AI Assistant"),
            ("preview", "👁  Preview"),
        ]

        for key, label in nav_items:
            btn = tk.Button(
                nav_frame,
                text=label,
                command=lambda k=key: self._show_frame(k),
                bg=COLORS["primary"],
                fg=COLORS["white"],
                font=("Segoe UI", 10),
                relief=tk.FLAT,
                padx=18,
                pady=20,
                cursor="hand2",
                activebackground=COLORS["dark"],
                activeforeground=COLORS["secondary"]
            )
            btn.pack(side=tk.LEFT)
            self.nav_buttons[key] = btn

        # Status area
        status_frame = tk.Frame(header, bg=COLORS["primary"])
        status_frame.pack(side=tk.RIGHT, padx=20)

        self.status_dot = tk.Label(
            status_frame,
            text="●",
            font=("Segoe UI", 12),
            fg=COLORS["secondary"] if self.index else "#6B7280",
            bg=COLORS["primary"]
        )
        self.status_dot.pack(side=tk.LEFT)

        self.status_label = tk.Label(
            status_frame,
            text=self._get_index_status(),
            font=("Segoe UI", 9),
            fg=COLORS["white"],
            bg=COLORS["primary"]
        )
        self.status_label.pack(side=tk.LEFT, padx=5)

        # Yellow accent line
        tk.Frame(self, bg=COLORS["secondary"], height=3).pack(fill=tk.X)

        # Main content
        self.content_frame = tk.Frame(self, bg=COLORS["light"])
        self.content_frame.pack(fill=tk.BOTH, expand=True)

        # Create all frames
        self.frames = {}

        self.frames["scan"] = SelectionWindow(
            self.content_frame,
            on_index_built=self._on_index_built,
            colors=COLORS
        )

        self.frames["search"] = SearchWindow(
            self.content_frame,
            index=self.index,
            on_results=self._on_slides_selected,
            colors=COLORS
        )

        self.frames["ai"] = ChatWindow(
            self.content_frame,
            index=self.index,
            on_slides_found=self._on_slides_found,
            colors=COLORS
        )

        self.frames["preview"] = PreviewWindow(
            self.content_frame,
            colors=COLORS
        )

        self._show_frame("scan")

    def _show_frame(self, name):
        for frame in self.frames.values():
            frame.pack_forget()
        self.frames[name].pack(fill=tk.BOTH, expand=True)

        for btn_name, btn in self.nav_buttons.items():
            if btn_name == name:
                btn.config(
                    bg=COLORS["dark"],
                    fg=COLORS["secondary"]
                )
            else:
                btn.config(
                    bg=COLORS["primary"],
                    fg=COLORS["white"]
                )

    def _get_index_status(self):
        if self.index:
            total = sum(len(s) for s in self.index.values())
            return f"{len(self.index)} presentations  |  {total} slides indexed"
        return "No index loaded"

    def _on_index_built(self, index):
        self.index = index
        self.frames["search"].index = index
        self.frames["ai"].index = index
        self.status_label.config(text=self._get_index_status())
        self.status_dot.config(fg=COLORS["secondary"])
        messagebox.showinfo(
            "Scan Complete",
            f"Successfully indexed {len(index)} presentations!"
        )
        self._show_frame("search")

    def _on_slides_selected(self, selected_slides):
        from core.ppt_exporter import export_merged_pptx
        from tkinter import filedialog
        output_path = filedialog.asksaveasfilename(
            defaultextension=".pptx",
            filetypes=[("PowerPoint files", "*.pptx")],
            title="Save Merged Presentation"
        )
        if output_path:
            export_merged_pptx(selected_slides, output_path)
            messagebox.showinfo(
                "Export Complete",
                f"Presentation saved!\n{output_path}"
            )

    def _on_slides_found(self, slides):
        self.frames["preview"].load_slides(slides)
        self._show_frame("preview")