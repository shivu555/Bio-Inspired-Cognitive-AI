
from database.connection import get_connection


def apply_fast_update(user_id, task, instruction):
    """
    Store a temporary adaptation for a particular task.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fast_learning_state (
            update_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            task TEXT NOT NULL,
            instruction TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        INSERT INTO fast_learning_state (
            user_id, task, instruction
        )
        VALUES (?, ?, ?)
    """, (user_id, task, instruction))

    connection.commit()
    connection.close()

    print("Fast learning update applied!")
    print("Temporary instruction:", instruction)


def get_fast_update(user_id, task):
    """
    Retrieve the latest temporary instruction
    for a specific user and task.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT instruction
        FROM fast_learning_state
        WHERE user_id = ? AND task = ?
        ORDER BY created_at DESC, update_id DESC
        LIMIT 1
    """, (user_id, task))

    result = cursor.fetchone()
    connection.close()

    if result:
        return result["instruction"]

    return None


if __name__ == "__main__":

    apply_fast_update(
        user_id="user_001",
        task="Explain machine learning",
        instruction="Use short and simple explanations."
    )

    update = get_fast_update(
        user_id="user_001",
        task="Explain machine learning"
    )

    print("\nRetrieved fast learning update:", update)
