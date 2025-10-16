# Steganography Master Tool

A modern, user-friendly desktop application built in Python for hiding secret messages within images and audio files, featuring an advanced statistical detector for steganalysis.

---

## ✨ Features

This tool successfully implements all the core and bonus objectives for the hackathon project:

- **Dual-Mode Steganography**:
  - 🖼️ **Image Encoding**: Hide any text message within the pixels of a PNG image using the LSB (Least Significant Bit) technique.
  - 🔊 **Audio Encoding**: Hide messages within the frames of a WAV audio file.
- **Message Retrieval**:
  - Accurately decode hidden messages from both stego-images and stego-audio files.
- **Advanced Steganalysis (Bonus Feature)**:
  - 📊 **Statistical Detector**: Implements a Chi-Square statistical test to analyze an image's LSB randomness.
  - 🔍 **Comparative Analysis**: Clearly demonstrates the statistical footprint left by the encoding process by comparing an original file with its stego version.
- **Modern User Interface**:
  - Built with CustomTkinter for a sleek, professional look and feel.
  - Supports system-wide Light and Dark modes automatically.
  - Intuitive and easy to use, with clear error handling and user feedback.

---

## 🛠️ Tech Stack

- **Language**: Python
- **GUI**: CustomTkinter, Tkinter
- **Image Processing**: Pillow (PIL)
- **Audio Processing**: Python `wave` module
- **Statistical Analysis**: NumPy

---

## 🚀 Setup and Usage

To run this application on your local machine, follow these simple steps:

1.  **Clone the repository** (or download the project files).

2.  **Set up a virtual environment**:

    ```bash
    # Create a virtual environment
    python -m venv venv

    # Activate it (on Windows)
    .\venv\Scripts\activate
    ```

3.  **Install the required libraries** using the `requirements.txt` file:

    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the application**:

    ```bash
    python gui_app.py
    ```

    The main application window will launch, and you can start encoding, decoding, or detecting!
