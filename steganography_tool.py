# steganography_tool.py

# Import necessary libraries
from PIL import Image
import wave
import numpy as np

def text_to_binary(text):
    """Converts a string of text to a binary string."""
    return ''.join(format(ord(char), '08b') for char in text)

# --- IMAGE STEGANOGRAPHY FUNCTIONS ---

def encode_image(image_path, secret_message):
    """Hides a secret message within an image using LSB steganography."""
    try:
        img = Image.open(image_path, 'r')
    except FileNotFoundError:
        return f"Error: The image file '{image_path}' was not found."
    width, height = img.size
    img = img.convert("RGB")
    message_to_hide = secret_message + "$$END$$"
    binary_message = text_to_binary(message_to_hide)
    message_length = len(binary_message)
    max_bits = width * height * 3
    if message_length > max_bits:
        return "Error: The message is too large for this image's capacity."
    data_index = 0
    for y in range(height):
        for x in range(width):
            r, g, b = img.getpixel((x, y))
            if data_index < message_length:
                r = (r & 254) | int(binary_message[data_index]); data_index += 1
            if data_index < message_length:
                g = (g & 254) | int(binary_message[data_index]); data_index += 1
            if data_index < message_length:
                b = (b & 254) | int(binary_message[data_index]); data_index += 1
            img.putpixel((x, y), (r, g, b))
            if data_index >= message_length: break
        if data_index >= message_length: break
    new_image_name = "stego_" + image_path.split('/')[-1].split('.')[0] + ".png"
    img.save(new_image_name, 'png')
    return new_image_name

def decode_image(image_path):
    """Retrieves a hidden message from an image."""
    try:
        img = Image.open(image_path, 'r').convert("RGB")
    except FileNotFoundError:
        return f"Error: The image file '{image_path}' was not found."
    binary_message = ""
    delimiter_binary = text_to_binary("$$END$$")
    width, height = img.size
    for y in range(height):
        for x in range(width):
            r, g, b = img.getpixel((x, y))
            binary_message += str(r & 1)
            binary_message += str(g & 1)
            binary_message += str(b & 1)
            if delimiter_binary in binary_message:
                final_binary = binary_message.split(delimiter_binary)[0]
                message = ""
                for i in range(0, len(final_binary), 8):
                    byte = final_binary[i:i+8]
                    if len(byte) == 8:
                        message += chr(int(byte, 2))
                return message
    return "Error: Could not find a hidden message in this image."

# --- AUDIO STEGANOGRAPHY FUNCTIONS ---

def encode_audio(audio_path, secret_message):
    """Hides a secret message within a WAV audio file."""
    try:
        song = wave.open(audio_path, mode='rb')
    except FileNotFoundError:
        return f"Error: The audio file '{audio_path}' was not found."
    frame_bytes = bytearray(list(song.readframes(song.getnframes())))
    message_to_hide = secret_message + '$$END$$'
    binary_message = text_to_binary(message_to_hide)
    if len(binary_message) > len(frame_bytes):
        return "Error: Message is too large for this audio file."
    data_index = 0
    for i in range(len(frame_bytes)):
        if data_index < len(binary_message):
            frame_bytes[i] = (frame_bytes[i] & 254) | int(binary_message[data_index])
            data_index += 1
        else:
            break
    new_audio_path = "stego_" + audio_path.split('/')[-1]
    with wave.open(new_audio_path, 'wb') as new_song:
        new_song.setparams(song.getparams())
        new_song.writeframes(bytes(frame_bytes))
    song.close()
    return new_audio_path

def decode_audio(audio_path):
    """Retrieves a hidden message from a WAV audio file."""
    try:
        song = wave.open(audio_path, mode='rb')
    except FileNotFoundError:
        return f"Error: The audio file '{audio_path}' was not found."
    frame_bytes = bytearray(list(song.readframes(song.getnframes())))
    extracted_bits = [str(byte & 1) for byte in frame_bytes]
    binary_message = "".join(extracted_bits)
    delimiter_binary = text_to_binary('$$END$$')
    if delimiter_binary in binary_message:
        final_binary = binary_message.split(delimiter_binary)[0]
        message = ""
        for i in range(0, len(final_binary), 8):
            byte = final_binary[i:i+8]
            if len(byte) == 8:
                message += chr(int(byte, 2))
        return message
    return "Error: Could not find a hidden message in this audio."

# --- STEGANALYSIS (DETECTION) FUNCTIONS ---

def _calculate_chi_square(image_path):
    """Helper function to calculate the Chi-Square statistic for an image."""
    try:
        img = Image.open(image_path, 'r').convert("RGB")
    except FileNotFoundError:
        return None
    blue_channel = [img.getpixel((x, y))[2] for y in range(img.height) for x in range(img.width)]
    lsbs = [val & 1 for val in blue_channel]
    observed_freq = np.bincount(lsbs)
    if len(observed_freq) != 2:
        return 0
    total_pixels = len(lsbs)
    expected_freq = [total_pixels / 2, total_pixels / 2]
    return np.sum((observed_freq - expected_freq)**2 / expected_freq)

def detect_steganography(image_path):
    """Analyzes an image for LSB steganography and returns a result string."""
    try:
        chi_square_stat = _calculate_chi_square(image_path)
        if chi_square_stat is None:
            return f"Error: The image file '{image_path}' was not found."

        result_str = f"--- Analysis of '{image_path.split('/')[-1]}' ---\n\n"
        result_str += f"Chi-Square Statistic: {chi_square_stat:.4f}\n"
        
        critical_value = 3.841
        if chi_square_stat > critical_value:
            result_str += "\nConclusion: LSBs appear non-random. Steganography is LIKELY present."
        else:
            result_str += "\nConclusion: LSBs appear random. Steganography is NOT detected."
        
        return result_str
    except Exception as e:
        return f"An error occurred during analysis: {str(e)}"