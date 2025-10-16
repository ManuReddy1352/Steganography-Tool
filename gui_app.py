import customtkinter
from tkinter import filedialog, messagebox
import steganography_tool as st

# --- App Themes and Settings ---
customtkinter.set_appearance_mode("System")
customtkinter.set_default_color_theme("blue")

class SteganographyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Steganography Tool")
        self.root.geometry("600x400")

        self.main_frame = customtkinter.CTkFrame(root)
        self.main_frame.pack(pady=20, padx=60, fill="both", expand=True)

        self.label = customtkinter.CTkLabel(self.main_frame, text="Select an Operation", font=("Roboto", 24))
        self.label.pack(pady=20)

        self.encode_button = customtkinter.CTkButton(self.main_frame, text="Encode Message", command=self.open_encode_window, height=40)
        self.encode_button.pack(pady=10, padx=20, fill="x")

        self.decode_button = customtkinter.CTkButton(self.main_frame, text="Decode Message", command=self.open_decode_window, height=40)
        self.decode_button.pack(pady=10, padx=20, fill="x")

        self.detect_button = customtkinter.CTkButton(self.main_frame, text="Detect Steganography", command=self.detect_steganography_in_file, height=40)
        self.detect_button.pack(pady=10, padx=20, fill="x")

    def open_encode_window(self):
        encode_win = customtkinter.CTkToplevel(self.root)
        encode_win.title("Encode a Message")
        encode_win.geometry("450x400")
        encode_win.transient(self.root) # Keep this window on top of the main one

        frame = customtkinter.CTkFrame(encode_win)
        frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        customtkinter.CTkLabel(frame, text="Enter secret message:").pack(pady=5)
        text_entry = customtkinter.CTkTextbox(frame, height=100, width=350)
        text_entry.pack(pady=5)

        status_label = customtkinter.CTkLabel(frame, text="", text_color="gray")
        status_label.pack(pady=(10, 0))

        def perform_encode():
            message = text_entry.get("1.0", "end-1c").strip()
            if not message:
                messagebox.showerror("Error", "Please enter a message to hide.", parent=encode_win)
                return

            filepath = filedialog.askopenfilename(
                title="Select a cover file (PNG or WAV)",
                filetypes=[("PNG Images", "*.png"), ("WAV Audio", "*.wav")]
            )
            if not filepath: return

            try:
                # Provide visual feedback that the app is working
                encode_button.configure(state="disabled", text="Encoding...")
                status_label.configure(text="Processing, please wait...")
                self.root.update_idletasks() # Force GUI update

                result = ""
                if filepath.lower().endswith('.png'):
                    result = st.encode_image(filepath, message)
                elif filepath.lower().endswith('.wav'):
                    result = st.encode_audio(filepath, message)
                
                # Check if the backend returned an error string
                if "Error" in result:
                    raise Exception(result)

                messagebox.showinfo("Success", f"Message hidden successfully!\nSaved as: {result}", parent=encode_win)
                encode_win.destroy()

            except Exception as e:
                status_label.configure(text="An error occurred.", text_color="red")
                messagebox.showerror("Encoding Failed", str(e), parent=encode_win)
            finally:
                # Ensure the button and window are restored even if an error occurs
                if encode_win.winfo_exists():
                    encode_button.configure(state="normal", text="Select File & Encode")

        encode_button = customtkinter.CTkButton(frame, text="Select File & Encode", command=perform_encode)
        encode_button.pack(pady=20, ipadx=10)

    def open_decode_window(self):
        filepath = filedialog.askopenfilename(
            title="Select a stego file to decode",
            filetypes=[("PNG Images", "*.png"), ("WAV Audio", "*.wav")]
        )
        if not filepath: return

        try:
            message = ""
            if filepath.lower().endswith('.png'):
                message = st.decode_image(filepath)
            elif filepath.lower().endswith('.wav'):
                message = st.decode_audio(filepath)
            else:
                raise ValueError("Unsupported file type.")

            # Check for error messages from the backend
            if "Error" in message:
                raise Exception(message)
            
            # Create a result window only on success
            result_win = customtkinter.CTkToplevel(self.root)
            result_win.title("Decoded Message")
            result_win.geometry("400x300")
            result_win.transient(self.root)

            frame = customtkinter.CTkFrame(result_win)
            frame.pack(pady=20, padx=20, fill="both", expand=True)
            customtkinter.CTkLabel(frame, text="Hidden Message:", font=("Roboto", 16)).pack(pady=10)
            customtkinter.CTkLabel(frame, text=message, wraplength=300, font=("Courier", 13)).pack(pady=10)

        except Exception as e:
            messagebox.showerror("Decoding Failed", str(e))

    def detect_steganography_in_file(self):
         filepath = filedialog.askopenfilename(
            title="Select an image to analyze",
            filetypes=[("PNG Images", "*.png")]
         )
         if not filepath: return
         
         # Get the result string from our updated backend function
         analysis_result = st.detect_steganography(filepath)
         
         # Display the result in a proper GUI window
         result_win = customtkinter.CTkToplevel(self.root)
         result_win.title("Steganalysis Report")
         result_win.geometry("450x250")
         result_win.transient(self.root)
         
         frame = customtkinter.CTkFrame(result_win)
         frame.pack(pady=20, padx=20, fill="both", expand=True)
         customtkinter.CTkLabel(frame, text="Analysis Report", font=("Roboto", 16)).pack(pady=10)
         customtkinter.CTkLabel(frame, text=analysis_result, wraplength=400, justify="left").pack(pady=10)

if __name__ == '__main__':
    main_root = customtkinter.CTk()
    app = SteganographyApp(main_root)
    main_root.mainloop()