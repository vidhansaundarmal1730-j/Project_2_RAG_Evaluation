
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import engine


def check_database_connection():
    """Check whether PostgreSQL is accessible."""

    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("Database connection successful.")
            print("Test result:", result.scalar())

    except SQLAlchemyError as error:
        print("Database connection failed.")
        print("Error:", error)


if __name__ == "__main__":
    check_database_connection()
