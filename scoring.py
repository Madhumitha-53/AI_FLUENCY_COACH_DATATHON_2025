def calculate_band_score(components):
    """
    Calculates a rule-based band score (0-9) based on weighted components.
    Accepts either individual scores or a components dictionary.
    """
    if isinstance(components, dict):
        # Handle components dictionary (for essays)
        fluency_score = components.get('fluency', 0)
        grammar_score = components.get('grammar', 0)
        pronunciation_score = components.get('pronunciation', 0)
        confidence_score = components.get('confidence', 0)
        vocabulary_score = components.get('vocabulary', 0)
        structure_score = components.get('structure', 0)
        content_score = components.get('content', 0)

        # For essays, adjust weights: grammar 25%, vocabulary 20%, structure 20%, content 20%, fluency 10%, pronunciation 5%
        total_score = (grammar_score * 0.25 + vocabulary_score * 0.20 + structure_score * 0.20 +
                      content_score * 0.20 + fluency_score * 0.10 + pronunciation_score * 0.05)
    else:
        # Handle individual scores (for speech)
        fluency_score, grammar_score, pronunciation_score, confidence_score = components
        total_score = (fluency_score * 0.3 + grammar_score * 0.3 +
                      pronunciation_score * 0.2 + confidence_score * 0.2)

    # Normalize to 0-9 scale
    band_score = min(9, max(0, total_score))
    return round(band_score, 1)

def score_components(analysis_results, emotion_results):
    """
    Scores individual components based on analysis.
    Simplified scoring logic.
    """
    # Fluency: based on WPM (ideal 120-150), fillers (lower better)
    wpm = analysis_results['fluency']['wpm']
    fillers = analysis_results['fluency']['filler_count']
    fluency = min(9, max(0, (wpm / 150) * 9 - (fillers / 10)))

    # Grammar: based on error count (lower better)
    grammar_errors = len(analysis_results['grammar']['errors'])
    grammar = max(0, 9 - grammar_errors)

    # Pronunciation: placeholder, assume average for now
    pronunciation = 6.0  # Can be improved with actual pronunciation analysis

    # Confidence: based on emotion/energy
    confidence = emotion_results['confidence_level']

    return fluency, grammar, pronunciation, confidence
