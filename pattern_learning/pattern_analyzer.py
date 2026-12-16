
from database.connection import get_connection


def analyze_patterns(user_id=None):
    connection = get_connection()
    cursor = connection.cursor()

    if user_id:
        cursor.execute("""
            SELECT
                user_id,
                pattern_type,
                pattern_value,
                evidence_count,
                success_rate,
                preference_scope,
                task_context
            FROM learned_patterns_contextual
            WHERE user_id = ?
            ORDER BY preference_scope, task_context, pattern_type
        """, (user_id,))
    else:
        cursor.execute("""
            SELECT
                user_id,
                pattern_type,
                pattern_value,
                evidence_count,
                success_rate,
                preference_scope,
                task_context
            FROM learned_patterns_contextual
            ORDER BY user_id, preference_scope, task_context, pattern_type
        """)

    patterns = cursor.fetchall()
    connection.close()

    print("\n========== PATTERN ANALYSIS ==========")

    if not patterns:
        print("No learned patterns found.")

    for pattern in patterns:
        (
            user,
            pattern_type,
            pattern_value,
            evidence_count,
            success_rate,
            scope,
            context
        ) = pattern

        if evidence_count >= 10:
            evidence_level = "Strong"
        elif evidence_count >= 5:
            evidence_level = "Moderate"
        else:
            evidence_level = "Limited"

        if success_rate is None:
            reliability = "Not evaluated"
        elif evidence_count < 3:
            reliability = "Insufficient evidence"
        elif success_rate >= 0.80:
            reliability = "High"
        elif success_rate >= 0.60:
            reliability = "Moderate"
        else:
            reliability = "Low"

        print(f"\nUser: {user}")
        print(f"Scope: {scope}")
        print(f"Context: {context}")
        print(f"Pattern Type: {pattern_type}")
        print(f"Pattern: {pattern_value}")
        print(f"Evidence Count: {evidence_count}")
        print(f"Evidence Level: {evidence_level}")

        if success_rate is not None:
            print(f"Success Rate: {success_rate:.1%}")

        print(f"Reliability: {reliability}")

    print("\n======================================")


if __name__ == "__main__":
    analyze_patterns()
