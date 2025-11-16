from src.tutor import load_tips

def recommend_based_on_scores(fluency, grammar, pronunciation, confidence):
    """
    Recommends tips based on lowest scores.
    """
    scores = {
        'fluency': fluency,
        'grammar': grammar,
        'pronunciation': pronunciation,
        'confidence': confidence
    }
    lowest = min(scores, key=scores.get)
    tips_data = load_tips()
    category = tips_data.get(lowest, {})
    recommendations = category.get('tips', []) + category.get('links', [])
    return recommendations
