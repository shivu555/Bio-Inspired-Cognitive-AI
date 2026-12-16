
from database.connection import get_connection


def monitor_interference():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM adaptation_preferences
        ORDER BY user_id
    """)

    preferences = cursor.fetchall()

    print("\n========== INTERFERENCE MONITOR ==========")

    conflicts_found = 0

    # Compare preferences belonging to the same user.
    for i in range(len(preferences)):

        first = preferences[i]

        if first["status"] != "active":
            continue

        for j in range(i + 1, len(preferences)):

            second = preferences[j]

            if second["status"] not in ("active", "candidate"):
                continue

            # Only compare preferences for the same user
            # and preference category.
            if (
                first["user_id"] != second["user_id"]
                or first["preference_type"] != second["preference_type"]
            ):
                continue

            if first["preferred_value"] == second["preferred_value"]:
                continue

            conflicts_found += 1

            print("\nPotential preference conflict detected!")
            print("User:", first["user_id"])
            print("Existing preference:", first["preferred_value"])
            print("New preference:", second["preferred_value"])

            # Protect the active preference.
            if second["status"] == "candidate":

                print("Decision: Existing active preference protected.")
                print("Action: New candidate requires further evaluation.")

            else:

                print("Decision: Both preferences are active.")
                print("Action: Human or contextual review is needed.")

    if conflicts_found == 0:
        print("No potential preference conflicts detected.")

    print("\nPotential conflicts found:", conflicts_found)
    print("\n===========================================")

    connection.close()


if __name__ == "__main__":
    monitor_interference()
