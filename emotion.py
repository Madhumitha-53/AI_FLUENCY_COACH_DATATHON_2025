import librosa
import numpy as np

def analyze_confidence(audio_path):
    """
    Analyzes voice for confidence level based on pitch and energy.
    Returns confidence strength percentage (0-100).
    """
    y, sr = librosa.load(audio_path)

    # Extract pitch (fundamental frequency)
    pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
    pitch_mean = np.mean(pitches[pitches > 0]) if np.any(pitches > 0) else 0

    # Extract energy (RMS)
    energy = librosa.feature.rms(y=y)[0]
    energy_mean = np.mean(energy)

    # Simple confidence score: higher pitch and energy indicate more confidence
    # Normalize: assume pitch 100-200 Hz is confident, energy >0.1 is high
    pitch_score = min(100, max(0, (pitch_mean - 100) / 100 * 100))
    energy_score = min(100, max(0, energy_mean * 1000))  # Scale energy to percentage

    confidence_level = (pitch_score + energy_score) / 2
    return round(confidence_level, 1)
