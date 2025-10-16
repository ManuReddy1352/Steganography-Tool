import customtkinter
from tkinter import filedialog, messagebox
import steganography_tool as st
import threading

# --- App Themes and Settings ---
customtkinter.set_appearance_mode("Dark") # Options: "System", "Dark", "Light"
customtkinter.set_default_color_theme("green")  # Options: "blue", "green", "dark-blue"

class SteganographyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Steganography Master Tool")
        self.root.geometry("850x600") # Made the window larger for the new layout

        # --- Main Layout: Sidebar + Content Frame ---
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        # -- Sidebar Frame --
        self.sidebar_frame = customtkinter.CTkFrame(self.root, width=180, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nswe")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        self.logo_label = customtkinter.CTkLabel(self.sidebar_frame, text="StegoMaster", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Navigation Buttons with Icons (simple text icons)
        self.vault_button = customtkinter.CTkButton(self.sidebar_frame, text="🗄️ File Vault", command=lambda: self.show_frame("vault"), corner_radius=0, height=40, border_spacing=10, fg_color="transparent", text_color=("gray10", "gray90"), anchor="w")
        self.vault_button.grid(row=1, column=0, sticky="ew", padx=5)

        self.visual_button = customtkinter.CTkButton(self.sidebar_frame, text="🖼️ Image-in-Image", command=lambda: self.show_frame("visual"), corner_radius=0, height=40, border_spacing=10, fg_color="transparent", text_color=("gray10", "gray90"), anchor="w")
        self.visual_button.grid(row=2, column=0, sticky="ew", padx=5)

        self.detect_button = customtkinter.CTkButton(self.sidebar_frame, text="🔍 Detect LSB", command=lambda: self.show_frame("detect"), corner_radius=0, height=40, border_spacing=10, fg_color="transparent", text_color=("gray10", "gray90"), anchor="w")
        self.detect_button.grid(row=3, column=0, sticky="ew", padx=5)
        
        # -- Content Frames --
        self.vault_frame = customtkinter.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        self.visual_frame = customtkinter.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        self.detect_frame = customtkinter.CTkFrame(self.root, corner_radius=0, fg_color="transparent")

        # Populate each content frame
        self.setup_vault_frame()
        self.setup_visual_frame()
        self.setup_detect_frame()

        # Show the initial frame
        self.show_frame("vault")

    def show_frame(self, frame_name):
        # Hide all frames
        self.vault_frame.grid_forget()
        self.visual_frame.grid_forget()
        self.detect_frame.grid_forget()
        
        # Reset button colors
        self.vault_button.configure(fg_color="transparent")
        self.visual_button.configure(fg_color="transparent")
        self.detect_button.configure(fg_color="transparent")

        # Show the selected frame and highlight the corresponding button
        if frame_name == "vault":
            self.vault_frame.grid(row=0, column=1, sticky="nswe", padx=20, pady=20)
            self.vault_button.configure(fg_color=("gray75", "gray25"))
        elif frame_name == "visual":
            self.visual_frame.grid(row=0, column=1, sticky="nswe", padx=20, pady=20)
            self.visual_button.configure(fg_color=("gray75", "gray25"))
        elif frame_name == "detect":
            self.detect_frame.grid(row=0, column=1, sticky="nswe", padx=20, pady=20)
            self.detect_button.configure(fg_color=("gray75", "gray25"))

    def setup_vault_frame(self):
        # This is your previous setup_vault_tab code, now placed in a frame
        frame = self.vault_frame
        frame.grid_columnconfigure(0, weight=1)
        
        customtkinter.CTkLabel(frame, text="File Vault: Hide/Extract Multiple Files", font=("Roboto", 24, "bold")).grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        # ... (The rest of your setup_vault_tab code logic goes here, adapted for grid layout)
        # For brevity, I am pasting the adapted code. It's the same logic.
        self.cover_path = ""
        self.secret_paths = []
        
        cover_file_label = customtkinter.CTkLabel(frame, text="1. Select a Cover File (PNG or WAV)")
        cover_file_label.grid(row=1, column=0, sticky="w", padx=10, pady=(10,0))
        customtkinter.CTkButton(frame, text="Select Cover File", command=lambda: self.select_cover_vault(cover_file_label)).grid(row=2, column=0, sticky="w", padx=10, pady=5)

        secret_files_label = customtkinter.CTkLabel(frame, text="2. Select Secret Files to Hide")
        secret_files_label.grid(row=3, column=0, sticky="w", padx=10, pady=(10,0))
        customtkinter.CTkButton(frame, text="Select Secret Files (Multiple)", command=lambda: self.select_secrets_vault(secret_files_label)).grid(row=4, column=0, sticky="w", padx=10, pady=5)

        customtkinter.CTkLabel(frame, text="3. Enter Password").grid(row=5, column=0, sticky="w", padx=10, pady=(10,0))
        password_entry = customtkinter.CTkEntry(frame, show="*", width=300)
        password_entry.grid(row=6, column=0, sticky="w", padx=10, pady=5)

        encode_button = customtkinter.CTkButton(frame, text="Create Vault & Hide Files", command=lambda: self.start_vault_encode(password_entry, encode_button), height=40)
        encode_button.grid(row=7, column=0, padx=10, pady=20, sticky="w")
        
        self.vault_progress_bar = customtkinter.CTkProgressBar(frame, mode='indeterminate')

        # --- Decode section ---
        customtkinter.CTkLabel(frame, text="Extract Files from a Vault", font=("Roboto", 18, "bold")).grid(row=8, column=0, pady=(20,0), padx=10, sticky="w")
        decode_password_entry = customtkinter.CTkEntry(frame, placeholder_text="Enter Password for Extraction", show="*", width=300)
        decode_password_entry.grid(row=9, column=0, sticky="w", padx=10, pady=10)
        decode_button = customtkinter.CTkButton(frame, text="Select Vault & Extract Files", command=lambda: self.start_vault_decode(decode_password_entry, decode_button))
        decode_button.grid(row=10, column=0, padx=10, pady=5, sticky="w")
        self.vault_decode_progress = customtkinter.CTkProgressBar(frame, mode='indeterminate')

    # Helper methods for the vault frame
    def select_cover_vault(self, label):
        self.cover_path = filedialog.askopenfilename(title="Select Cover File", filetypes=[("Media Files", "*.png *.wav")])
        if self.cover_path: label.configure(text=f"Cover File: ...{self.cover_path[-40:]}")

    def select_secrets_vault(self, label):
        self.secret_paths = filedialog.askopenfilenames(title="Select Secret Files")
        if self.secret_paths: label.configure(text=f"Secret Files: {len(self.secret_paths)} selected")

    def start_vault_encode(self, password_entry, button):
        if not all([self.cover_path, self.secret_paths, password_entry.get()]):
            messagebox.showerror("Error", "Please complete all three steps."); return
        threading.Thread(target=lambda: self.perform_vault_encode_thread(password_entry.get(), button), daemon=True).start()

    def perform_vault_encode_thread(self, password, button):
        self.vault_progress_bar.grid(row=7, column=0, padx=10, pady=(70,0), sticky="ew")
        self.vault_progress_bar.start(); button.configure(state="disabled")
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
        self.vault_decode_progress.grid(row=11, column=0, padx=10, pady=10, sticky="ew")
        self.vault_decode_progress.start(); button.configure(state="disabled")
        result = st.decode_archive(filepath, password)
        def update_ui():
            self.vault_decode_progress.stop(); self.vault_decode_progress.grid_forget()
            button.configure(state="normal")
            if "Error" in result: messagebox.showerror("Error", result)
            else: messagebox.showinfo("Success", result)
        self.root.after(100, update_ui)

    def setup_visual_frame(self):
        # This is your previous setup_visual_stego_tab code
        # For brevity, I am pasting the adapted code. It's the same logic.
        frame = self.visual_frame
        frame.grid_columnconfigure(0, weight=1)
        customtkinter.CTkLabel(frame, text="Hide an Image Inside Another Image", font=("Roboto", 24, "bold")).grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        self.cover_img_path, self.secret_img_path = "", ""
        
        cover_image_label = customtkinter.CTkLabel(frame, text="1. Select Cover Image")
        cover_image_label.grid(row=1, column=0, sticky="w", padx=10, pady=(10,0))
        customtkinter.CTkButton(frame, text="Select Cover Image", command=lambda: self.select_visual_cover(cover_image_label)).grid(row=2, column=0, sticky="w", padx=10, pady=5)

        secret_image_label = customtkinter.CTkLabel(frame, text="2. Select Secret Image")
        secret_image_label.grid(row=3, column=0, sticky="w", padx=10, pady=(10,0))
        customtkinter.CTkButton(frame, text="Select Secret Image", command=lambda: self.select_visual_secret(secret_image_label)).grid(row=4, column=0, sticky="w", padx=10, pady=5)
        
        customtkinter.CTkButton(frame, text="Hide Secret Image", command=self.start_visual_encode, height=40).grid(row=5, column=0, padx=10, pady=20, sticky="w")
        
        customtkinter.CTkLabel(frame, text="Extract a Hidden Image", font=("Roboto", 18, "bold")).grid(row=6, column=0, pady=(20,0), padx=10, sticky="w")
        customtkinter.CTkButton(frame, text="Select Stego Image & Reveal", command=self.start_visual_decode).grid(row=7, column=0, padx=10, pady=10, sticky="w")

    # Helper methods for the visual frame
    def select_visual_cover(self, label):
        self.cover_img_path = filedialog.askopenfilename(title="Select Cover Image")
        if self.cover_img_path: label.configure(text=f"Cover Image: ...{self.cover_img_path[-40:]}")
    def select_visual_secret(self, label):
        self.secret_img_path = filedialog.askopenfilename(title="Select Secret Image")
        if self.secret_img_path: label.configure(text=f"Secret Image: ...{self.secret_img_path[-40:]}")
    def start_visual_encode(self):
        if not (self.cover_img_path and self.secret_img_path): messagebox.showerror("Error", "Please select both images."); return
        result = st.encode_image_in_image(self.cover_img_path, self.secret_img_path)
        if "Error" in result: messagebox.showerror("Error", result)
        else: messagebox.showinfo("Success", f"Image hidden!\nSaved as: {result}")
    def start_visual_decode(self):
        stego_path = filedialog.askopenfilename(title="Select Stego Image")
        if not stego_path: return
        result = st.decode_image_from_image(stego_path)
        if "Error" in result: messagebox.showerror("Error", result)
        else: messagebox.showinfo("Success", result)

    def setup_detect_frame(self):
        # This is your previous setup_detect_tab code
        # For brevity, I am pasting the adapted code. It's the same logic.
        frame = self.detect_frame
        frame.grid_columnconfigure(0, weight=1)
        customtkinter.CTkLabel(frame, text="Analyze an Image for LSB Steganography", font=("Roboto", 24, "bold")).grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        def start_detection():
            filepath = filedialog.askopenfilename(title="Select an image to analyze", filetypes=[("PNG Images", "*.png")])
            if not filepath: return
            analysis_result = st.detect_steganography(filepath)
            
            result_win = customtkinter.CTkToplevel(self.root)
            result_win.title("Steganalysis Report"); result_win.geometry("450x250"); result_win.transient(self.root)
            result_frame = customtkinter.CTkFrame(result_win); result_frame.pack(pady=20, padx=20, fill="both", expand=True)
            customtkinter.CTkLabel(result_frame, text="Analysis Report", font=("Roboto", 16)).pack(pady=10)
            customtkinter.CTkLabel(result_frame, text=analysis_result, wraplength=400, justify="left").pack(pady=10)
        
        customtkinter.CTkButton(frame, text="Select Image to Analyze", command=start_detection, height=40).grid(row=1, column=0, padx=10, pady=20, sticky="w")

if __name__ == '__main__':
    main_root = customtkinter.CTk()
    app = SteganographyApp(main_root)
    main_root.mainloop()

