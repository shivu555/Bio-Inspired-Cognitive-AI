
from database.connection import get_connection


def evaluate_learning():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM adaptation_preferences
        ORDER BY user_id
    """)

    preferences = cursor.fetchall()

    print("\n========== LEARNING EVALUATION ==========")

    if not preferences:
        print("No learned preferences available.")

    for preference in preferences:

        print("\nUser:", preference["user_id"])
        print("Preference:", preference["preferred_value"])
        print("Status:", preference["status"])
        print("Evidence:", preference["evidence_count"])

        success_rate = preference["success_rate"]

        if success_rate is not None:
            print(
                "Success rate:",
                f"{success_rate * 100:.1f}%"
            )

    print("\n=========================================")

    connection.close()


if __name__ == "__main__":
    evaluate_learning()
