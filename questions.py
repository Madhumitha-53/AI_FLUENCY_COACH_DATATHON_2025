import json
import random

def load_questions():
    """
    Loads questions from JSON file.
    """
    with open('data/questions.json', 'r') as f:
        return json.load(f)

def load_vocabulary_questions(type="speech"):
    """
    Loads vocabulary questions from JSON file.
    Type can be 'speech' or 'essay' for different question sets.
    """
    questions = load_questions()
    key = f"vocabulary_{type}"
    return questions.get(key, questions.get('vocabulary', []))

def get_adaptive_questions(user_score_history, num_questions=15):
    """
    Get adaptive questions (10-15) based on user's score history.
    Adjusts difficulty dynamically based on performance.
    """
    questions = load_questions()
    if not user_score_history:
        # Start with medium difficulty
        return random.sample(questions['medium'], min(num_questions, len(questions['medium']))), 'medium'

    # More sophisticated adaptive logic
    recent_scores = user_score_history[-3:]  # Last 3 scores
    avg_score = sum(recent_scores) / len(recent_scores)

    if avg_score >= 7.5:
        difficulty = 'hard'
        num_questions = min(num_questions, len(questions.get('hard', [])))
    elif avg_score >= 6.0:
        difficulty = 'medium'
        num_questions = min(num_questions, len(questions.get('medium', [])))
    else:
        difficulty = 'easy'
        num_questions = min(num_questions, len(questions.get('easy', [])))

    available_questions = questions.get(difficulty, questions['medium'])
    selected_questions = random.sample(available_questions, min(num_questions, len(available_questions)))

    # If we need more questions, add from adjacent difficulty
    if len(selected_questions) < num_questions:
        remaining = num_questions - len(selected_questions)
        if difficulty == 'hard':
            adjacent = questions.get('medium', [])
        elif difficulty == 'medium':
            adjacent = questions.get('hard', []) + questions.get('easy', [])
        else:
            adjacent = questions.get('medium', [])

        if adjacent:
            additional = random.sample(adjacent, min(remaining, len(adjacent)))
            selected_questions.extend(additional)

    return selected_questions, difficulty
