from flask import Flask, request, render_template, jsonify
import os
import tempfile
from src.stt import transcribe_audio
from src.analysis import correct_grammar, analyze_fluency, vocabulary_richness, analyze_pronunciation, analyze_thinking_skills
from src.scoring import calculate_band_score, score_components
from src.emotion import analyze_confidence
from src.report import PDFReport
from src.questions import load_questions, get_adaptive_questions, load_vocabulary_questions
from src.tutor import load_tips, conduct_pre_test, conduct_post_test, compare_scores
from src.dashboard import update_xp, display_progress_bar, track_sessions
from src.recommender import recommend_based_on_scores
from src.visualization import plot_waveform, plot_spectrogram
from src.chatbot import get_chatbot_response
from src.essay import analyze_essay
import base64
import io
import openai
import random

app = Flask(__name__)

# Global user data (in production, use a database)
user_data = {
    'xp': 0,
    'score_history': [],
    'sessions': []
}

@app.route('/')
def index():
    questions = load_questions()
    return render_template('index_new.html', questions=questions)

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'})

    audio_file = request.files['audio']
    if audio_file.filename == '':
        return jsonify({'error': 'No audio file selected'})

    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
        audio_file.save(temp_file.name)
        temp_path = temp_file.name

    try:
        # Transcribe audio
        transcript = transcribe_audio(temp_path)

        # Analyze text for speech-specific metrics
        corrected, grammar_errors, grammar_strength = correct_grammar(transcript)
        fluency_data = analyze_fluency(transcript, 60)  # Assume 60 seconds for demo
        vocab_strength = vocabulary_richness(transcript)
        pronunciation_strength = analyze_pronunciation(transcript, temp_path)
        thinking_strength = analyze_thinking_skills(transcript, is_speech=True)

        # Analyze audio for confidence
        confidence_strength = analyze_confidence(temp_path)

        # Calculate band score for speech (different components)
        speech_components = {
            'fluency': fluency_data['fluency_strength'],
            'grammar': grammar_strength,
            'vocabulary': vocab_strength,
            'pronunciation': pronunciation_strength,
            'thinking': thinking_strength
        }
        band_score = calculate_band_score(speech_components)

        # Generate recommendations using OpenAI
        recommendations = generate_ai_recommendations(transcript, band_score, grammar_strength, fluency_data['fluency_strength'], vocab_strength, confidence_strength, pronunciation_strength, thinking_strength)

        # Update user data
        user_data['score_history'].append(band_score)
        user_data['xp'] += 10  # Earn 10 XP per analysis
        user_data['sessions'].append({
            'transcript': transcript,
            'score': band_score,
            'timestamp': 'now'
        })

        results = {
            'transcription': transcript,
            'band_score': round(band_score, 1),
            'grammar_strength': f"{grammar_strength}%",
            'fluency_strength': f"{fluency_data['fluency_strength']}%",
            'vocabulary_strength': f"{vocab_strength}%",
            'pronunciation_strength': f"{pronunciation_strength}%",
            'thinking_strength': f"{thinking_strength}%",
            'confidence_strength': f"{confidence_strength}%",
            'detailed_fluency': fluency_data,
            'grammar_errors': grammar_errors,
            'components': speech_components,
            'recommendations': recommendations,
            'xp_earned': 10
        }

        return jsonify(results)

    except Exception as e:
        return jsonify({'error': str(e)})
    finally:
        os.unlink(temp_path)

@app.route('/analyze_essay', methods=['POST'])
def analyze_essay_route():
    data = request.get_json()
    essay_text = data.get('essay', '')

    if not essay_text:
        return jsonify({'error': 'No essay text provided'})

    try:
        results = analyze_essay(essay_text)

        # Generate AI-powered recommendations for essay
        recommendations = generate_ai_essay_recommendations(essay_text, results['band_score'], results.get('vocabulary_richness', 0), results.get('grammar_errors', 0), results['word_count'])

        # Add AI recommendations to results
        results['recommendations'] = recommendations

        # Update user data
        user_data['score_history'].append(results['band_score'])
        user_data['xp'] += 15  # Earn 15 XP for essay analysis
        user_data['sessions'].append({
            'type': 'essay',
            'word_count': results['word_count'],
            'score': results['band_score'],
            'timestamp': 'now'
        })

        results['xp_earned'] = 15
        return jsonify(results)

    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    message = data.get('message', '')

    if not message:
        return jsonify({'error': 'No message provided'})

    try:
        # Add context about user's performance
        context = ""
        if user_data['score_history']:
            avg_score = sum(user_data['score_history']) / len(user_data['score_history'])
            context = f"Your average band score is {avg_score:.1f}. "

        response = get_chatbot_response(message, context)
        return jsonify({'response': response})

    except Exception as e:
        return jsonify({'response': f'Sorry, I encountered an error: {str(e)}'})

@app.route('/get_topics')
def get_topics():
    """
    Returns random topics for speech and essay practice.
    """
    speech_topics = [
        "Describe your favorite hobby and why you enjoy it.",
        "Talk about a memorable event from your childhood.",
        "Discuss the advantages and disadvantages of social media.",
        "Describe a place you would like to visit and why.",
        "Talk about the importance of learning English."
    ]

    essay_topics = [
        "The impact of technology on education.",
        "Advantages and disadvantages of living in a big city.",
        "The importance of environmental protection.",
        "How social media affects young people.",
        "The benefits of learning a second language."
    ]

    import random
    return jsonify({
        'speech_topic': random.choice(speech_topics),
        'essay_topic': random.choice(essay_topics)
    })

@app.route('/vocabulary_assessment', methods=['GET', 'POST'])
def vocabulary_assessment():
    if request.method == 'GET':
        # Get type from query params, default to speech
        vocab_type = request.args.get('type', 'speech')
        questions = load_vocabulary_questions(vocab_type)
        return jsonify({'questions': questions, 'type': vocab_type})

    elif request.method == 'POST':
        # Handle scoring of vocabulary assessment
        data = request.get_json()
        answers = data.get('answers', [])
        vocab_type = data.get('type', 'speech')

        if not answers or len(answers) != 10:
            return jsonify({'error': 'Please provide answers for all 10 questions'})

        # Dynamic scoring based on actual answers (simplified)
        # In a real app, this would check against correct answers
        correct_count = sum(1 for ans in answers if ans and len(ans.strip()) > 0)  # Simple check
        score = min(9.0, 5.0 + (correct_count / 10) * 4.0)

        # Update user data
        user_data['score_history'].append(score)
        user_data['xp'] += 5  # Earn 5 XP for vocabulary assessment
        user_data['sessions'].append({
            'type': f'vocabulary_{vocab_type}',
            'score': score,
            'timestamp': 'now'
        })

        return jsonify({
            'score': round(score, 1),
            'xp_earned': 5,
            'message': f'Your {vocab_type} vocabulary assessment score is {score:.1f}/9.0'
        })

@app.route('/dashboard')
def dashboard():
    return jsonify({
        'xp': user_data['xp'],
        'score_history': user_data['score_history'],
        'sessions': user_data['sessions'][-10:]  # Last 10 sessions
    })

def generate_ai_recommendations(transcript, band_score, grammar_strength, fluency_strength, vocab_strength, confidence_strength, pronunciation_strength, thinking_strength):
    """
    Generate personalized AI recommendations using OpenAI.
    """
    try:
        client = openai.OpenAI()
        prompt = f"""
        As an IELTS speaking tutor, analyze this transcript and provide 3-4 specific, actionable recommendations for improvement.

        Transcript: "{transcript}"
        Current Band Score: {band_score}
        Grammar Strength: {grammar_strength}%
        Fluency Strength: {fluency_strength}%
        Vocabulary Strength: {vocab_strength}%
        Pronunciation Strength: {pronunciation_strength}%
        Thinking Skills Strength: {thinking_strength}%
        Confidence Strength: {confidence_strength}%

        Focus on:
        1. Pronunciation and articulation improvements
        2. Thinking skills and content development
        3. Grammar issues and corrections
        4. Fluency improvements (reduce fillers, better pacing)
        5. Vocabulary enhancement
        6. Confidence building techniques

        Keep recommendations concise and specific. Format as a list.
        """

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.7
        )

        recommendations_text = response.choices[0].message.content.strip()
        # Split into list items
        recommendations = [rec.strip('- •').strip() for rec in recommendations_text.split('\n') if rec.strip()]

        return recommendations[:4]  # Limit to 4 recommendations

    except Exception as e:
        # Fallback recommendations if OpenAI fails
        return [
            "Practice speaking regularly to improve fluency and reduce filler words.",
            "Expand your vocabulary by learning 5 new words daily.",
            "Focus on correct grammar structures, especially tense usage.",
            "Build confidence by recording yourself and reviewing your performance."
        ]

def generate_ai_essay_recommendations(essay_text, band_score, vocab_richness, grammar_errors, word_count):
    """
    Generate AI-powered essay recommendations.
    """
    try:
        client = openai.OpenAI()
        prompt = f"""
        As an IELTS writing tutor, analyze this essay and provide 3-4 specific recommendations for improvement.

        Essay: "{essay_text[:500]}..."  # Truncate for token limits
        Current Band Score: {band_score}
        Word Count: {word_count}
        Grammar Errors: {grammar_errors}
        Vocabulary Richness: {vocab_richness}%

        Focus on:
        1. Essay structure (introduction, body, conclusion)
        2. Grammar and sentence variety
        3. Vocabulary usage and academic language
        4. Content development and coherence

        Keep recommendations concise and actionable. Format as a list.
        """

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.7
        )

        recommendations_text = response.choices[0].message.content.strip()
        recommendations = [rec.strip('- •').strip() for rec in recommendations_text.split('\n') if rec.strip()]

        return recommendations[:4]

    except Exception as e:
        # Fallback recommendations
        return [
            "Improve essay structure with clear introduction, body paragraphs, and conclusion.",
            "Use more varied sentence structures and academic vocabulary.",
            "Develop your ideas more fully with specific examples and explanations.",
            "Check grammar carefully, especially subject-verb agreement and article usage."
        ]

if __name__ == '__main__':
    app.run(debug=True)
