
# Database
from database.connection import create_database

# Experience Learning
from experience_learning.experience_collector import collect_experience
from experience_learning.feedback_processor import process_feedback

# Pattern Learning
from pattern_learning.pattern_detector import detect_patterns
from pattern_learning.pattern_analyzer import analyze_patterns

# Adaptation
from adaptation.adaptation_policy import update_adaptation_policy
from adaptation.response_adapter import get_response_instructions

# Fast Learning
from fast_learning.fast_update import apply_fast_update

# Interference Control
from interference_control.forgetting_monitor import monitor_interference


def run_learning_pipeline(
    user_id,
    task,
    strategy_used,
    feedback,
    outcome,
    fast_instruction=None,
    task_context="general",
    explicit_instruction=None
):
    """Coordinate Module 03 learning components."""

    print("\n========== MODULE 03 STARTED ==========")

    # Step 1: Ensure database tables exist.
    create_database()

    # Step 2: Collect the experience.
    experience_id = collect_experience(
        user_id,
        task,
        strategy_used,
        feedback,
        outcome,
        task_context
    )

    # Step 3: Process feedback.
    process_feedback(experience_id)

    # Step 4: Detect global and contextual patterns.
    detect_patterns(user_id)

    # Step 5: Analyze patterns for this user.
    analyze_patterns(user_id)

    # Step 6: Update hybrid adaptation preferences.
    update_adaptation_policy(user_id)

    # Step 7: Apply immediate fast learning update.
    if fast_instruction and fast_instruction.strip():
        apply_fast_update(
            user_id,
            task,
            fast_instruction
        )

    # Step 8: Monitor possible preference conflicts.
    monitor_interference()

    # Step 9: Retrieve adapted response instructions.
    instructions = get_response_instructions(
        user_id=user_id,
        task=task,
        task_context=task_context,
        explicit_instruction=explicit_instruction
    )

    print("\n========== SELECTED RESPONSE INSTRUCTIONS ==========")

    for instruction in instructions:
        print("-", instruction)

    print("\n========== MODULE 03 COMPLETED ==========")

    return experience_id


def main():

    print("\n========================================")
    print("   BIO-INSPIRED COGNITIVE AI")
    print("   MODULE 03: LEARNING & ADAPTATION")
    print("========================================")

    user_id = input("\nEnter user ID: ").strip()

    task = input("Enter user's task: ").strip()

    task_context = input(
        "Enter task context "
        "(basic/advanced/programming/general): "
    ).strip().lower()

    strategy = input(
        "Enter AI response strategy: "
    ).strip()

    feedback = input(
        "Enter user's feedback: "
    ).strip()

    outcome = input(
        "Enter interaction outcome: "
    ).strip()

    fast_instruction = input(
        "Enter any immediate instruction "
        "(press Enter to skip): "
    ).strip()

    explicit_instruction = input(
        "Enter explicit instruction for the current response "
        "(press Enter to skip): "
    ).strip()

    
    try:
        run_learning_pipeline(
            user_id=user_id,
            task=task,
            strategy_used=strategy,
            feedback=feedback,
            outcome=outcome,
            fast_instruction=fast_instruction,
            task_context=task_context,
            explicit_instruction=explicit_instruction
        )

    except Exception as error:
        import traceback

        print("\nAn error occurred:", error)
        traceback.print_exc()


if __name__ == "__main__":
    main()
