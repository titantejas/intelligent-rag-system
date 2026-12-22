
import os
import sys
from pathlib import Path


def configure_desktop_environment():
    os.environ.setdefault("RAG_APP_MODE", "desktop")

    if getattr(sys, "frozen", False):
        local_app_data = os.getenv("LOCALAPPDATA")

        if local_app_data:
            data_dir = Path(local_app_data) / "RAGSystem"
        else:
            data_dir = (
                Path.home() / "AppData" / "Local" / "RAGSystem"
            )

        data_dir.mkdir(parents=True, exist_ok=True)

        os.environ["RAG_DATA_DIR"] = str(data_dir)


def main():
    configure_desktop_environment()

    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
        workers=1,
        log_level="info",
    )


if __name__ == "__main__":
    main()
