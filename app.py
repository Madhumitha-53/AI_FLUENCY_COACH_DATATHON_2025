from flask import Flask, request, render_template, redirect, url_for
import tempfile
import os
import base64
import sys
sys.path.append(os.path.dirname(__file__))
from src.stt import transcribe_audio
from src.analysis import correct_grammar, analyze_fluency, vocabulary_richness
from src.scoring import calculate_band_score, score_components
from src.emotion import analyze_confidence
from src.questions import get_adaptive_questions
from src.recommender import recommend_based_on_scores
from src.visualization import plot_waveform, plot_spectrogram

app = Flask(__name__)

# Global session data (in real app, use database)
user_data = {
    'xp': 0,
    'sessions': [],
    'score_history': []
}

@app.route('/', methods=['GET', 'POST'])
def index():
    questions, _ = get_adaptive_questions(user_data['score_history'])
    results = None

    if request.method == 'POST':
        audio_file = request.files['audio']
        if audio_file:
            # Save temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(audio_file.filename)[1]) as tmp:
                tmp.write(audio_file.read())
                audio_path = tmp.name

            # Assume audio duration
            audio_duration = 60  # Placeholder

            # Process
            transcript = transcribe_audio(audio_path)
            corrected_text, grammar_errors = correct_grammar(transcript)
            fluency = analyze_fluency(transcript, audio_duration)
            vocab_richness = vocabulary_richness(transcript)
            confidence = analyze_confidence(audio_path)

            # Scoring
            fluency_score, grammar_score, pron_score, conf_score = score_components(
                {'fluency': fluency, 'grammar': {'errors': grammar_errors}, 'vocabulary_richness': vocab_richness},
                {'confidence_level': confidence}
            )
            band_score = calculate_band_score(fluency_score, grammar_score, pron_score, conf_score)

            # Update user data
            user_data['xp'] += int(band_score * 10)
            user_data['sessions'].append({'score': band_score, 'transcript': transcript})
            user_data['score_history'].append(band_score)

            # Recommendations
            recs = recommend_based_on_scores(fluency_score, grammar_score, pron_score, conf_score)

            # Visualizations
            waveform_buf = plot_waveform(audio_path)
            spectrogram_buf = plot_spectrogram(audio_path)
            waveform_b64 = base64.b64encode(waveform_buf.getvalue()).decode('utf-8')
            spectrogram_b64 = base64.b64encode(spectrogram_buf.getvalue()).decode('utf-8')

            results = {
                'transcript': transcript,
                'corrected': corrected_text,
                'band_score': band_score,
                'fluency_score': f"{fluency_score:.1f}",
                'grammar_score': f"{grammar_score:.1f}",
                'pron_score': f"{pron_score:.1f}",
                'conf_score': f"{conf_score:.1f}",
                'recommendations': recs,
                'waveform': waveform_b64,
                'spectrogram': spectrogram_b64
            }

            # Clean up
            os.unlink(audio_path)

    return render_template('index.html', questions=questions, results=results)

if __name__ == '__main__':
    app.run(debug=True)
