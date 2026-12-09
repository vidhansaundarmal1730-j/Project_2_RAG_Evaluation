
from app.db.session import engine
from app.models import Base


def initialize_database():
    """Create all registered database tables."""

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully.")


if __name__ == "__main__":
    initialize_database()
