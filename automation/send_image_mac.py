import sys
import os
import time
import urllib.parse
import pyautogui
import pyperclip
import logging
from PIL import Image

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Add the parent directory (workspace root) to the Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir) # This should be the project root
sys.path.append(parent_dir)

# Import macOS image utilities
try:
    from utils.macos_clipboard import (
        copy_image_macos_reliable,
        verify_clipboard_image
    )
except ImportError as e:
    logging.error(f"Failed to import macOS image utilities: {e}")
    sys.exit(1)

# Log file path
log_file_path = os.path.join(parent_dir, 'data', 'sent_log.txt')

def handle_image_sending(image_path, phone_number, message_text):
    """Handle the process of sending an image on macOS."""
    if not image_path or not os.path.exists(image_path):
        logging.error(f"Image path is invalid or file does not exist: {image_path}")
        return False

    try:
        # Copy image to clipboard
        if not copy_image_macos_reliable(image_path):
            logging.error("Failed to copy image to clipboard")
            return False

        # Open WhatsApp with the contact (without message, we'll type it after image)
        encoded_message = urllib.parse.quote("")
        whatsapp_uri = f"whatsapp://send?phone={phone_number}&text={encoded_message}"
        
        # Open URI logic (simplified here, assuming 'open' command works)
        subprocess.run(['open', whatsapp_uri], check=True)

        # Wait for WhatsApp to open
        time.sleep(5.0) 

        # Paste the image (try multiple times)
        max_paste_attempts = 3
        for attempt in range(max_paste_attempts):
            try:
                # Verify clipboard
                if not verify_clipboard_image():
                    logging.warning("Image not found in clipboard immediately.")
                    # Wait a bit and try again
                    time.sleep(1)
                    if not verify_clipboard_image():
                         logging.error("Image still not in clipboard.")
                         # Continue anyway to try pasting? Or return False?
                         # Let's try pasting.

                # Focus input
                pyautogui.press('tab')
                time.sleep(0.5)

                # Paste image
                logging.info("Pasting image...")
                pyautogui.hotkey('command', 'v')
                time.sleep(3.0) 
                
                # Type message
                logging.info("Typing message...")
                pyperclip.copy(message_text)
                time.sleep(0.2)
                pyautogui.hotkey('command', 'v')
                time.sleep(0.5)
                
                # Send
                logging.info("Sending...")
                pyautogui.press('enter')
                time.sleep(2.0)
                
                return True
                
            except Exception as e:
                logging.warning(f"Send attempt {attempt + 1} failed: {e}")
                time.sleep(2.0)
                
        return False
        
    except Exception as e:
        logging.error(f"Error during image sending: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python send_image_mac.py <phone_number> <image_path> [message]")
        sys.exit(1)
        
    phone = sys.argv[1]
    img_path = sys.argv[2]
    msg = sys.argv[3] if len(sys.argv) > 3 else ""
    
    if handle_image_sending(img_path, phone, msg):
        print("Success")
        sys.exit(0)
    else:
        print("Failed")
        sys.exit(1)