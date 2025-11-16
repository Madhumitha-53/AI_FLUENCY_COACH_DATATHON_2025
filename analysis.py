import re
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from textblob import TextBlob

# Download necessary NLTK data
nltk.download('punkt')

def correct_grammar(text):
    """
    Corrects grammar in the text using TextBlob.
    Returns corrected text, number of errors, and grammar strength percentage.
    """
    blob = TextBlob(text)
    corrected_text = str(blob.correct())
    # Simplified error detection: count differences
    original_words = text.split()
    corrected_words = corrected_text.split()
    errors = len([w for w in original_words if w not in corrected_words])

    # Calculate grammar strength as percentage (fewer errors = higher score)
    total_words = len(original_words)
    if total_words == 0:
        grammar_strength = 100.0
    else:
        # Assume max 1 error per 10 words for perfect score
        max_expected_errors = max(1, total_words // 10)
        error_penalty = min(errors / max_expected_errors, 1.0)
        grammar_strength = max(0, (1 - error_penalty) * 100)

    return corrected_text, errors, round(grammar_strength, 1)

def analyze_fluency(text, audio_duration):
    """
    Analyzes fluency: WPM, filler words, pauses (simplified).
    Returns fluency metrics with strength percentages.
    Assumes audio_duration in seconds.
    """
    words = word_tokenize(text)
    word_count = len(words)
    wpm = word_count / (audio_duration / 60) if audio_duration > 0 else 0

    fillers = ['uh', 'um', 'like', 'you know', 'so', 'well']
    filler_count = sum(1 for word in words if word.lower() in fillers)

    # Simple pause detection: count sentences as proxy for pauses
    sentences = sent_tokenize(text)
    avg_words_per_sentence = word_count / len(sentences) if sentences else 0

    # Calculate fluency strength (higher WPM and fewer fillers = better)
    wpm_score = min(100, (wpm / 150) * 100)  # 150 WPM as excellent
    filler_penalty = min(filler_count * 5, 50)  # Each filler reduces score by 5%
    fluency_strength = max(0, wpm_score - filler_penalty)

    return {
        'wpm': round(wpm, 1),
        'filler_count': filler_count,
        'avg_words_per_sentence': round(avg_words_per_sentence, 1),
        'fluency_strength': round(fluency_strength, 1)
    }

def vocabulary_richness(text):
    """
    Calculates vocabulary richness using unique words ratio and returns strength percentage.
    """
    words = word_tokenize(text.lower())
    unique_words = set(words)
    richness = len(unique_words) / len(words) if words else 0

    # Convert to percentage (higher richness = better vocabulary)
    vocabulary_strength = min(100, richness * 100)
    return round(vocabulary_strength, 1)

def analyze_pronunciation(text, audio_path=None):
    """
    Analyzes pronunciation quality based on text complexity and patterns.
    Returns pronunciation strength percentage.
    """
    # Simplified pronunciation analysis based on text features
    words = word_tokenize(text.lower())

    # Check for difficult sounds/phonemes
    difficult_sounds = ['th', 'r', 'v', 'w', 'sh', 'ch', 'ng']
    difficult_words = sum(1 for word in words if any(sound in word for sound in difficult_sounds))

    # Check for long words (potentially harder to pronounce)
    long_words = sum(1 for word in words if len(word) > 6)

    # Calculate pronunciation difficulty score
    total_words = len(words)
    if total_words == 0:
        return 70.0  # Default good score

    difficulty_ratio = (difficult_words + long_words) / total_words
    # Lower difficulty = higher pronunciation score
    pronunciation_strength = max(30, 100 - (difficulty_ratio * 50))

    return round(pronunciation_strength, 1)

def analyze_thinking_skills(text, is_speech=True):
    """
    Analyzes thinking skills based on content structure, coherence, and development.
    Returns thinking skills strength percentage.
    """
    sentences = sent_tokenize(text)
    words = word_tokenize(text.lower())

    if not sentences:
        return 30.0

    # Structure analysis
    avg_sentence_length = len(words) / len(sentences)

    # Coherence indicators
    transition_words = ['however', 'therefore', 'moreover', 'furthermore', 'consequently',
                       'additionally', 'similarly', 'in contrast', 'on the other hand',
                       'firstly', 'secondly', 'finally', 'in conclusion']

    transitions_found = sum(1 for word in words if word in transition_words)

    # Development indicators (examples, explanations)
    development_indicators = ['for example', 'such as', 'because', 'since', 'due to',
                             'as a result', 'this means', 'in other words']

    development_found = sum(1 for phrase in development_indicators
                           if phrase in text.lower())

    # Calculate thinking skills score
    structure_score = min(40, avg_sentence_length * 2)  # Varied sentence length
    coherence_score = min(30, transitions_found * 5)    # Use of transitions
    development_score = min(30, development_found * 10) # Examples and explanations

    total_score = structure_score + coherence_score + development_score

    # Adjust for speech vs essay expectations
    if is_speech:
        # Speech allows more flexibility
        thinking_strength = min(100, total_score + 20)
    else:
        # Essay requires more structure
        thinking_strength = min(100, total_score + 10)

    return round(max(20, thinking_strength), 1)
