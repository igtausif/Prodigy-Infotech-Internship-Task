
import argparse
import os
import sys

from PIL import Image

#Core pixel-manipulation logic (shared by both GUI and CLI)

def xor_encrypt_decrypt(image: Image.Image, key: int) -> Image.Image:
    """
    XOR every RGB pixel value with key. Because (A XOR K) XOR K == A,
    this single function handles both encryption and decryption.
    """
    key = key % 256
    img = image.convert("RGB")
    pixels = img.load()
    width, height = img.size

    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            pixels[x, y] = (r ^ key, g ^ key, b ^ key)

    return img


def swap_channels(image: Image.Image) -> Image.Image:
    """
    Swap the Red and Blue channels of every pixel. Applying this twice
    returns the original image, so it works for both encrypt & decrypt.
    """
    img = image.convert("RGB")
    r, g, b = img.split()
    return Image.merge("RGB", (b, g, r))


#Command-line interface


def run_cli(args):
    if not os.path.isfile(args.input):
        print(f"Error: input file '{args.input}' not found.")
        sys.exit(1)

    image = Image.open(args.input)

    if args.mode == "xor":
        if args.key is None:
            print("Error: --key is required for xor mode (0-255).")
            sys.exit(1)
        result = xor_encrypt_decrypt(image, args.key)
    else:
        result = swap_channels(image)

    result.save(args.output)
    print(f"Done. Saved result to '{args.output}' using mode='{args.mode}'.")

#GUI (Tkinter)


def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from PIL import ImageTk

    class ImageEncryptionApp:
        PREVIEW_SIZE = (320, 320)

        def _init_(self, root):
            self.root = root
            self.root.title("Pixel Manipulation Image Encryption Tool")
            self.root.geometry("760x560")
            self.root.configure(bg="#1b2340")
            self.root.resizable(False, False)

            self.original_image = None   # PIL Image, unmodified
            self.working_image = None    # PIL Image, current (possibly encrypted) state
            self.file_path = None

            self._build_ui()

        # ---- UI construction -------------------------------------------------
        def _build_ui(self):
            title = tk.Label(
                self.root, text="Image Encryption \u2014 Pixel Manipulation",
                font=("Segoe UI", 18, "bold"), fg="white", bg="#1b2340"
            )
            title.pack(pady=(15, 5))

            subtitle = tk.Label(
                self.root,
                text="Load an image, choose a technique, then Encrypt / Decrypt.",
                font=("Segoe UI", 10), fg="#9fb3ff", bg="#1b2340"
            )
            subtitle.pack(pady=(0, 15))

            # --- Preview frame ---
            preview_frame = tk.Frame(self.root, bg="#1b2340")
            preview_frame.pack()

            self.canvas = tk.Label(
                preview_frame, text="No image loaded", width=45, height=17,
                bg="#2a3466", fg="#9fb3ff", relief="flat"
            )
            self.canvas.pack(padx=20, pady=5)

            # --- Controls frame ---
            controls = tk.Frame(self.root, bg="#1b2340")
            controls.pack(pady=15)

            load_btn = tk.Button(
                controls, text="Load Image", width=14, command=self.load_image,
                bg="#3d59ff", fg="white", relief="flat", font=("Segoe UI", 10, "bold")
            )
            load_btn.grid(row=0, column=0, padx=6, pady=6)

            self.mode_var = tk.StringVar(value="xor")
            mode_frame = tk.Frame(controls, bg="#1b2340")
            mode_frame.grid(row=0, column=1, padx=10)
            tk.Radiobutton(
                mode_frame, text="XOR (key-based)", variable=self.mode_var, value="xor",
                bg="#1b2340", fg="white", selectcolor="#2a3466", font=("Segoe UI", 9)
            ).pack(anchor="w")
            tk.Radiobutton(
                mode_frame, text="Swap R <-> B channels", variable=self.mode_var, value="swap",
                bg="#1b2340", fg="white", selectcolor="#2a3466", font=("Segoe UI", 9)
            ).pack(anchor="w")

            key_frame = tk.Frame(controls, bg="#1b2340")
            key_frame.grid(row=0, column=2, padx=10)
            tk.Label(key_frame, text="Key (0-255):", bg="#1b2340", fg="white",
                     font=("Segoe UI", 9)).pack(anchor="w")
            self.key_entry = tk.Entry(key_frame, width=8)
            self.key_entry.insert(0, "123")
            self.key_entry.pack()

            action_frame = tk.Frame(self.root, bg="#1b2340")
            action_frame.pack(pady=5)

            enc_btn = tk.Button(
                action_frame, text="Encrypt / Decrypt", width=20, command=self.process_image,
                bg="#ff9f43", fg="#1b2340", relief="flat", font=("Segoe UI", 10, "bold")
            )
            enc_btn.grid(row=0, column=0, padx=6, pady=6)

            reset_btn = tk.Button(
                action_frame, text="Reset to Original", width=16, command=self.reset_image,
                bg="#3a4680", fg="white", relief="flat", font=("Segoe UI", 10)
            )
            reset_btn.grid(row=0, column=1, padx=6, pady=6)

            save_btn = tk.Button(
                action_frame, text="Save Image", width=14, command=self.save_image,
                bg="#2ecc71", fg="#1b2340", relief="flat", font=("Segoe UI", 10, "bold")
            )
            save_btn.grid(row=0, column=2, padx=6, pady=6)

            self.status_label = tk.Label(
                self.root, text="Status: waiting for image...",
                font=("Segoe UI", 9), fg="#9fb3ff", bg="#1b2340"
            )
            self.status_label.pack(pady=(10, 0))

        # ---- Actions -----------------------------------------------------
        def load_image(self):
            path = filedialog.askopenfilename(
                filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif")]
            )
            if not path:
                return
            self.file_path = path
            self.original_image = Image.open(path)
            self.working_image = self.original_image.copy()
            self._update_preview()
            self.status_label.config(text=f"Status: loaded '{os.path.basename(path)}'")

        def process_image(self):
            if self.working_image is None:
                messagebox.showwarning("No image", "Please load an image first.")
                return

            mode = self.mode_var.get()
            try:
                if mode == "xor":
                    key = int(self.key_entry.get())
                    if not (0 <= key <= 255):
                        raise ValueError
                    self.working_image = xor_encrypt_decrypt(self.working_image, key)
                else:
                    self.working_image = swap_channels(self.working_image)
            except ValueError:
                messagebox.showerror("Invalid key", "Key must be an integer between 0 and 255.")
                return

            self._update_preview()
            self.status_label.config(
                text=f"Status: applied '{mode}' operation "
                     f"(run again with the same key/mode to reverse)."
            )

        def reset_image(self):
            if self.original_image is None:
                return
            self.working_image = self.original_image.copy()
            self._update_preview()
            self.status_label.config(text="Status: reset to original image.")

        def save_image(self):
            if self.working_image is None:
                messagebox.showwarning("No image", "Nothing to save yet.")
                return
            path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG", ".png"), ("JPEG", ".jpg"), ("BMP", "*.bmp")]
            )
            if not path:
                return
            self.working_image.save(path)
            self.status_label.config(text=f"Status: saved to '{os.path.basename(path)}'")

        def _update_preview(self):
            preview = self.working_image.copy()
            preview.thumbnail(self.PREVIEW_SIZE)
            self._tk_img = ImageTk.PhotoImage(preview)
            self.canvas.config(image=self._tk_img, text="", width=self.PREVIEW_SIZE[0],
                                height=self.PREVIEW_SIZE[1])

    root = tk.Tk()
    ImageEncryptionApp(root)
    root.mainloop()


# Entry point

def main():
    parser = argparse.ArgumentParser(description="Pixel Manipulation Image Encryption Tool")
    parser.add_argument("input", nargs="?", help="Path to input image (CLI mode)")
    parser.add_argument("output", nargs="?", help="Path to output image (CLI mode)")
    parser.add_argument("--cli", action="store_true", help="Run in command-line mode instead of GUI")
    parser.add_argument("--mode", choices=["xor", "swap"], default="xor", help="Encryption technique")
    parser.add_argument("--key", type=int, help="XOR key (0-255), required for --mode xor")
    args = parser.parse_args()

    if args.cli:
        if not args.input or not args.output:
            print("CLI mode requires: --cli input.png output.png [--mode xor --key 123]")
            sys.exit(1)
        run_cli(args)
    else:
        run_gui()


if __name__ == "_main_":
    main()