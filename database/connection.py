
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "learning_memory.db"


def get_connection():
    connection = sqlite3.connect(
        DB_PATH,
        timeout=30
    )

    connection.row_factory = sqlite3.Row

    # Wait up to 30 seconds if another connection is writing.
    connection.execute("PRAGMA busy_timeout = 30000")

    return connection


def create_database():
    connection = get_connection()
    cursor = connection.cursor()
       
    # Learning experiences table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_experiences (
            experience_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            task TEXT NOT NULL,
            strategy_used TEXT,
            feedback TEXT,
            outcome TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add task_context if it does not already exist.
    cursor.execute("PRAGMA table_info(learning_experiences)")
    columns = [column["name"] for column in cursor.fetchall()]

    if "task_context" not in columns:
        cursor.execute("""
            ALTER TABLE learning_experiences
            ADD COLUMN task_context TEXT NOT NULL DEFAULT 'general'
        """)


    # Add feedback_type if it does not exist
    cursor.execute("PRAGMA table_info(learning_experiences)")
    columns = [column["name"] for column in cursor.fetchall()]

    if "feedback_type" not in columns:
        cursor.execute("""
            ALTER TABLE learning_experiences
            ADD COLUMN feedback_type TEXT
        """)

    # Store discovered patterns
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learned_patterns (
            pattern_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            pattern_type TEXT NOT NULL,
            pattern_value TEXT NOT NULL,
            evidence_count INTEGER NOT NULL,
            success_rate REAL,
            details TEXT,
            first_detected DATETIME DEFAULT CURRENT_TIMESTAMP,
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,

            UNIQUE(user_id, pattern_type, pattern_value)
        )
    """)

    # Store adaptation preferences
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS adaptation_preferences (
            preference_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            preference_type TEXT NOT NULL,
            preferred_value TEXT NOT NULL,
            evidence_count INTEGER NOT NULL,
            success_rate REAL,
            status TEXT NOT NULL,
            rationale TEXT,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,

            UNIQUE(user_id, preference_type, preferred_value)
        )
    """)


    # Create upgraded pattern storage.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learned_patterns_contextual (
            pattern_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            pattern_type TEXT NOT NULL,
            pattern_value TEXT NOT NULL,
            evidence_count INTEGER NOT NULL,
            success_rate REAL,
            details TEXT,
            preference_scope TEXT NOT NULL,
            task_context TEXT NOT NULL,
            first_detected DATETIME DEFAULT CURRENT_TIMESTAMP,
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,

            UNIQUE(
                user_id,
                pattern_type,
                pattern_value,
                preference_scope,
                task_context
            )
        )
    """)

    # Create upgraded preference storage.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS adaptation_preferences_contextual (
            preference_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            preference_type TEXT NOT NULL,
            preferred_value TEXT NOT NULL,
            evidence_count INTEGER NOT NULL,
            success_rate REAL,
            status TEXT NOT NULL,
            rationale TEXT,
            preference_scope TEXT NOT NULL,
            task_context TEXT NOT NULL,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,

            UNIQUE(
                user_id,
                preference_type,
                preferred_value,
                preference_scope,
                task_context
            )
        )
    """)

    # Preserve existing patterns as global patterns.
    cursor.execute("""
        INSERT OR IGNORE INTO learned_patterns_contextual (
            user_id,
            pattern_type,
            pattern_value,
            evidence_count,
            success_rate,
            details,
            preference_scope,
            task_context
        )
        SELECT
            user_id,
            pattern_type,
            pattern_value,
            evidence_count,
            success_rate,
            details,
            'global',
            'global'
        FROM learned_patterns
    """)

    # Preserve existing preferences as global preferences.
    cursor.execute("""
        INSERT OR IGNORE INTO adaptation_preferences_contextual (
            user_id,
            preference_type,
            preferred_value,
            evidence_count,
            success_rate,
            status,
            rationale,
            preference_scope,
            task_context
        )
        SELECT
            user_id,
            preference_type,
            preferred_value,
            evidence_count,
            success_rate,
            status,
            rationale,
            'global',
            'global'
        FROM adaptation_preferences
    """)


    connection.commit()
    connection.close()

    print("Learning database is ready!")


if __name__ == "__main__":
    create_database()
