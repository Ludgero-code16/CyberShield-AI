import sqlite3
from pathlib import Path
from contextlib import contextmanager

# Define the location of our SQLite database.
DATABASE = Path(__file__).resolve().parent / "cybershield.db"


@contextmanager
def connect():
    """Establish a connection to the database."""

    connection = sqlite3.connect(DATABASE, timeout=15)

    # Allow access to database records using column names.
    connection.row_factory = sqlite3.Row

    # Enable foreign key constraints.
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection

        # Save changes to the database.
        connection.commit()

    except Exception:
        # Undo changes if an error occurs.
        connection.rollback()
        raise

    finally:
        # Close the connection to avoid resource leaks.
        connection.close()


def initialise_database():
    """Create the required database tables."""

    with connect() as database:

        # Table for registered user accounts.
        database.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
        """)

        # Table for authentication sessions.
        database.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                expires_at INTEGER NOT NULL,
                FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        # Table for synthetic cybersecurity events.
        database.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                timestamp INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                source_ip TEXT NOT NULL,
                account TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                ai_score REAL NOT NULL,
                FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        # Table for detected security incidents.
        database.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                timestamp INTEGER NOT NULL,
                title TEXT NOT NULL,
                severity TEXT NOT NULL,
                status TEXT NOT NULL,
                source TEXT NOT NULL,
                description TEXT NOT NULL,
                rule_key TEXT NOT NULL,
                ai_score REAL NOT NULL,
                FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        # Create indexes to improve database query performance.
        database.execute("""
            CREATE INDEX IF NOT EXISTS event_owner_time
            ON events(user_id, timestamp)
        """)

        database.execute("""
            CREATE INDEX IF NOT EXISTS incident_owner_time
            ON incidents(user_id, timestamp)
        """)
