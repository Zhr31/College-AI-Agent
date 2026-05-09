import os
import sys

def check_setup():
    print("=== College AI Agent Setup Check ===\n")
    
    backend_dir = os.path.join(os.getcwd(), "backend")
    
    # Check .env
    env_path = os.path.join(backend_dir, ".env")
    if os.path.exists(env_path):
        print("[OK] .env file found.")
    else:
        print("[!] .env file missing in backend folder. Please copy .env.example to .env")

    # Check credentials.json
    creds_path = os.path.join(backend_dir, "credentials.json")
    if os.path.exists(creds_path):
        print("[OK] credentials.json found.")
    else:
        print("[!] credentials.json missing in backend folder. Needed for Google Drive.")

    # Check dependencies
    try:
        import fastapi
        from google import genai
        print("[OK] Python dependencies seem to be installed.")
    except ImportError as e:
        print(f"[!] Some Python dependencies are missing ({e}). Run: pip install -r backend/requirements.txt")

    print("\nJika semua [OK], silakan jalankan: python backend/main.py")

if __name__ == "__main__":
    check_setup()
