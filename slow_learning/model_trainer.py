
from database.connection import get_connection


MIN_EVIDENCE = 5
MIN_SUCCESS_RATE = 0.80


def train_long_term_preferences():

    connection = get_connection()
    cursor = connection.cursor()

    # Retrieve adaptation candidates.
    cursor.execute("""
        SELECT *
        FROM adaptation_preferences
    """)

    preferences = cursor.fetchall()

    print("\n========== SLOW LEARNING ==========")

    promoted_count = 0

    for preference in preferences:

        evidence = preference["evidence_count"]
        success_rate = preference["success_rate"]

        # Only promote supported positive strategies.
        if (
            preference["preference_type"] == "response_strategy"
            and evidence >= MIN_EVIDENCE
            and success_rate is not None
            and success_rate >= MIN_SUCCESS_RATE
        ):

            cursor.execute("""
                UPDATE adaptation_preferences
                SET status = 'active',
                    updated_at = CURRENT_TIMESTAMP,
                    rationale = ?
                WHERE preference_id = ?
            """, (
                f"Promoted through slow learning: "
                f"{evidence} supporting experiences with "
                f"{success_rate * 100:.1f}% positive feedback.",
                preference["preference_id"]
            ))

            promoted_count += 1

            print("\nLong-term preference activated!")
            print("User:", preference["user_id"])
            print("Preference:", preference["preferred_value"])
            print("Evidence:", evidence)
            print("Success rate:", f"{success_rate * 100:.1f}%")

    connection.commit()

    print("\nPreferences promoted:", promoted_count)

    if promoted_count == 0:
        print("No preferences met the promotion requirements.")

    print("\n===================================")

    connection.close()


if __name__ == "__main__":
    train_long_term_preferences()
