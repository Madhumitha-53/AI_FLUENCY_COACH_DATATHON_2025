import json

def load_tips():
    """
    Loads tips from JSON file.
    """
    with open('data/tips.json', 'r') as f:
        return json.load(f)

def conduct_pre_test(questions):
    """
    Simulates pre-test: returns questions for user to answer.
    In real app, this would be interactive.
    """
    return questions

def conduct_post_test(questions):
    """
    Simulates post-test.
    """
    return questions

def compare_scores(pre_score, post_score):
    """
    Compares pre and post test scores.
    Returns improvement message.
    """
    improvement = post_score - pre_score
    if improvement > 0:
        msg = f"Great improvement! You scored {improvement:.1f} points higher."
    elif improvement == 0:
        msg = "Your score remained the same. Keep practicing!"
    else:
        msg = f"Your score decreased by {abs(improvement):.1f} points. Focus on weak areas."
    return msg
