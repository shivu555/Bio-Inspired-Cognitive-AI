
from database.connection import get_connection


def get_response_instructions(
    user_id,
    task,
    task_context="general",
    explicit_instruction=None
):

    connection = get_connection()
    cursor = connection.cursor()

    instructions = []

    # 1. Highest priority: explicit current instruction.
    if explicit_instruction and explicit_instruction.strip():

        instructions.append(
            "Current instruction: "
            + explicit_instruction.strip()
        )

    else:

        # 2. Retrieve context-specific active preferences.
        cursor.execute("""
            SELECT preferred_value, evidence_count
            FROM adaptation_preferences_contextual
            WHERE user_id = ?
            AND status = 'active'
            AND preference_type = 'response_strategy'
            AND preference_scope = 'context'
            AND task_context = ?
            ORDER BY evidence_count DESC
        """, (user_id, task_context))

        contextual_preferences = cursor.fetchall()

        if contextual_preferences:

            for preference in contextual_preferences:
                instructions.append(
                    "Context-specific preference: "
                    + preference["preferred_value"]
                )

        else:

            # 3. Use global preferences only if no
            # context-specific active preference exists.
            cursor.execute("""
                SELECT preferred_value, evidence_count
                FROM adaptation_preferences_contextual
                WHERE user_id = ?
                AND status = 'active'
                AND preference_type = 'response_strategy'
                AND preference_scope = 'global'
                ORDER BY evidence_count DESC
            """, (user_id,))

            global_preferences = cursor.fetchall()

            for preference in global_preferences:
                instructions.append(
                    "Global preference: "
                    + preference["preferred_value"]
                )

    # 4. Retrieve latest task-specific fast update.
    cursor.execute("""
        SELECT instruction
        FROM fast_learning_state
        WHERE user_id = ?
        AND task = ?
        ORDER BY created_at DESC, update_id DESC
        LIMIT 1
    """, (user_id, task))

    fast_update = cursor.fetchone()

    if fast_update:
        instructions.append(
            "Immediate task instruction: "
            + fast_update["instruction"]
        )

    # 5. Default strategy if no preference or instruction exists.
    if not instructions:
        instructions.append(
            "Default response strategy: "
            "Provide a clear, helpful and balanced explanation."
        )

    connection.close()

    return instructions


if __name__ == "__main__":

    user = input("Enter user ID: ").strip()
    task = input("Enter current task: ").strip()

    task_context = input(
        "Enter task context (general/advanced/programming): "
    ).strip()

    explicit_instruction = input(
        "Enter an explicit instruction (or press Enter to skip): "
    ).strip()

    result = get_response_instructions(
        user,
        task,
        task_context,
        explicit_instruction
    )

    print("\n========== ADAPTED RESPONSE ==========")

    for instruction in result:
        print("-", instruction)

    print("======================================")
