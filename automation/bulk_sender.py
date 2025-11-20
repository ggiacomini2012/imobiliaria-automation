import sys
import os
import subprocess
import platform
import time
import urllib.parse
import pyautogui
import pyperclip
from PIL import Image

print("\n=== EXECUTANDO: automation/bulk_sender.py ===\n")

# --- Import custom modules ---
# Add the parent directory (workspace root) to the Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir) # This should be the project root
sys.path.append(parent_dir)

# Define path to the focus script
focus_script_path = os.path.join(current_dir, 'focus_whatsapp.py')
# Define path to send_image_gui script
send_image_gui_script_path = os.path.join(current_dir, 'send_image_gui.py')

# --- Log File Setup ---
# Log file is now in data directory
log_file_path = os.path.join(parent_dir, 'data', 'sent_log.txt')

def load_sent_numbers(filepath):
    """Loads sent phone numbers from the log file."""
    sent = set()
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    sent.add(line.strip())
            print(f"Loaded {len(sent)} previously sent numbers from {filepath}")
        except Exception as e:
            print(f"Warning: Could not read log file {filepath}: {e}")
    else:
        print(f"Log file {filepath} not found. Starting fresh.")
    return sent

def log_sent_number(filepath, number):
    """Appends a sent phone number to the log file."""
    try:
        with open(filepath, 'a') as f:
            f.write(number + '\n')
    except Exception as e:
        print(f"Warning: Could not write to log file {filepath}: {e}")

def handle_image_sending(image_path, phone_number, message_text):
    """Handle the process of sending an image on Windows."""
    # This function will call the separate GUI script to handle image copy/paste
    # because doing it in this background process is tricky with clipboard/GUI
    
    print(f"Delegating image sending to: {send_image_gui_script_path}")
    
    try:
        # Call the GUI script
        # We pass arguments: phone_number, image_path, message_text
        # Note: message_text might contain spaces, so we need to be careful
        
        cmd = [sys.executable, send_image_gui_script_path, phone_number, image_path, message_text]
        
        # Run it and wait for completion
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        
        print(f"GUI Script Output:\n{result.stdout}")
        if result.stderr:
            print(f"GUI Script Error:\n{result.stderr}")
            
        if result.returncode == 0:
            return True
        else:
            print(f"GUI script failed with code {result.returncode}")
            return False
            
    except Exception as e:
        print(f"Error calling GUI script: {e}")
        return False

def open_uri(uri):
    """Opens the WhatsApp URI using the appropriate OS command."""
    os_name = platform.system()
    print(f"Attempting to open URI: {uri[:100]}...")
    try:
        if os_name == 'Windows':
            os.startfile(uri)
        elif os_name == 'Darwin': # macOS
            subprocess.run(['open', uri], check=True)
        elif os_name == 'Linux':
            subprocess.run(['xdg-open', uri], check=True)
        else:
            print(f"Unsupported OS ({os_name}) for direct URI opening.")
            return False
        print("URI open command triggered.")
        return True
    except Exception as e:
        print(f"Error opening URI: {e}")
        return False

try:
    from data.contacts import cleaned_contacts
    from data.contacts_template import cleaned_contacts2

    # final_contacts = cleaned_contacts
    final_contacts = cleaned_contacts2

    from utils.message_func import messages_function
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Ensure contacts_template.py is in 'data/' and message_func.py is in 'utils/' "
          "and the script is run from the project root.")
    sys.exit(1)

if __name__ == "__main__":
    # --- Argument Parsing ---
    if len(sys.argv) < 2:
        print("Usage: python automation/bulk_sender.py \"Message Template\" [image_path]")
        sys.exit(1)

    message_template = sys.argv[1]
    image_path = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"Starting bulk process...")
    print(f"Message template: \"{message_template}\"")
    if image_path:
        print(f"Image path: \"{image_path}\"")

    # --- Load Sent Numbers ---
    sent_numbers = load_sent_numbers(log_file_path)
    # -------------------------

    if not final_contacts:
        print("No contacts found in cleaned_contacts list. Exiting.")
        sys.exit(0)

    print(f"Found {len(final_contacts)} contacts.")
    success_count = 0
    fail_count = 0
    skipped_count = 0 # Counter for already sent numbers

    for i, contact in enumerate(final_contacts):
        print(f"\n--- Processing contact {i+1}/{len(final_contacts)} ---")
        phone_number = contact.get('phone_number')
        public_name = contact.get('public_name')

        if not phone_number or not public_name:
            print(f"Skipping contact due to missing phone_number or public_name: {contact}")
            fail_count += 1
            continue

        # --- Check if already sent ---
        if phone_number in sent_numbers:
            print(f"Skipping {public_name} ({phone_number}) - already in log file.")
            skipped_count += 1
            continue
        # ---------------------------

        print(f"Name: {public_name}, Number: {phone_number}")

        # Format the message/caption first
        try:
            formatted_message = messages_function(public_name, message_template)
        except Exception as e:
            print(f"Error formatting message for {public_name}: {e}")
            fail_count += 1
            continue

        # Handle image sending if image path is provided
        if image_path:
            print("Attempting to send image with message...")
            if handle_image_sending(image_path, phone_number, formatted_message):
                print("Image and message sent successfully")
                # --- Log successful send ---
                log_sent_number(log_file_path, phone_number)
                sent_numbers.add(phone_number) # Update in-memory set
                success_count += 1
                # --------------------------
            else:
                print("Failed to send image and message")
                fail_count += 1
        else:
            # --- Enviar Mensagem Somente Texto ---
            print("Attempting to send text only (Windows)...")
            encoded_message = urllib.parse.quote(formatted_message)
            whatsapp_uri = f"whatsapp://send?phone={phone_number}&text={encoded_message}"

            if open_uri(whatsapp_uri):
                # Wait for WhatsApp to open and potentially load the chat
                wait_after_uri_open_seconds = 5.0 # Adjust if needed
                print(f"Waiting {wait_after_uri_open_seconds} seconds for WhatsApp to open...")
                time.sleep(wait_after_uri_open_seconds)

                # Attempt to press Enter multiple times for reliability
                enter_attempts = 3
                enter_interval_seconds = 0.5 # Adjust if needed
                send_success = False
                print(f"Attempting to press Enter {enter_attempts} times...")
                for attempt in range(enter_attempts):
                    try:
                        print(f"  Enter attempt {attempt + 1}/{enter_attempts}...")
                        pyautogui.press('enter')
                        print("  Enter key pressed.")
                        send_success = True # Assume success if pyautogui doesn't raise an error
                        # No need to break here, let all attempts run unless failsafe triggers
                    except pyautogui.FailSafeException:
                         print("FAILSAFE TRIGGERED (moved mouse to corner). Stopping.")
                         fail_count += 1
                         send_success = False # Ensure failure is recorded
                         break # Exit the attempt loop
                    except Exception as auto_e:
                        print(f"  Error pressing Enter on attempt {attempt + 1}: {auto_e}")
                        send_success = False # Mark as failed for this attempt

                    if attempt < enter_attempts - 1: # Don't sleep after the last attempt
                         time.sleep(enter_interval_seconds)

                if send_success:
                     print("Successfully sent Enter command(s).")
                     # --- Log successful send ---
                     log_sent_number(log_file_path, phone_number)
                     sent_numbers.add(phone_number) # Update in-memory set
                     success_count += 1
                     # --------------------------
                else:
                     print("Failed to reliably send Enter command.")
                     fail_count += 1

            else: # open_uri failed
                print("Failed to open WhatsApp URI.")
                fail_count += 1
            # -------------------------------------

        # Pause between contacts
        print("\nPausing before next contact...")
        time.sleep(5) # Wait 5 seconds before the next one

    print("\n--- Bulk Sending Process Finished ---")
    print(f"Successfully triggered/sent: {success_count}")
    print(f"Already sent (skipped): {skipped_count}") # Added skipped count
    print(f"Failed/Skipped due to errors: {fail_count}") # Clarified failure reason