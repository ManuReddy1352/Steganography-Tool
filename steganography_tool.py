# steganography_tool.py

# Import necessary libraries
import io
import zipfile
from PIL import Image
import wave
import numpy as np
import base64
import hashlib
from cryptography.fernet import Fernet

# --- UTILITY AND ENCRYPTION FUNCTIONS ---

def text_to_binary(text):
    """Converts a string of text to a binary string."""
    return ''.join(format(ord(char), '08b') for char in text)

def _derive_key(password: str) -> bytes:
    """Derives a secure encryption key from a password."""
    hasher = hashlib.sha256(password.encode('utf-8'))
    return base64.urlsafe_b64encode(hasher.digest())

def encrypt_data(data: bytes, password: str) -> bytes:
    """Encrypts raw bytes using the derived key."""
    key = _derive_key(password)
    f = Fernet(key)
    return f.encrypt(data)

def decrypt_data(encrypted_data: bytes, password: str) -> bytes:
    """Decrypts raw bytes using the derived key. Returns raw bytes."""
    key = _derive_key(password)
    f = Fernet(key)
    try:
        return f.decrypt(encrypted_data)
    except Exception:
        return b"Error: Decryption failed. Incorrect password or corrupted data."

# --- MULTI-FILE (ARCHIVE) STEGANOGRAPHY ---

def encode_archive(cover_path, secret_file_paths: list, password):
    """Creates an in-memory ZIP archive of multiple files and hides it in a cover file (image or audio)."""
    try:
        in_memory_zip = io.BytesIO()
        with zipfile.ZipFile(in_memory_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
            for file_path in secret_file_paths:
                zf.write(file_path, arcname=file_path.split('/')[-1])
        
        encrypted_data = encrypt_data(in_memory_zip.getvalue(), password)
        binary_message = ''.join(format(byte, '08b') for byte in encrypted_data) + text_to_binary("$$END$$")

        if cover_path.lower().endswith('.png'):
            img = Image.open(cover_path, 'r')
            width, height = img.size
            if len(binary_message) > width * height * 3: return "Error: The selected files are too large for this image."
            img = img.convert("RGB")
            data_index = 0
            pixels = img.load()
            for y in range(height):
                for x in range(width):
                    r, g, b = pixels[x, y]
                    if data_index < len(binary_message): r = (r & 254) | int(binary_message[data_index]); data_index += 1
                    if data_index < len(binary_message): g = (g & 254) | int(binary_message[data_index]); data_index += 1
                    if data_index < len(binary_message): b = (b & 254) | int(binary_message[data_index]); data_index += 1
                    pixels[x, y] = (r, g, b)
                    if data_index >= len(binary_message): break
                if data_index >= len(binary_message): break
            new_name = "vault_" + cover_path.split('/')[-1].split('.')[0] + ".png"
            img.save(new_name, 'png'); return new_name
        
        elif cover_path.lower().endswith('.wav'):
            with wave.open(cover_path, mode='rb') as song:
                frame_bytes = bytearray(list(song.readframes(song.getnframes())))
                params = song.getparams()
            if len(binary_message) > len(frame_bytes):
                return "Error: The selected files are too large for this audio file."
            data_index = 0
            for i in range(len(frame_bytes)):
                if data_index < len(binary_message):
                    frame_bytes[i] = (frame_bytes[i] & 254) | int(binary_message[data_index]); data_index += 1
                else: break
            new_name = "vault_" + cover_path.split('/')[-1]
            with wave.open(new_name, 'wb') as new_song:
                new_song.setparams(params); new_song.writeframes(bytes(frame_bytes))
            return new_name
        else:
            return "Error: Unsupported cover file type."
    except Exception as e: return f"An error occurred: {e}"

def decode_archive(stego_path, password):
    """Extracts and unzips multiple hidden files from a cover file (image or audio)."""
    try:
        binary_data = ""
        delimiter_binary = text_to_binary("$$END$$")

        if stego_path.lower().endswith('.png'):
            img = Image.open(stego_path, 'r').convert("RGB")
            width, height = img.size
            pixels = img.load()
            for y in range(height):
                for x in range(width):
                    r, g, b = pixels[x, y]
                    binary_data += str(r & 1) + str(g & 1) + str(b & 1)
                    if delimiter_binary in binary_data: break
                if delimiter_binary in binary_data: break
        
        elif stego_path.lower().endswith('.wav'):
            with wave.open(stego_path, mode='rb') as song:
                frame_bytes = bytearray(list(song.readframes(song.getnframes())))
            binary_data = "".join([str(byte & 1) for byte in frame_bytes])
        else:
            return "Error: Unsupported stego file type."
        
        if delimiter_binary not in binary_data: return "Error: Could not find hidden data delimiter."

        final_binary = binary_data.split(delimiter_binary)[0]
        encrypted_bytes = bytearray(int(final_binary[i:i+8], 2) for i in range(0, len(final_binary), 8))
        decrypted_data = decrypt_data(bytes(encrypted_bytes), password)
        if b"Error:" in decrypted_data: return decrypted_data.decode('utf-8')
        
        in_memory_zip = io.BytesIO(decrypted_data)
        extracted_files = []
        with zipfile.ZipFile(in_memory_zip, 'r') as zf:
            for filename in zf.namelist():
                zf.extract(filename, path="decoded_files/")
                extracted_files.append(filename)
        
        if not extracted_files: return "Error: The archive was empty or corrupted."
        return f"Successfully extracted {len(extracted_files)} files to the 'decoded_files' folder:\n- " + "\n- ".join(extracted_files)
    except Exception: return "Error: Failed to decode. Data may be corrupted."

# --- VISUAL (IMAGE-IN-IMAGE) STEGANOGRAPHY ---

def encode_image_in_image(cover_image_path, secret_image_path):
    """Hides a secret image within a cover image using a 4-bit MSB technique."""
    try:
        cover_img = Image.open(cover_image_path).convert("RGB")
        secret_img = Image.open(secret_image_path).convert("RGB")
        if cover_img.size != secret_img.size: secret_img = secret_img.resize(cover_img.size)
        
        stego_img = Image.new("RGB", cover_img.size)
        cover_pixels = cover_img.load()
        secret_pixels = secret_img.load()
        stego_pixels = stego_img.load()

        for y in range(cover_img.height):
            for x in range(cover_img.width):
                r1, g1, b1 = cover_pixels[x, y]
                r2, g2, b2 = secret_pixels[x, y]
                r_new = (r1 & 0xF0) | (r2 >> 4)
                g_new = (g1 & 0xF0) | (g2 >> 4)
                b_new = (b1 & 0xF0) | (b2 >> 4)
                stego_pixels[x, y] = (r_new, g_new, b_new)

        new_image_name = "visual_stego_" + cover_image_path.split('/')[-1].split('.')[0] + ".png"
        stego_img.save(new_image_name, 'png'); return new_image_name
    except Exception as e: return f"An error occurred: {e}"

def decode_image_from_image(stego_image_path):
    """Extracts a hidden secret image from a stego-image."""
    try:
        stego_img = Image.open(stego_image_path).convert("RGB")
        recovered_img = Image.new("RGB", stego_img.size)
        stego_pixels = stego_img.load()
        recovered_pixels = recovered_img.load()

        for y in range(stego_img.height):
            for x in range(stego_img.width):
                r, g, b = stego_pixels[x, y]
                r_new = (r & 0x0F) << 4
                g_new = (g & 0x0F) << 4
                b_new = (b & 0x0F) << 4
                recovered_pixels[x, y] = (r_new, g_new, b_new)
        
        recovered_image_name = "recovered_" + stego_image_path.split('/')[-1]
        recovered_img.save(recovered_image_name, 'png'); return f"Secret image recovered as {recovered_image_name}"
    except Exception as e: return f"An error occurred during decoding: {e}"

# --- STEGANALYSIS (DETECTION) FUNCTIONS ---

def detect_steganography(image_path):
    """Analyzes an image for LSB steganography and returns a result string."""
    try:
        chi_square_stat = _calculate_chi_square(image_path)
        if chi_square_stat is None: return f"Error: The image file '{image_path}' was not found."
        result_str = f"--- Analysis of '{image_path.split('/')[-1]}' ---\n\n"
        result_str += f"Chi-Square Statistic: {chi_square_stat:.4f}\n"
        critical_value = 3.841
        if chi_square_stat > critical_value: result_str += "\nConclusion: LSBs appear non-random. LSB steganography is LIKELY present."
        else: result_str += "\nConclusion: LSBs appear random. LSB steganography is NOT detected."
        return result_str
    except Exception as e: return f"An error occurred during analysis: {str(e)}"

def _calculate_chi_square(image_path):
    """Helper function to calculate the Chi-Square statistic for an image."""
    try:
        img = Image.open(image_path, 'r').convert("RGB")
        blue_channel = [img.getpixel((x, y))[2] for y in range(img.height) for x in range(img.width)]
        lsbs = [val & 1 for val in blue_channel]
        observed_freq = np.bincount(lsbs);
        if len(observed_freq) != 2: return 0
        total_pixels = len(lsbs);
        expected_freq = [total_pixels / 2, total_pixels / 2]
        return np.sum((observed_freq - expected_freq)**2 / expected_freq)
    except Exception: return 0