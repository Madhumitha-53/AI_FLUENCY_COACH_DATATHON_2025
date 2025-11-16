import streamlit as st

def update_xp(current_xp, session_score):
    """
    Updates XP based on session score.
    """
    xp_gain = int(session_score * 10)  # 10 XP per band point
    return current_xp + xp_gain

def display_progress_bar(progress_percentage):
    """
    Displays a progress bar in Streamlit.
    """
    st.progress(progress_percentage / 100)

def track_sessions(sessions):
    """
    Tracks user sessions (list of dicts with scores, etc.).
    Returns average score, total sessions.
    """
    if not sessions:
        return 0, 0
    avg_score = sum(s['score'] for s in sessions) / len(sessions)
    return avg_score, len(sessions)
