import getpass
from config import DEFAULT_USERNAME, DEFAULT_PASSWORD

def login(max_attempts=3):
    """
    Simple login function using default credentials.
    Returns True if successful, False otherwise.
    """
    for attempt in range(max_attempts):
        username = input("Username: ").strip()
        password = getpass.getpass("Password: ").strip()
        
        if username == DEFAULT_USERNAME and password == DEFAULT_PASSWORD:
            print("Login successful!")
            return True
        else:
            print(f"Invalid credentials. Attempts left: {max_attempts - attempt - 1}")
    
    print("Max attempts exceeded. Exiting.")
    return False

