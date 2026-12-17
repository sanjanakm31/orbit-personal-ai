# Start ORBIT on Windows

1. Extract the project ZIP into a folder.
2. Install Python 3.12 (including the Python Launcher) if it is not already installed.
3. Open the extracted `orbit-personal-ai` folder in File Explorer.
4. Right-click `start_orbit.ps1` and choose **Run with PowerShell**, or open PowerShell in the folder and run:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\start_orbit.ps1
   ```

5. Open **http://127.0.0.1:8000** and create your account.

The first launch creates a local `.env` with a fresh signing key, installs dependencies and creates the local SQLite database automatically. The `.env` file is private and must never be committed to GitHub.

## Enable the full cloud AI assistant

ORBIT's workspace (accounts, tasks, goals, people, calendar, memories and documents) works without an AI API key. To enable full AI conversations:

1. Open `.env` in Notepad.
2. Add your provider API key to `LLM_API_KEY` and choose `LLM_BASE_URL` / `LLM_MODEL` if needed.
3. Restart ORBIT.
4. Sign in and explicitly enable **Allow cloud AI** in Settings & privacy.

Relevant context is sent to the configured provider only after that opt-in. Provider usage may incur separate charges.

## Deploy for a private beta

See `README.md` for Docker Compose and Render Blueprint deployment. The Render Blueprint provisions paid, persistent compute/database resources; inspect the current price in Render before approving. Do not launch a public service until the owner has configured a real privacy policy, terms, support/security contact, backup/restore, account recovery, abuse controls and provider data-processing settings.
