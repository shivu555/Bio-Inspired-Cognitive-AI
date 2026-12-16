
import re
from collections import defaultdict

from database.connection import get_connection


MIN_EVIDENCE = 2
MIN_SUCCESS_RATE = 0.75


def normalize_text(text):
    """Normalize text for pattern matching."""

    if not text:
        return ""

    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def analyze_experiences(experiences, scope, context):
    """Discover patterns within a given scope."""

    task_groups = defaultdict(list)
    strategy_groups = defaultdict(list)

    for experience in experiences:

        user_id = experience["user_id"]

        task = normalize_text(experience["task"])

        if task:
            task_groups[(user_id, task)].append(task)

        strategy = normalize_text(experience["strategy_used"])
        feedback = experience["feedback_type"]

        if strategy and feedback in ("positive", "negative"):

            strategy_groups[
                (user_id, strategy)
            ].append(feedback)

    patterns = []

    # Identify recurring tasks.
    for (user_id, task), records in task_groups.items():

        if len(records) >= MIN_EVIDENCE:

            patterns.append({
                "user_id": user_id,
                "pattern_type": "recurring_task",
                "pattern_value": task,
                "evidence_count": len(records),
                "success_rate": None,
                "details": (
                    f"Similar task observed {len(records)} times."
                ),
                "preference_scope": scope,
                "task_context": context
            })

    # Identify effective and unsuccessful strategies.
    for (user_id, strategy), outcomes in strategy_groups.items():

        positive = outcomes.count("positive")
        negative = outcomes.count("negative")

        total = positive + negative

        if total < MIN_EVIDENCE:
            continue

        success_rate = positive / total

        if success_rate >= MIN_SUCCESS_RATE:
            pattern_type = "effective_strategy"

        elif success_rate <= (1 - MIN_SUCCESS_RATE):
            pattern_type = "strategy_to_review"

        else:
            continue

        patterns.append({
            "user_id": user_id,
            "pattern_type": pattern_type,
            "pattern_value": strategy,
            "evidence_count": total,
            "success_rate": success_rate,
            "details": (
                f"Positive feedback: {positive}; "
                f"Negative feedback: {negative}."
            ),
            "preference_scope": scope,
            "task_context": context
        })

    return patterns


def detect_patterns(user_id=None):

    connection = get_connection()
    cursor = connection.cursor()

    query = """
        SELECT user_id, task, task_context,
               strategy_used, feedback_type
        FROM learning_experiences
    """

    parameters = ()

    if user_id is not None:
        query += " WHERE user_id = ?"
        parameters = (user_id,)

    cursor.execute(query, parameters)
    experiences = cursor.fetchall()

    all_patterns = []

    # 1. Global analysis across all contexts.
    global_patterns = analyze_experiences(
        experiences,
        "global",
        "global"
    )

    all_patterns.extend(global_patterns)

    # 2. Context-specific analysis.
    context_groups = defaultdict(list)

    for experience in experiences:

        context = experience["task_context"] or "general"

        context_groups[
            (experience["user_id"], context)
        ].append(experience)

    for (current_user, context), records in context_groups.items():

        contextual_patterns = analyze_experiences(
            records,
            "context",
            context
        )

        all_patterns.extend(contextual_patterns)

    # Rebuild the derived pattern table to avoid stale results.
    if user_id is None:
        cursor.execute("DELETE FROM learned_patterns_contextual")
    else:
        cursor.execute("""
            DELETE FROM learned_patterns_contextual
            WHERE user_id = ?
        """, (user_id,))

    # Save all discovered patterns.
    for pattern in all_patterns:

        cursor.execute("""
            INSERT INTO learned_patterns_contextual (
                user_id,
                pattern_type,
                pattern_value,
                evidence_count,
                success_rate,
                details,
                preference_scope,
                task_context
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            pattern["user_id"],
            pattern["pattern_type"],
            pattern["pattern_value"],
            pattern["evidence_count"],
            pattern["success_rate"],
            pattern["details"],
            pattern["preference_scope"],
            pattern["task_context"]
        ))

    connection.commit()

    print("\n========== HYBRID LEARNED PATTERNS ==========")

    for pattern in all_patterns:

        print("\nUser:", pattern["user_id"])
        print("Scope:", pattern["preference_scope"])
        print("Context:", pattern["task_context"])
        print("Type:", pattern["pattern_type"])
        print("Pattern:", pattern["pattern_value"])
        print("Evidence:", pattern["evidence_count"])

        if pattern["success_rate"] is not None:
            print(
                "Success rate:",
                f"{pattern['success_rate'] * 100:.1f}%"
            )

    if not all_patterns:
        print("No recurring patterns identified yet.")

    print("\n=============================================")

    connection.close()


if __name__ == "__main__":
    detect_patterns()
