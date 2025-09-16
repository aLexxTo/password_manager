# main.py

# --- Imports ---
import sys
import signal

from config import HOTKEY_COMBO
from utils.logger import init_logger, log_info, log_error
from core import storage, vault
from auth import session, master_key
from ui.hotkey import start_hotkey_listener


# --- Functions ---

def init_app():
    """
    Initialize application:
      - start logger
      - check if vault storage exists
      - if not, create new vault and set master password
    Return True if successful, False otherwise.
    """
    try:
        init_logger()
        log_info("App initialized.")

        if not storage.vault_exists():
            log_info("No vault found. Creating new vault...")
            master_password = master_key.setup_master_password()
            storage.create_vault(master_password)
        return True
    except Exception as e:
        log_error(f"Initialization failed: {e}")
        return False


def start_session():
    """
    Start user session:
      - ask for master password
      - derive encryption key
      - unlock vault in memory
    Return True if unlocked successfully, False if password wrong.
    """
    if session.is_unlocked():
        return True

    master_password = master_key.prompt_password()
    if session.unlock(master_password):
        log_info("Vault unlocked.")
        return True
    else:
        log_error("Invalid master password.")
        return False


def start_hotkeys():
    """
    Start global hotkey listener:
      - bind hotkey combo from config
      - when pressed, open popup window
    This function never returns; keeps listening in background.
    """
    log_info(f"Listening for hotkey: {HOTKEY_COMBO}")
    start_hotkey_listener()


def main():
    """
    Orchestration function:
      1. Initialize app
      2. Start session (ask master password if locked)
      3. Start hotkey listener (keeps app alive)
    """
    if not init_app():
        sys.exit(1)

    if not start_session():
        sys.exit(1)

    # Handle clean exit on Ctrl+C
    signal.signal(signal.SIGINT, lambda s, f: sys.exit(0))

    # Start background listener
    start_hotkeys()


# --- Entry Point ---
if __name__ == "__main__":
    main()
