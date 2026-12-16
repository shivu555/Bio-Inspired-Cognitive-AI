
from database.connection import get_connection


MIN_EVIDENCE = 2
ACTIVE_EVIDENCE = 5
MIN_SUCCESS_RATE = 0.80


def update_adaptation_policy(user_id=None):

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
        """)

    patterns = cursor.fetchall()

    updated_count = 0

    for pattern in patterns:

        (
            pattern_user_id,
            pattern_type,
            pattern_value,
            evidence_count,
            success_rate,
            preference_scope,
            task_context
        ) = pattern

        # Recurring tasks are not response preferences.
        if pattern_type == "recurring_task":
            continue

        # Process only response strategies.
        if pattern_type not in (
            "effective_strategy",
            "strategy_to_review"
        ):
            continue

        # Require minimum supporting evidence.
        if evidence_count < MIN_EVIDENCE:
            continue

        # Preserve global and contextual preferences separately.
        if preference_scope == "global":
            stored_scope = "global"
            stored_context = "global"
        else:
            stored_scope = "context"
            stored_context = task_context

        # Determine preference status.
        if pattern_type == "strategy_to_review":

            status = "review"

            rationale = (
                "Repeated negative outcomes. "
                "This strategy needs review."
            )

        else:

            if (
                success_rate is not None
                and evidence_count >= ACTIVE_EVIDENCE
                and success_rate >= MIN_SUCCESS_RATE
            ):
                status = "active"

            else:
                status = "candidate"

            if success_rate is not None:
                rationale = (
                    f"Based on {evidence_count} experiences. "
                    f"Success rate: {success_rate:.1%}."
                )
            else:
                rationale = (
                    f"Based on {evidence_count} experiences. "
                    "Success rate not evaluated."
                )

        # Insert or update the contextual preference.
        cursor.execute("""
            INSERT INTO adaptation_preferences_contextual (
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
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT (
                user_id,
                preference_type,
                preferred_value,
                preference_scope,
                task_context
            )
            DO UPDATE SET
                evidence_count = excluded.evidence_count,
                success_rate = excluded.success_rate,
                status = excluded.status,
                rationale = excluded.rationale,
                updated_at = CURRENT_TIMESTAMP
        """, (
            pattern_user_id,
            "response_strategy",
            pattern_value,
            evidence_count,
            success_rate,
            status,
            rationale,
            stored_scope,
            stored_context
        ))

        updated_count += 1

    connection.commit()
    connection.close()

    print("\n========== ADAPTATION POLICY ==========")
    print(f"Preferences created or updated: {updated_count}")
    print("Global and contextual preferences maintained separately.")
    print("=======================================")


if __name__ == "__main__":
    update_adaptation_policy()
