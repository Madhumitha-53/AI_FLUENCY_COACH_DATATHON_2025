from src.analysis import correct_grammar, vocabulary_richness, analyze_thinking_skills
from src.scoring import calculate_band_score, score_components
import re

def analyze_essay(essay_text):
    """
    Analyze essay text for grammar, vocabulary, structure, and provide scoring.
    Returns detailed analysis and band score.
    """
    if not essay_text.strip():
        return {"error": "Essay text is empty"}

    # Grammar analysis
    corrected_text, grammar_errors, grammar_strength = correct_grammar(essay_text)

    # Vocabulary analysis
    vocab_richness = vocabulary_richness(essay_text)

    # Structure analysis (basic)
    sentences = re.split(r'[.!?]+', essay_text)
    sentences = [s.strip() for s in sentences if s.strip()]
    avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0

    # Word count
    words = essay_text.split()
    word_count = len(words)

    # Thinking skills analysis for essays
    thinking_strength = analyze_thinking_skills(essay_text, is_speech=False)

    # Essay-specific scoring components with dynamic analysis
    # Grammar score based on error rate
    grammar_score = max(1, 9 - (grammar_errors / max(1, word_count / 50)) * 2)

    # Vocabulary score based on richness and diversity
    vocab_score = min(9, 4 + vocab_richness * 5)

    # Thinking skills score (structure, coherence, development)
    thinking_score = min(9, thinking_strength / 10)

    # Content score based on word count and development
    content_score = min(9, 2 + (word_count / 250) * 4 + (vocab_richness * 3))

    essay_components = {
        'grammar': grammar_score,
        'vocabulary': vocab_score,
        'thinking': thinking_score,
        'content': content_score,
        'pronunciation': 7.0  # N/A for essays
    }

    # Calculate overall band score
    band_score = calculate_band_score(essay_components)

    return {
        'word_count': word_count,
        'sentence_count': len(sentences),
        'avg_sentence_length': avg_sentence_length,
        'grammar_errors': grammar_errors,
        'vocabulary_richness': vocab_richness,
        'thinking_strength': thinking_strength,
        'corrected_text': corrected_text,
        'components': essay_components,
        'band_score': band_score
    }
