import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
from core.thumbnailer import generate_thumbnail, get_thumbnail_path
from core.ppt_exporter import export_merged_pptx


class PreviewWindow(tk.Frame):
    def __init__(self, parent, colors):
        super().__init__(parent, bg=colors["light"])
        self.slides = []
        self.thumbnails = []
        self.colors = colors
        self.selected_slides = set()
        self.slide_vars = []
        self._build_ui()

    def _build_ui(self):
        # Page header
        header = tk.Frame(self, bg=self.colors["white"], pady=20)
        header.pack(fill=tk.X, padx=30, pady=(30, 0))

        tk.Label(
            header,
            text="Slide Preview",
            font=("Segoe UI", 22, "bold"),
            fg=self.colors["primary"],
            bg=self.colors["white"]
        ).pack(anchor="w", padx=20)

        tk.Label(
            header,
            text="Select slides to export as a new presentation",
            font=("Segoe UI", 10),
            fg=self.colors["text_muted"],
            bg=self.colors["white"]
        ).pack(anchor="w", padx=20, pady=(5, 15))

        tk.Frame(header, bg=self.colors["primary"], height=3).pack(
            fill=tk.X, padx=20
        )

        # Bottom buttons always visible
        btn_frame = tk.Frame(self, bg=self.colors["light"])
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=30, pady=15)

        tk.Button(
            btn_frame,
            text="✔   Select All",
            command=self._select_all,
            bg=self.colors["primary"],
            fg=self.colors["white"],
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            btn_frame,
            text="✘   Deselect All",
            command=self._deselect_all,
            bg=self.colors["text_muted"],
            fg=self.colors["white"],
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            btn_frame,
            text="⬇   Export Selected as PPT",
            command=self._export_selected,
            bg=self.colors["accent"],
            fg=self.colors["white"],
            font=("Segoe UI", 11, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.LEFT)

        self.selection_label = tk.Label(
            btn_frame,
            text="0 slides selected",
            font=("Segoe UI", 10),
            fg=self.colors["text_muted"],
            bg=self.colors["light"]
        )
        self.selection_label.pack(side=tk.RIGHT, padx=20)

        # Count label
        self.count_label = tk.Label(
            self,
            text="No slides loaded",
            font=("Segoe UI", 10),
            fg=self.colors["text_muted"],
            bg=self.colors["light"]
        )
        self.count_label.pack(anchor="w", padx=50, pady=10)

        # Scrollable area
        canvas_frame = tk.Frame(self, bg=self.colors["light"])
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=30)

        self.canvas = tk.Canvas(
            canvas_frame,
            bg=self.colors["light"],
            relief=tk.FLAT,
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            canvas_frame,
            orient="vertical",
            command=self.canvas.yview
        )
        self.scrollable_frame = tk.Frame(
            self.canvas,
            bg=self.colors["light"]
        )

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def load_slides(self, slides):
        self.slides = slides
        self.thumbnails = []
        self.slide_vars = []
        self.selected_slides = set()

        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        self.count_label.config(
            text=f"Showing {len(slides)} matched slide(s) — check boxes to select for export",
            fg=self.colors["primary"]
        )

        for i, slide in enumerate(slides):
            self._create_slide_card(i, slide)

        self._update_selection_label()

    def _create_slide_card(self, index, slide):
        card = tk.Frame(
            self.scrollable_frame,
            bg=self.colors["white"],
            relief=tk.FLAT,
            bd=1
        )
        card.pack(fill=tk.X, padx=5, pady=8)

        # Left accent
        tk.Frame(card, bg=self.colors["primary"], width=5).pack(
            side=tk.LEFT, fill=tk.Y
        )

        # Checkbox
        var = tk.BooleanVar(value=False)
        self.slide_vars.append(var)

        cb = tk.Checkbutton(
            card,
            variable=var,
            command=lambda i=index: self._on_checkbox(i),
            bg=self.colors["white"],
            activebackground=self.colors["white"],
            cursor="hand2"
        )
        cb.pack(side=tk.LEFT, padx=8)

        inner = tk.Frame(card, bg=self.colors["white"])
        inner.pack(fill=tk.X, padx=5, pady=12)

        # Thumbnail — bigger size for better visibility
        thumb_frame = tk.Frame(
            inner,
            bg=self.colors["light"],
            width=300,
            height=169
        )
        thumb_frame.pack(side=tk.LEFT, padx=(0, 15))
        thumb_frame.pack_propagate(False)

        file_path = slide.get("file_path", "")
        slide_number = slide.get("slide_number", 1)

        # Generate thumbnail in background thread
        thumb_path = get_thumbnail_path(file_path, slide_number)
        if not thumb_path:
            thumb_path = generate_thumbnail(file_path, slide_number)

        if thumb_path:
            try:
                img = Image.open(thumb_path)
                img = img.resize((300, 169), Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.thumbnails.append(photo)
                thumb_label = tk.Label(
                    thumb_frame,
                    image=photo,
                    bg=self.colors["light"],
                    cursor="hand2"
                )
                thumb_label.pack(expand=True)
                thumb_label.bind(
                    "<Button-1>",
                    lambda e, p=thumb_path: self._show_fullscreen(p)
                )
            except Exception as e:
                tk.Label(
                    thumb_frame,
                    text="No Preview",
                    fg=self.colors["text_muted"],
                    bg=self.colors["light"],
                    font=("Segoe UI", 9)
                ).pack(expand=True)
        else:
            tk.Label(
                thumb_frame,
                text="No Preview",
                fg=self.colors["text_muted"],
                bg=self.colors["light"],
                font=("Segoe UI", 9)
            ).pack(expand=True)

        # Right content
        right = tk.Frame(inner, bg=self.colors["white"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        file_name = file_path.split("\\")[-1]

        tk.Label(
            right,
            text=f"{file_name}   —   Slide {slide_number}",
            font=("Segoe UI", 11, "bold"),
            fg=self.colors["primary"],
            bg=self.colors["white"]
        ).pack(anchor="w")

        tk.Frame(right, bg=self.colors["border"], height=1).pack(
            fill=tk.X, pady=6
        )

        text_preview = slide.get("text", "")[:300]
        if len(slide.get("text", "")) > 300:
            text_preview += "..."

        tk.Label(
            right,
            text=text_preview,
            font=("Segoe UI", 9),
            fg=self.colors["text_muted"],
            bg=self.colors["white"],
            wraplength=550,
            justify="left"
        ).pack(anchor="w")

    def _on_checkbox(self, index):
        if self.slide_vars[index].get():
            self.selected_slides.add(index)
        else:
            self.selected_slides.discard(index)
        self._update_selection_label()

    def _update_selection_label(self):
        count = len(self.selected_slides)
        self.selection_label.config(
            text=f"{count} slide(s) selected",
            fg=self.colors["primary"] if count > 0 else self.colors["text_muted"]
        )

    def _select_all(self):
        for i, var in enumerate(self.slide_vars):
            var.set(True)
            self.selected_slides.add(i)
        self._update_selection_label()

    def _deselect_all(self):
        for var in self.slide_vars:
            var.set(False)
        self.selected_slides.clear()
        self._update_selection_label()

    def _export_selected(self):
        if not self.selected_slides:
            messagebox.showwarning(
                "Warning",
                "Please select at least one slide!"
            )
            return

        selected = [
            self.slides[i] for i in sorted(self.selected_slides)
        ]

        output_path = filedialog.asksaveasfilename(
            defaultextension=".pptx",
            filetypes=[("PowerPoint files", "*.pptx")],
            title="Save Presentation"
        )

        if output_path:
            try:
                export_merged_pptx(selected, output_path)
                messagebox.showinfo(
                    "Export Complete",
                    f"{len(selected)} slides exported!\n{output_path}"
                )
            except Exception as e:
                messagebox.showerror("Error", f"Failed: {str(e)}")
    def _show_fullscreen(self, img_path):
        """Show slide in fullscreen popup."""
        popup = tk.Toplevel(self)
        popup.title("Slide Preview")
        popup.configure(bg="black")

        # Get screen dimensions
        screen_w = popup.winfo_screenwidth()
        screen_h = popup.winfo_screenheight()
        popup.geometry(f"{screen_w}x{screen_h}+0+0")

        # Load and resize image to fit screen
        img = Image.open(img_path)
        img_w, img_h = img.size
        ratio = min(screen_w / img_w, screen_h / img_h) * 0.9
        new_w = int(img_w * ratio)
        new_h = int(img_h * ratio)
        img = img.resize((new_w, new_h), Image.LANCZOS)
        photo = ImageTk.PhotoImage(img)

        # Show image
        label = tk.Label(
            popup,
            image=photo,
            bg="black",
            cursor="hand2"
        )
        label.image = photo
        label.pack(expand=True)

        # Close instruction
        tk.Label(
            popup,
            text="Click anywhere or press ESC to close",
            font=("Segoe UI", 12),
            fg="white",
            bg="black"
        ).pack(pady=10)

        # Bind close events
        label.bind("<Button-1>", lambda e: popup.destroy())
        popup.bind("<Escape>", lambda e: popup.destroy())
        popup.bind("<Button-1>", lambda e: popup.destroy())