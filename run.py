"""Start LabKu:  python run.py   (opens http://localhost:8000)"""
import os
import threading
import webbrowser

import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    if not os.getenv("NO_BROWSER"):
        threading.Timer(1.2, lambda: webbrowser.open(f"http://localhost:{port}")).start()
    uvicorn.run("server.main:app", host=os.getenv("HOST", "127.0.0.1"), port=port, reload=False)
