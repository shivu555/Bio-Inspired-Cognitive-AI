
from database.connection import get_connection


def check_hybrid_schema():

    connection = get_connection()
    cursor = connection.cursor()

    print("\n======= HYBRID PREFERENCE DATABASE =======")

    tables = [
        "learned_patterns_contextual",
        "adaptation_preferences_contextual"
    ]

    for table in tables:

        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]

        print(f"\n{table}: {count} records")

        cursor.execute(
            f"SELECT DISTINCT preference_scope, task_context FROM {table}"
            if table == "adaptation_preferences_contextual"
            else f"SELECT DISTINCT preference_scope, task_context FROM {table}"
        )

        for row in cursor.fetchall():
            print("Scope:", row[0], "| Context:", row[1])

    print("\n==========================================")

    connection.close()


if __name__ == "__main__":
    check_hybrid_schema()
