import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
import threading
import subprocess

from core.ai_engine import find_relevant_slides, summarize_and_generate_content
from core.ppt_exporter import export_ai_generated_pptx
from core.ai_thumbnail import generate_ai_summary_image


class ChatWindow(tk.Frame):
    def __init__(self, parent, index, on_slides_found, colors):
        super().__init__(parent, bg=colors["light"])
        self.index = index
        self.on_slides_found = on_slides_found
        self.colors = colors

        self.last_matched_slides = []
        self.last_ai_content = None

        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=self.colors["white"], pady=20)
        header.pack(fill=tk.X, padx=30, pady=(30, 0))

        tk.Label(
            header,
            text="AI Assistant",
            font=("Segoe UI", 22, "bold"),
            fg=self.colors["primary"],
            bg=self.colors["white"]
        ).pack(anchor="w", padx=20)

        tk.Frame(header, bg=self.colors["secondary"], height=3).pack(
            fill=tk.X, padx=20
        )

        # Export button
        self.export_btn = tk.Button(
            self,
            text="⬇ Export AI Summary as Presentation",
            command=self._export_ppt,
            bg=self.colors["secondary"],
            fg=self.colors["dark"],
            font=("Segoe UI", 11, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2",
            state=tk.DISABLED
        )
        self.export_btn.pack(side=tk.BOTTOM, pady=15)

        # Input
        input_frame = tk.Frame(self, bg=self.colors["white"])
        input_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=30, pady=(0, 5))

        self.send_btn = tk.Button(
            input_frame,
            text="Send",
            command=self._send_message,
            bg=self.colors["primary"],
            fg=self.colors["white"],
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.send_btn.pack(side=tk.RIGHT)

        self.input_box = tk.Entry(
            input_frame,
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            bg=self.colors["light"],
            fg=self.colors["text_dark"],
            insertbackground=self.colors["primary"]
        )
        self.input_box.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=10, padx=(0, 10))
        self.input_box.insert(0, "Ask about your slides...")
        self.input_box.bind("<Return>", lambda e: self._send_message())
        self.input_box.bind("<FocusIn>", self._clear_placeholder)

        # Chat display
        chat_card = tk.Frame(self, bg=self.colors["white"])
        chat_card.pack(fill=tk.BOTH, expand=True, padx=30, pady=(20, 5))

        self.chat_display = scrolledtext.ScrolledText(
            chat_card,
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=("Segoe UI", 10),
            bg=self.colors["light"],
            relief=tk.FLAT,
            padx=15,
            pady=10
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)

        self._append_message(
            "AI Assistant",
            "Welcome! I am your AI presentation intelligence assistant. How can I help you today?",
            "ai"
        )

    def _clear_placeholder(self, event):
        if self.input_box.get() == "Ask about your slides...":
            self.input_box.delete(0, tk.END)

    def _append_message(self, sender, message, tag="message"):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"{sender}:\n")
        self.chat_display.insert(tk.END, f"{message}\n\n")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)

    def _send_message(self):
        prompt = self.input_box.get().strip()
        if not prompt or prompt == "Ask about your slides...":
            return

        if not self.index:
            messagebox.showwarning("Warning", "Please scan a folder first!")
            return

        self.input_box.delete(0, tk.END)
        self._append_message("You", prompt, "user")

        self.send_btn.config(state=tk.DISABLED)
        self.export_btn.config(state=tk.DISABLED)

        threading.Thread(
            target=self._query_ai,
            args=(prompt,),
            daemon=True
        ).start()

    def _query_ai(self, prompt):
        try:
            from core.ai_engine import is_question, answer_question

            if is_question(prompt):
                self._append_message("AI Assistant", "Looking up the answer...", "ai")
                answer = answer_question(prompt, self.index)
                self._append_message("AI Assistant", answer, "ai")
                return

            self._append_message("AI Assistant", "Searching slides...", "ai")

            relevant = find_relevant_slides(prompt, self.index)

            if not relevant:
                self._append_message("AI Assistant", "No relevant slides found.", "error")
                return

            matched_slides = []
            for item in relevant:
                fp, sn = item["file_path"], item["slide_number"]
                if fp in self.index:
                    for slide in self.index[fp]:
                        if slide["slide_number"] == sn:
                            matched_slides.append(slide)

            self.last_matched_slides = matched_slides
            self.on_slides_found(matched_slides)

            ai_content = summarize_and_generate_content(prompt, matched_slides)
            self.last_ai_content = ai_content

            self._append_message(
                "AI Assistant",
                f"Presentation ready: {ai_content.get('title')}",
                "ai"
            )

            img_path = generate_ai_summary_image(ai_content)
            subprocess.Popen(["start", img_path], shell=True)

            self.export_btn.config(state=tk.NORMAL)

        except Exception as e:
            self._append_message("AI Assistant", f"Error: {str(e)}", "error")

        finally:
            self.send_btn.config(state=tk.NORMAL)

    def _export_ppt(self):
        if not self.last_ai_content:
            messagebox.showwarning("Warning", "No content to export yet!")
            return

        output_path = filedialog.asksaveasfilename(
            defaultextension=".pptx",
            filetypes=[("PowerPoint files", "*.pptx")],
            title="Save Presentation"
        )

        if output_path:
            try:
                export_ai_generated_pptx(
                    self.last_ai_content,
                    output_path,
                    matched_slides=self.last_matched_slides
                )
                messagebox.showinfo(
                    "Export Complete",
                    f"Saved at:\n{output_path}"
                )
            except Exception as e:
                messagebox.showerror("Error", str(e))