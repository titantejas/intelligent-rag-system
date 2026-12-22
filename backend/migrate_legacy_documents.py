
import json

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models import User, Document
from app.services.vector_store import collection
from app.utils.file_utils import get_upload_path


def migrate_legacy_documents():

    db = SessionLocal()

    try:
        admin = db.scalar(
            select(User).where(User.role == "admin")
        )

        if admin is None:
            print("ERROR: Create your Admin account first.")
            return

        base_dir = __import__("pathlib").Path(__file__).resolve().parents[1]
        json_path = base_dir / "data" / "documents.json"

        if not json_path.exists():
            print("No legacy documents.json found.")
            return

        with open(json_path, "r", encoding="utf-8") as file:
            legacy_documents = json.load(file)

        migrated = 0

        for old in legacy_documents:

            document_id = old["document_id"]
            filename = old["filename"]

            existing = db.get(Document, document_id)

            file_path = get_upload_path(
                document_id,
                filename,
            )

            # Assign every pre-authentication document to Admin
            if existing is None:

                document = Document(
                    id=document_id,
                    user_id=admin.id,
                    filename=filename,
                    file_path=str(file_path),
                    file_size_bytes=old.get("file_size_bytes", 0),
                    page_count=old.get("page_count", 0),
                    total_characters=old.get("total_characters", 0),
                    chunk_count=old.get("chunk_count", 0),
                    vector_count=old.get("vector_count", 0),
                    extraction_mode=old.get("extraction_mode", "text"),
                    ocr_page_count=old.get("ocr_page_count", 0),
                    text_page_count=old.get("text_page_count", 0),
                    status=old.get("status", "processed"),
                )

                db.add(document)

            # Update existing ChromaDB vectors
            results = collection.get(
                where={"document_id": document_id},
                include=["metadatas"],
            )

            ids = results.get("ids", [])
            metadatas = results.get("metadatas", [])

            if ids:
                updated_metadatas = []

                for metadata in metadatas:
                    metadata = metadata or {}
                    metadata["user_id"] = admin.id
                    updated_metadatas.append(metadata)

                collection.update(
                    ids=ids,
                    metadatas=updated_metadatas,
                )

            migrated += 1
            print(f"Migrated: {filename}")

        db.commit()

        print("\nMigration completed!")
        print("Admin:", admin.email)
        print("Documents migrated:", migrated)

    except Exception as exc:
        db.rollback()
        print("Migration failed:", str(exc))
        raise

    finally:
        db.close()


if __name__ == "__main__":
    migrate_legacy_documents()
