
from app.core.database import Base, engine
from app.models import User, Document
from app.core.database import Base, engine
from app.models import User, Document, TokenBlocklist

def initialize_database():
    print("Initializing RAG System database...")

    # Create database tables if they do not already exist
    Base.metadata.create_all(bind=engine)

    print("Database initialized successfully!")
    print(f"Users table: {User.__tablename__}")
    print(f"Documents table: {Document.__tablename__}")

    print("\nDatabase tables:")
    for table_name in Base.metadata.tables:
        print(f"- {table_name}")


if __name__ == "__main__":
    initialize_database()
