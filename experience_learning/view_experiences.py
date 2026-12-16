
from database.connection import get_connection


def view_experiences():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            experience_id,
            task,
            task_context,
            strategy_used,
            feedback_type
        FROM learning_experiences
        ORDER BY experience_id
    """)

    records = cursor.fetchall()

    print("\n========== EXPERIENCE CONTEXTS ==========")

    for record in records:
        print(dict(record))

    print("\n==========================================")

    connection.close()


if __name__ == "__main__":
    view_experiences()
