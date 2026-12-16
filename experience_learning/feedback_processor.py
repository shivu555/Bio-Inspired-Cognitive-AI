
from database.connection import get_connection


def classify_feedback(feedback):
    """
    Classify feedback using simple keyword rules.
    """

    if not feedback or not feedback.strip():
        return "neutral"

    text = feedback.lower().strip()

    positive_words = [
        "good", "great", "excellent", "helpful",
        "understood", "clear", "useful",
        "perfect", "thanks", "thank you", "positive"
    ]

    negative_words = [
        "bad", "poor", "confusing", "wrong",
        "difficult", "unclear", "useless",
        "didn't understand", "not helpful",
        "negative", "disappointed"
    ]

    positive_score = sum(
        1 for word in positive_words if word in text
    )

    negative_score = sum(
        1 for word in negative_words if word in text
    )

    if negative_score > positive_score:
        return "negative"

    if positive_score > negative_score:
        return "positive"

    return "neutral"


def process_feedback(experience_id):
    """
    Read stored feedback, classify it,
    and save its category in the database.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT feedback
        FROM learning_experiences
        WHERE experience_id = ?
    """, (experience_id,))

    record = cursor.fetchone()

    if record is None:
        connection.close()
        print("Experience not found.")
        return

    feedback = record["feedback"]
    feedback_type = classify_feedback(feedback)

    cursor.execute("""
        UPDATE learning_experiences
        SET feedback_type = ?
        WHERE experience_id = ?
    """, (feedback_type, experience_id))

    connection.commit()
    connection.close()

    print("Feedback processed successfully!")
    print("Feedback category:", feedback_type)


# if __name__ == "__main__":
#     process_feedback(1)
if __name__ == "__main__":
    process_feedback(2)
    process_feedback(7)
    