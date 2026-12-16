
from database.connection import get_connection
import time


def evaluate_database():

    connection = get_connection()
    cursor = connection.cursor()

    print("\n========== MODULE 03 EVALUATION ==========")

    # 1. Total experiences
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM learning_experiences
    """)

    total_experiences = cursor.fetchone()["total"]

    print("\nTotal experiences:", total_experiences)

    # 2. Feedback classification distribution
    cursor.execute("""
        SELECT feedback_type, COUNT(*) AS total
        FROM learning_experiences
        GROUP BY feedback_type
    """)

    print("\nFeedback classification:")

    for row in cursor.fetchall():
        print(row["feedback_type"], ":", row["total"])

    # 3. Number of detected patterns
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM learned_patterns
    """)

    total_patterns = cursor.fetchone()["total"]

    print("\nDetected patterns:", total_patterns)

    # 4. Adaptation preferences
    cursor.execute("""
        SELECT status, COUNT(*) AS total
        FROM adaptation_preferences
        GROUP BY status
    """)

    print("\nAdaptation preferences:")

    for row in cursor.fetchall():
        print(row["status"], ":", row["total"])

    # 5. Fast learning updates
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM fast_learning_state
    """)

    total_fast_updates = cursor.fetchone()["total"]

    print("\nFast learning updates:", total_fast_updates)

    print("\n==========================================")

    connection.close()


if __name__ == "__main__":
    start_time = time.perf_counter()

    evaluate_database()

    end_time = time.perf_counter()

    print(
        "\nEvaluation execution time:",
        round(end_time - start_time, 4),
        "seconds"
    )
