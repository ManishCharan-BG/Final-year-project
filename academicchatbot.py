import tkinter as tk
from tkinter import scrolledtext, filedialog
import requests
import threading
import base64
import os
from PIL import Image, ImageTk

SUPPORTED_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


class GeminiChatbot:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ Jain Academic Chatbot")
        self.root.geometry("950x720")
        self.root.configure(bg="#0b1020")

        self.attached_image_path = None  # Stores path of attached image

        # Header
        header = tk.Frame(root, bg="#0b1020")
        header.pack(fill="x", pady=10)

        tk.Label(
            header,
            text="✨ Jain Academic Chatbot",
            font=("Segoe UI", 24, "bold"),
            fg="white",
            bg="#0b1020"
        ).pack()

        tk.Label(
            header,
            text=f"Model: {MODEL}",
            font=("Segoe UI", 10),
            fg="#94a3b8",
            bg="#0b1020"
        ).pack()

        # Chat Area
        self.chat = scrolledtext.ScrolledText(
            root,
            wrap=tk.WORD,
            font=("Segoe UI", 11),
            bg="#111827",
            fg="white",
            insertbackground="white",
            relief="flat",
            padx=15,
            pady=15
        )
        self.chat.pack(fill="both", expand=True, padx=20, pady=15)
        self.chat.tag_config("you", foreground="#93c5fd")
        self.chat.tag_config("bot", foreground="#86efac")
        self.chat.tag_config("info", foreground="#94a3b8", font=("Segoe UI", 9, "italic"))
        self.chat.config(state="normal")
        self.chat.insert(tk.END, "Bot: Hello! I am your Jain Academic chatbot. Ask me anything — you can also attach an image!\n\n", "bot")
        self.chat.config(state="disabled")

        # Image preview label (shown above input bar when image is attached)
        self.preview_frame = tk.Frame(root, bg="#0b1020")
        self.preview_frame.pack(fill="x", padx=20)

        self.preview_label = tk.Label(self.preview_frame, bg="#0b1020")
        self.preview_label.pack(side="left")

        self.preview_name_label = tk.Label(
            self.preview_frame,
            text="",
            font=("Segoe UI", 9),
            fg="#94a3b8",
            bg="#0b1020"
        )
        self.preview_name_label.pack(side="left", padx=5)

        self.clear_img_btn = tk.Button(
            self.preview_frame,
            text="✕",
            font=("Segoe UI", 9, "bold"),
            bg="#ef4444",
            fg="white",
            relief="flat",
            padx=5,
            pady=2,
            command=self.clear_image
        )
        # Don't pack yet — shown only when image is attached

        # Bottom Input Bar
        bottom = tk.Frame(root, bg="#0b1020")
        bottom.pack(fill="x", padx=20, pady=15)

        self.attach_btn = tk.Button(
            bottom,
            text="📎",
            font=("Segoe UI", 14),
            bg="#1e293b",
            fg="white",
            activebackground="#334155",
            relief="flat",
            padx=10,
            pady=8,
            command=self.attach_image
        )
        self.attach_btn.pack(side="left", padx=(0, 8))

        self.entry = tk.Entry(
            bottom,
            font=("Segoe UI", 12),
            bg="#1e293b",
            fg="white",
            insertbackground="white",
            relief="flat"
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=12, padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self.send_message())

        self.send_btn = tk.Button(
            bottom,
            text="Send ➤",
            font=("Segoe UI", 11, "bold"),
            bg="#6366f1",
            fg="white",
            activebackground="#4f46e5",
            activeforeground="white",
            relief="flat",
            padx=18,
            pady=10,
            command=self.send_message
        )
        self.send_btn.pack(side="right")

    # ──────────────────────────────────────────
    # Image Attach / Clear
    # ──────────────────────────────────────────

    def attach_image(self):
        path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.webp *.gif"), ("All files", "*.*")]
        )
        if not path:
            return

        ext = os.path.splitext(path)[1].lower()
        if ext not in SUPPORTED_TYPES:
            self.append_chat("info", f"⚠ Unsupported file type: {ext}. Use jpg, png, webp, or gif.\n")
            return

        self.attached_image_path = path

        # Show thumbnail preview
        img = Image.open(path)
        img.thumbnail((60, 60))
        self.tk_preview = ImageTk.PhotoImage(img)
        self.preview_label.config(image=self.tk_preview)
        self.preview_name_label.config(text=os.path.basename(path))
        self.clear_img_btn.pack(side="left")

    def clear_image(self):
        self.attached_image_path = None
        self.preview_label.config(image="")
        self.preview_name_label.config(text="")
        self.clear_img_btn.pack_forget()

    # ──────────────────────────────────────────
    # Chat Display
    # ──────────────────────────────────────────

    def append_chat(self, role, message, image_path=None):
        self.chat.config(state="normal")

        if role == "you":
            self.chat.insert(tk.END, "You: ", "you")
            self.chat.insert(tk.END, message + "\n", "you")
            if image_path:
                try:
                    img = Image.open(image_path)
                    img.thumbnail((200, 200))
                    tk_img = ImageTk.PhotoImage(img)
                    # Keep reference to avoid GC
                    if not hasattr(self, "_chat_images"):
                        self._chat_images = []
                    self._chat_images.append(tk_img)
                    self.chat.image_create(tk.END, image=tk_img)
                    self.chat.insert(tk.END, "\n")
                except Exception:
                    pass
        elif role == "bot":
            self.chat.insert(tk.END, "Bot: ", "bot")
            self.chat.insert(tk.END, message + "\n", "bot")
        else:
            self.chat.insert(tk.END, message + "\n", "info")

        self.chat.insert(tk.END, "\n")
        self.chat.config(state="disabled")
        self.chat.yview(tk.END)

    # ──────────────────────────────────────────
    # Send
    # ──────────────────────────────────────────

    def send_message(self):
        prompt = self.entry.get().strip()
        image_path = self.attached_image_path

        if not prompt and not image_path:
            return

        display_text = prompt if prompt else "(image only)"
        self.entry.delete(0, tk.END)
        self.append_chat("you", display_text, image_path=image_path)

        if image_path:
            self.clear_image()

        self.send_btn.config(state="disabled", text="...")
        threading.Thread(
            target=self.get_gemini_response,
            args=(prompt, image_path),
            daemon=True
        ).start()

    # ──────────────────────────────────────────
    # Gemini API Call
    # ──────────────────────────────────────────

    def get_gemini_response(self, prompt, image_path=None):
        self.append_chat("bot", "Thinking...")

        try:
            parts = []

            # Add image first if present
            if image_path:
                ext = os.path.splitext(image_path)[1].lower()
                mime = SUPPORTED_TYPES.get(ext, "image/jpeg")
                with open(image_path, "rb") as f:
                    img_data = base64.b64encode(f.read()).decode("utf-8")
                parts.append({
                    "inline_data": {
                        "mime_type": mime,
                        "data": img_data
                    }
                })

            # Add text prompt
            if prompt:
                parts.append({"text": prompt})
            elif image_path:
                parts.append({"text": "Describe this image in detail."})

            response = requests.post(
                API_URL,
                headers={"Content-Type": "application/json"},
                json={"contents": [{"parts": parts}]}
            )

            data = response.json()

            if "candidates" in data:
                reply = data["candidates"][0]["content"]["parts"][0]["text"]
            elif "error" in data:
                reply = "Error: " + data["error"].get("message", "Unknown error")
            else:
                reply = "No response received."

        except Exception as e:
            reply = f"Request failed: {e}"

        # Remove "Thinking..."
        self.chat.config(state="normal")
        content = self.chat.get("1.0", tk.END).replace("Bot: Thinking...\n\n\n", "")
        self.chat.delete("1.0", tk.END)
        self.chat.insert(tk.END, content)
        self.chat.config(state="disabled")

        self.append_chat("bot", reply)
        self.send_btn.config(state="normal", text="Send ➤")


if __name__ == "__main__":
    root = tk.Tk()
    app = GeminiChatbot(root)
    root.mainloop()
