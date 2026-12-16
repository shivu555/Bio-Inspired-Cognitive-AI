
from database.connection import get_connection


def collect_experience(
    user_id,
    task,
    strategy_used,
    feedback,
    outcome,
    task_context="general"
):
    """Save an experience along with its task context."""

    if not user_id.strip() or not task.strip():
        raise ValueError("User ID and task are required.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO learning_experiences (
                user_id,
                task,
                strategy_used,
                feedback,
                outcome,
                task_context
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            task,
            strategy_used,
            feedback,
            outcome,
            task_context
        ))

        connection.commit()

        experience_id = cursor.lastrowid

        print(
            f"Experience recorded successfully. ID: {experience_id}"
        )
        print("Task context:", task_context)

        return experience_id

    finally:
        connection.close()
