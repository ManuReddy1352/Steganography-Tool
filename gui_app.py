import customtkinter
from tkinter import filedialog, messagebox
import steganography_tool as st
import threading
import os

# --- App Themes and Settings ---
# THE ONLY CHANGES ARE HERE:
customtkinter.set_appearance_mode("Dark") 
customtkinter.set_default_color_theme("dark-blue") # Changed from "green" to "dark-blue"

class SteganographyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Steganography Master Tool")
        self.root.geometry("850x600")

        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar_frame = customtkinter.CTkFrame(self.root, width=180, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nswe")
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        self.logo_label = customtkinter.CTkLabel(self.sidebar_frame, text="StegoMaster", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Navigation Buttons with added hover effect
        self.vault_button = customtkinter.CTkButton(self.sidebar_frame, text="🗄️ File Vault", command=lambda: self.show_frame("vault"), corner_radius=0, height=40, border_spacing=10, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w")
        self.vault_button.grid(row=1, column=0, sticky="ew", padx=5)

        self.visual_button = customtkinter.CTkButton(self.sidebar_frame, text="🖼️ Image-in-Image", command=lambda: self.show_frame("visual"), corner_radius=0, height=40, border_spacing=10, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w")
        self.visual_button.grid(row=2, column=0, sticky="ew", padx=5)

        self.detect_button = customtkinter.CTkButton(self.sidebar_frame, text="🔍 Detect LSB", command=lambda: self.show_frame("detect"), corner_radius=0, height=40, border_spacing=10, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w")
        self.detect_button.grid(row=3, column=0, sticky="ew", padx=5)
        
        self.about_button = customtkinter.CTkButton(self.sidebar_frame, text="ℹ️ About", command=self.show_about, corner_radius=0, height=40, border_spacing=10, fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w")
        self.about_button.grid(row=6, column=0, sticky="sew", padx=5, pady=10)

        # --- Content Frames ---
        self.vault_frame = customtkinter.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        self.visual_frame = customtkinter.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        self.detect_frame = customtkinter.CTkFrame(self.root, corner_radius=0, fg_color="transparent")

        self.setup_frames()
        self.show_frame("vault")

    def show_frame(self, frame_name):
        frames = {"vault": self.vault_frame, "visual": self.visual_frame, "detect": self.detect_frame}
        buttons = {"vault": self.vault_button, "visual": self.visual_button, "detect": self.detect_button}
        
        for name, frame in frames.items():
            frame.grid_forget()
            buttons[name].configure(fg_color="transparent")

        frames[frame_name].grid(row=0, column=1, sticky="nswe", padx=20, pady=20)
        buttons[frame_name].configure(fg_color=("gray75", "gray25"))

    def setup_frames(self):
        # --- File Vault Frame Setup ---
        frame = self.vault_frame
        frame.grid_columnconfigure((0, 1), weight=1)
        
        customtkinter.CTkLabel(frame, text="File Vault: Hide or Extract Multiple Files", font=("Roboto", 24, "bold")).grid(row=0, column=0, columnspan=2, pady=10, padx=10, sticky="w")
        
        self.cover_path, self.secret_paths = "", []
        
        encode_frame = customtkinter.CTkFrame(frame); encode_frame.grid(row=1, column=0, padx=(10, 5), pady=10, sticky="nsew"); encode_frame.grid_columnconfigure(0, weight=1)
        customtkinter.CTkLabel(encode_frame, text="Hide Files", font=("Roboto", 18)).grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        cover_file_label = customtkinter.CTkLabel(encode_frame, text="Cover File: Not selected"); cover_file_label.grid(row=1, column=0, padx=10, sticky="w")
        customtkinter.CTkButton(encode_frame, text="Select Cover (PNG/WAV)", command=lambda: self.select_cover_vault(cover_file_label)).grid(row=2, column=0, padx=10, pady=5, sticky="w")

        secret_files_label = customtkinter.CTkLabel(encode_frame, text="Secret Files: 0 selected"); secret_files_label.grid(row=3, column=0, padx=10, pady=(10,0), sticky="w")
        customtkinter.CTkButton(encode_frame, text="Select Secret Files (Multiple)", command=lambda: self.select_secrets_vault(secret_files_label)).grid(row=4, column=0, padx=10, pady=5, sticky="w")
        
        password_entry_encode = customtkinter.CTkEntry(encode_frame, placeholder_text="Enter Password", show="*", width=300); password_entry_encode.grid(row=5, column=0, padx=10, pady=10, sticky="w")
        
        encode_button = customtkinter.CTkButton(encode_frame, text="Create Vault & Hide Files", command=lambda: self.start_vault_encode(password_entry_encode, encode_button), height=40); encode_button.grid(row=6, column=0, padx=10, pady=10, sticky="w")
        self.vault_progress_bar = customtkinter.CTkProgressBar(encode_frame, mode='indeterminate')

        decode_frame = customtkinter.CTkFrame(frame); decode_frame.grid(row=1, column=1, padx=(5, 10), pady=10, sticky="nsew"); decode_frame.grid_columnconfigure(0, weight=1)
        customtkinter.CTkLabel(decode_frame, text="Extract Files", font=("Roboto", 18)).grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        password_entry_decode = customtkinter.CTkEntry(decode_frame, placeholder_text="Enter Password for Extraction", show="*", width=300); password_entry_decode.grid(row=1, column=0, padx=10, pady=10, sticky="w")
        
        decode_button = customtkinter.CTkButton(decode_frame, text="Select Vault & Extract Files", command=lambda: self.start_vault_decode(password_entry_decode, decode_button), height=40); decode_button.grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.vault_decode_progress = customtkinter.CTkProgressBar(decode_frame, mode='indeterminate')

        # --- Visual Steganography Frame Setup ---
        frame = self.visual_frame
        frame.grid_columnconfigure((0, 1), weight=1)
        customtkinter.CTkLabel(frame, text="Image-in-Image: Hide One Image Inside Another", font=("Roboto", 24, "bold")).grid(row=0, column=0, columnspan=2, pady=10, padx=10, sticky="w")
        
        self.cover_img_path, self.secret_img_path = "", ""
        
        vis_encode_frame = customtkinter.CTkFrame(frame); vis_encode_frame.grid(row=1, column=0, padx=(10, 5), pady=10, sticky="nsew"); vis_encode_frame.grid_columnconfigure(0, weight=1)
        customtkinter.CTkLabel(vis_encode_frame, text="Hide Image", font=("Roboto", 18)).grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        cover_image_label = customtkinter.CTkLabel(vis_encode_frame, text="Cover Image: Not selected"); cover_image_label.grid(row=1, column=0, sticky="w", padx=10)
        customtkinter.CTkButton(vis_encode_frame, text="Select Cover Image", command=lambda: self.select_visual_cover(cover_image_label)).grid(row=2, column=0, padx=10, pady=5, sticky="w")

        secret_image_label = customtkinter.CTkLabel(vis_encode_frame, text="Secret Image: Not selected"); secret_image_label.grid(row=3, column=0, sticky="w", padx=10, pady=(10,0))
        customtkinter.CTkButton(vis_encode_frame, text="Select Secret Image", command=lambda: self.select_visual_secret(secret_image_label)).grid(row=4, column=0, padx=10, pady=5, sticky="w")
        
        customtkinter.CTkButton(vis_encode_frame, text="Hide Secret Image", command=self.start_visual_encode, height=40).grid(row=5, column=0, padx=10, pady=20, sticky="w")

        vis_decode_frame = customtkinter.CTkFrame(frame); vis_decode_frame.grid(row=1, column=1, padx=(5, 10), pady=10, sticky="nsew"); vis_decode_frame.grid_columnconfigure(0, weight=1)
        customtkinter.CTkLabel(vis_decode_frame, text="Reveal Image", font=("Roboto", 18)).grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        customtkinter.CTkButton(vis_decode_frame, text="Select Stego Image & Reveal", command=self.start_visual_decode, height=40).grid(row=1, column=0, padx=10, pady=20, sticky="w")

        # --- Detection Frame Setup ---
        frame = self.detect_frame
        frame.grid_columnconfigure(0, weight=1)
        customtkinter.CTkLabel(frame, text="Detect LSB Steganography", font=("Roboto", 24, "bold")).grid(row=0, column=0, pady=10, padx=10, sticky="w")
        customtkinter.CTkButton(frame, text="Select Image to Analyze", command=self.start_detection, height=40).grid(row=1, column=0, padx=10, pady=20, sticky="w")

    # --- Helper and Logic Methods (Functionality is unchanged) ---
    def select_cover_vault(self, label):
        self.cover_path = filedialog.askopenfilename(title="Select Cover File", filetypes=[("Media Files", "*.png *.wav")])
        if self.cover_path: label.configure(text=f"Cover: ...{os.path.basename(self.cover_path)}")
    def select_secrets_vault(self, label):
        self.secret_paths = filedialog.askopenfilenames(title="Select Secret Files")
        if self.secret_paths: label.configure(text=f"{len(self.secret_paths)} secret file(s) selected")
    def start_vault_encode(self, password_entry, button):
        if not all([self.cover_path, self.secret_paths, password_entry.get()]):
            messagebox.showerror("Error", "Please complete all steps: select cover, secret(s), and enter password."); return
        threading.Thread(target=lambda: self.perform_vault_encode_thread(password_entry.get(), button), daemon=True).start()
    def perform_vault_encode_thread(self, password, button):
        self.vault_progress_bar.grid(row=7, column=0, padx=10, pady=(20, 10), sticky="ew"); self.vault_progress_bar.start()
        button.configure(state="disabled")
        result = st.encode_archive(self.cover_path, self.secret_paths, password)
        def update_ui():
            self.vault_progress_bar.stop(); self.vault_progress_bar.grid_forget()
            button.configure(state="normal")
            if "Error" in result: messagebox.showerror("Error", result)
            else: messagebox.showinfo("Success", f"Archive hidden!\nSaved as: {result}")
        self.root.after(100, update_ui)
    def start_vault_decode(self, password_entry, button):
        password = password_entry.get().strip()
        if not password: messagebox.showerror("Error", "Password is required."); return
        filepath = filedialog.askopenfilename(title="Select Stego Vault", filetypes=[("Media Files", "*.png *.wav")])
        if not filepath: return
        threading.Thread(target=lambda: self.perform_vault_decode_thread(filepath, password, button), daemon=True).start()
    def perform_vault_decode_thread(self, filepath, password, button):
        self.vault_decode_progress.grid(row=3, column=0, padx=10, pady=10, sticky="ew"); self.vault_decode_progress.start()
        button.configure(state="disabled")
        result = st.decode_archive(filepath, password)
        def update_ui():
            self.vault_decode_progress.stop(); self.vault_decode_progress.grid_forget()
            button.configure(state="normal")
            if "Error" in result: messagebox.showerror("Error", result)
            else: messagebox.showinfo("Success", result)
        self.root.after(100, update_ui)
    def select_visual_cover(self, label):
        self.cover_img_path = filedialog.askopenfilename(title="Select Cover Image")
        if self.cover_img_path: label.configure(text=f"Cover Image: ...{os.path.basename(self.cover_img_path)}")
    def select_visual_secret(self, label):
        self.secret_img_path = filedialog.askopenfilename(title="Select Secret Image")
        if self.secret_img_path: label.configure(text=f"Secret Image: ...{os.path.basename(self.secret_img_path)}")
    def start_visual_encode(self):
        if not (self.cover_img_path and self.secret_img_path): messagebox.showerror("Error", "Please select both images."); return
        threading.Thread(target=self._perform_visual_encode, daemon=True).start()
    def _perform_visual_encode(self):
        result = st.encode_image_in_image(self.cover_img_path, self.secret_img_path)
        def update_ui():
            if "Error" in result: messagebox.showerror("Error", result)
            else: messagebox.showinfo("Success", f"Image hidden!\nSaved as: {result}")
        self.root.after(100, update_ui)
    def start_visual_decode(self):
        stego_path = filedialog.askopenfilename(title="Select Stego Image")
        if not stego_path: return
        threading.Thread(target=lambda: self._perform_visual_decode(stego_path), daemon=True).start()
    def _perform_visual_decode(self, stego_path):
        result = st.decode_image_from_image(stego_path)
        def update_ui():
            if "Error" in result: messagebox.showerror("Error", result)
            else: messagebox.showinfo("Success", result)
        self.root.after(100, update_ui)
    def start_detection(self):
        filepath = filedialog.askopenfilename(title="Select an image to analyze", filetypes=[("PNG Images", "*.png")])
        if not filepath: return
        analysis_result = st.detect_steganography(filepath)
        messagebox.showinfo("Steganalysis Report", analysis_result)
    def show_about(self):
        messagebox.showinfo("About StegoMaster", "StegoMaster v1.0\n\nA comprehensive steganography tool created for the hackathon.\n\nFeatures:\n- Multi-File Vault (LSB)\n- Image-in-Image (Visual)\n- LSB Statistical Detection")

if __name__ == '__main__':
    main_root = customtkinter.CTk()
    app = SteganographyApp(main_root)
    main_root.mainloop()