import random
import re
import openai

# Global conversation state (in production, use database)
conversation_state = {
    'mode': 'general',  # 'general', 'speaking_practice', 'essay_writing', 'vocabulary_practice'
    'speaking_topic': None,
    'essay_topic': None,
    'step': 0,
    'user_responses': []
}

def get_chatbot_response(user_message, context=""):
    """
    Get response from a local, intelligent chatbot for tutoring functionality.
    Now includes interactive speaking and essay practice modes.
    Provides detailed, helpful responses like a human tutor.
    Context can include previous conversation or user performance data.
    """
    global conversation_state

    # Convert to lowercase for matching
    message = user_message.lower()

    # Handle mode switching commands
    if 'start speaking practice' in message or 'practice speaking' in message:
        conversation_state['mode'] = 'speaking_practice'
        conversation_state['step'] = 0
        speaking_topics = [
            "Describe your favorite hobby and why you enjoy it.",
            "Talk about a memorable event from your childhood.",
            "Discuss the advantages and disadvantages of social media.",
            "Describe a place you would like to visit and why.",
            "Talk about the importance of learning English."
        ]
        conversation_state['speaking_topic'] = random.choice(speaking_topics)
        return f"🎤 Let's start speaking practice!\n\nYour topic: **{conversation_state['speaking_topic']}**\n\nPlease record yourself speaking about this topic for 1-2 minutes, then upload the audio file using the speech analysis feature above. I'll provide detailed feedback on your fluency, grammar, vocabulary, and confidence!\n\n💡 Tips:\n• Speak naturally and clearly\n• Use the full time available\n• Include examples and reasons\n• Don't worry about small mistakes"

    elif 'start essay writing' in message or 'write essay' in message or 'practice writing' in message:
        conversation_state['mode'] = 'essay_writing'
        conversation_state['step'] = 0
        essay_topics = [
            "The impact of technology on education.",
            "Advantages and disadvantages of living in a big city.",
            "The importance of environmental protection.",
            "How social media affects young people.",
            "The benefits of learning a second language."
        ]
        conversation_state['essay_topic'] = random.choice(essay_topics)
        return f"✍️ Let's practice essay writing!\n\nYour topic: **{conversation_state['essay_topic']}**\n\nPlease write an essay of 250-300 words on this topic using the essay analysis box above. I'll provide detailed feedback on:\n• Grammar strength\n• Vocabulary richness\n• Essay structure\n• Overall band score\n\n📝 Structure tips:\n• Introduction (2-3 sentences)\n• Body paragraphs (2-3 paragraphs with examples)\n• Conclusion (1-2 sentences)\n\n⏰ Take your time and write thoughtfully!"

    elif 'vocabulary practice' in message or 'practice vocabulary' in message:
        conversation_state['mode'] = 'vocabulary_practice'
        vocab_questions = [
            "What is a synonym for 'happy'? (joyful, sad, angry)",
            "What does 'ubiquitous' mean? (everywhere, rare, expensive)",
            "Choose the correct word: The weather is ___ today. (good, well, nice)",
            "What is the opposite of 'generous'? (selfish, kind, helpful)",
            "Complete: She has a ___ of books. (collection, collect, collecting)"
        ]
        question = random.choice(vocab_questions)
        return f"📚 Let's practice vocabulary!\n\nQuestion: **{question}**\n\nType your answer and I'll check it. We can do several questions to build your word knowledge!"

    elif 'stop' in message or 'end practice' in message or 'back to general' in message:
        conversation_state['mode'] = 'general'
        conversation_state['step'] = 0
        return "✅ Practice session ended. What else would you like to work on? I can help with speaking practice, essay writing, vocabulary, grammar tips, or general English learning advice."

    # Handle responses based on current mode
    if conversation_state['mode'] == 'speaking_practice':
        return handle_speaking_practice(message, context)

    elif conversation_state['mode'] == 'essay_writing':
        return handle_essay_writing(message, context)

    elif conversation_state['mode'] == 'vocabulary_practice':
        return handle_vocabulary_practice(message, context)

    # General mode responses
    # Advanced keyword detection with more comprehensive responses
    responses = {
        'hello': [
            "Hello! I'm your AI English tutor. I'm here to help you improve your English fluency for IELTS/TOEFL exams. What would you like to work on today?\n\n💡 Quick options:\n• Type 'start speaking practice' for speech exercises\n• Type 'start essay writing' for writing practice\n• Type 'vocabulary practice' for word building\n• Or just ask me any question!",
            "Hi there! Welcome to your English learning journey. I can help with speaking, writing, grammar, vocabulary, and pronunciation. How can I assist you?\n\n🚀 Try these commands:\n• 'practice speaking' - Start speech practice\n• 'write essay' - Essay writing exercise\n• 'vocabulary practice' - Word learning\n• Ask me anything about English!"
        ],
        'help': [
            "I can help you with:\n• 🎤 **Speaking practice** - Record and get feedback\n• ✍️ **Writing essays** - Guided essay practice\n• 📚 **Vocabulary building** - Word learning exercises\n• 📊 **Progress tracking** - Monitor your improvement\n• 💬 **General advice** - Tips and strategies\n\nWhat specific area interests you?",
            "As your AI tutor, I provide:\n- Personalized feedback on your English\n- Interactive practice exercises\n- Tips for exam preparation\n- Motivation and encouragement\n\nTry: 'start speaking practice', 'write essay', or 'vocabulary practice'"
        ],
        'grammar': [
            "Grammar is crucial for clear communication! Focus on:\n• Subject-verb agreement (He goes vs They go)\n• Tense consistency (Present vs Past)\n• Article usage (a/an/the)\n• Sentence structure variety\nTry writing 5 sentences daily focusing on one grammar point. Which area do you struggle with most?",
            "Strong grammar shows professionalism. Key areas:\n• Verb tenses (Present Simple/Continuous/Perfect)\n• Conditional sentences (If I were...)\n• Passive voice construction\n• Relative clauses\nPractice tip: Read English news and identify grammar patterns. What grammar topic confuses you?"
        ],
        'vocabulary': [
            "Vocabulary building is essential! Strategies:\n• Learn 5-10 new words daily with context\n• Use flashcards with example sentences\n• Read widely (news, novels, academic articles)\n• Learn word families (happy, happiness, happily)\n• Practice collocations (make a decision, take a photo)\nWhat's your current vocabulary learning method?",
            "Rich vocabulary impresses examiners! Try:\n• Thematic learning (business, academic, everyday)\n• Synonyms and antonyms practice\n• Idioms and phrasal verbs\n• Academic vocabulary for essays\n• Pronunciation practice for new words\nHow many new words do you learn per week?"
        ],
        'speaking': [
            "Speaking fluency comes with practice! Tips:\n• Record yourself daily and listen for improvement\n• Practice pronunciation of difficult sounds\n• Use filler words strategically (well, actually, you know)\n• Focus on intonation and stress patterns\n• Join conversation exchanges or language meetups\n• Speak about familiar topics first\nHow much speaking practice do you do weekly?",
            "Confidence in speaking develops gradually:\n• Start with short responses, build to longer ones\n• Practice common IELTS topics\n• Work on natural speech rhythm\n• Learn to paraphrase when you forget words\n• Use body language effectively\nWhat's your biggest speaking challenge?"
        ],
        'writing': [
            "Writing skills improve with structure! IELTS writing:\n• Task 1: Describe data, processes, maps (150 words)\n• Task 2: Opinion essay (250 words)\nStructure: Introduction → Body paragraphs → Conclusion\nUse varied vocabulary and complex sentences\nPlan for 40 minutes total\nWhat writing task do you find most difficult?",
            "Academic writing requires precision:\n• Clear thesis statements\n• Topic sentences for each paragraph\n• Supporting evidence and examples\n• Cohesive devices (however, therefore, moreover)\n• Formal language and tone\nPractice tip: Analyze model essays and identify techniques\nWhich writing skill needs most improvement?"
        ],
        'score': [
            "Your progress is what matters most! Focus on:\n• Consistent daily practice\n• Identifying weak areas\n• Setting achievable goals\n• Celebrating small improvements\n• Learning from mistakes\nRemember, improvement takes time. What's one area you're proud of improving?",
            "Scoring well requires strategy:\n• Understand assessment criteria\n• Practice under timed conditions\n• Learn from feedback\n• Focus on high-impact areas\n• Build confidence through preparation\nWhat score are you aiming for?"
        ],
        'tips': [
            "Daily practice tips:\n• 15 minutes reading English news\n• 10 minutes vocabulary flashcards\n• 20 minutes speaking practice\n• 30 minutes writing exercises\n• Watch English shows with subtitles\n• Listen to podcasts for natural speech\nConsistency beats intensity!",
            "Advanced learning strategies:\n• Shadow native speakers\n• Keep a language journal\n• Teach concepts to others\n• Use spaced repetition for vocabulary\n• Join English learning communities\n• Set specific, measurable goals\nWhat's your favorite learning method?"
        ],
        'bye': [
            "Keep practicing! Remember: 'The beautiful thing about learning is that no one can take it away from you.' - B.B. King\nSee you next time!",
            "Goodbye! Your dedication to learning English will pay off. Keep up the excellent work!\nRemember to practice daily. 👋"
        ]
    }

    # Check for keywords in the message
    for keyword, resps in responses.items():
        if keyword in message:
            response = random.choice(resps)
            if context and not context in response:
                response += f"\n\n{context}"
            return response

    # Handle questions specifically with OpenAI
    if '?' in message or 'what' in message or 'how' in message or 'why' in message:
        try:
            client = openai.OpenAI()
            prompt = f"""
            You are an expert IELTS English tutor. Answer this student's question helpfully and encouragingly.

            Student question: "{user_message}"
            Student context: {context}

            Guidelines:
            - Provide specific, actionable advice
            - Keep responses conversational but professional
            - If about English learning, give practical tips
            - Keep responses under 200 words
            - End with a question to continue the conversation when appropriate
            - Be encouraging and supportive

            Respond naturally as a tutor would.
            """

            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=250,
                temperature=0.8
            )

            ai_response = response.choices[0].message.content.strip()

            # Add command hints if relevant
            if any(word in user_message.lower() for word in ['practice', 'learn', 'improve', 'study']):
                ai_response += "\n\n💡 Try: 'start speaking practice', 'write essay', or 'vocabulary practice'"

            return ai_response

        except Exception as e:
            # Fallback to rule-based responses
            question_responses = [
                "That's a great question! Let me help you with that.\n\n",
                "Excellent question! Here's what I recommend:\n\n",
                "Good thinking! Let me explain:\n\n",
                "I'm glad you asked! Here's the answer:\n\n"
            ]
            base_response = random.choice(question_responses)

            # Provide specific advice based on question content
            if 'ielts' in message or 'toefl' in message:
                base_response += "For IELTS/TOEFL preparation:\n• Practice all four skills equally\n• Take full practice tests\n• Focus on time management\n• Learn test-specific strategies\n• Build confidence through practice\n\nWhat specific aspect would you like help with?"
            elif 'pronunciation' in message:
                base_response += "Pronunciation improvement:\n• Record yourself and compare with natives\n• Practice difficult sounds (/θ/, /ð/, /r/)\n• Focus on word stress and intonation\n• Use tongue twisters for practice\n• Listen and repeat after native speakers\n\nWhich sounds do you find challenging?"
            elif 'motivation' in message or 'stuck' in message:
                base_response += "Staying motivated is key!\n• Set small daily goals\n• Track your progress\n• Reward yourself for achievements\n• Join study groups\n• Remember why you started\n• Focus on the journey, not just the destination\n\nWhat's one small win you've had recently?"
            else:
                base_response += "I'm here to help with your English learning journey. Whether it's grammar, vocabulary, speaking, writing, or test preparation, I can provide guidance and practice tips.\n\nWhat specific area would you like to explore?"

            if context and not context in base_response:
                base_response += f"\n\n{context}"
            return base_response

    # Default intelligent responses
    default_responses = [
        "That's interesting! Tell me more about what you're working on. I can provide specific tips and strategies to help you improve.\n\n💡 Try: 'start speaking practice', 'write essay', or 'vocabulary practice'",
        "I understand you're dedicated to learning English. What specific challenge are you facing right now? I can offer targeted advice.\n\n🚀 Quick commands: 'practice speaking', 'essay writing', 'vocabulary practice'",
        "Great to hear from you! As your AI tutor, I'm here to support your English learning journey. What would you like to focus on today?\n\n📚 Available: Speaking practice, Essay writing, Vocabulary exercises",
        "Practice and consistency are key to improvement! What area of English would you like help with? I can provide detailed guidance and exercises.\n\n🎯 Try these: 'speaking practice', 'write essay', 'vocabulary'",
        "I'm impressed by your commitment to learning! Let's make the most of our time together. What specific skill or topic interests you?\n\n⚡ Commands: 'start speaking', 'essay practice', 'vocab practice'"
    ]

    response = random.choice(default_responses)
    if context and not context in response:
        response += f"\n\n{context}"
    return response

def handle_speaking_practice(message, context):
    """Handle speaking practice mode interactions"""
    if conversation_state['step'] == 0:
        # Just gave topic, waiting for user to practice
        conversation_state['step'] = 1
        return f"Perfect! Now use the speech analysis feature above to record yourself speaking about: **{conversation_state['speaking_topic']}**\n\nAfter you upload and analyze your audio, come back here and tell me how it went, or type 'stop' to end practice."

    elif 'done' in message or 'finished' in message or 'analyzed' in message:
        conversation_state['step'] = 2
        return "Excellent work! 🎉\n\nHow did the speaking practice go? Did you notice any improvements in your fluency or confidence?\n\n💡 Next steps:\n• Review your analysis results above\n• Note areas for improvement\n• Try another topic with 'start speaking practice'\n• Or switch to essay writing with 'write essay'\n\nWhat would you like to do next?"

    else:
        return "Remember to use the speech analysis feature above to record and analyze your speaking!\n\nYour current topic: **" + conversation_state['speaking_topic'] + "**\n\nType 'done' when you've completed the analysis, or 'stop' to end practice."

def handle_essay_writing(message, context):
    """Handle essay writing mode interactions"""
    if conversation_state['step'] == 0:
        # Just gave topic, waiting for user to write
        conversation_state['step'] = 1
        return f"Take your time to write a thoughtful essay!\n\nTopic reminder: **{conversation_state['essay_topic']}**\n\nUse the essay analysis box above when you're ready. Aim for 250-300 words with clear structure.\n\nType 'done' when you've submitted your essay for analysis."

    elif 'done' in message or 'finished' in message or 'submitted' in message:
        conversation_state['step'] = 2
        return "Great job writing! 📝\n\nCheck your analysis results above for detailed feedback on grammar, vocabulary, and structure.\n\n🔍 What did you learn from the feedback?\n\n🚀 Ready for more practice?\n• 'start speaking practice' for speech work\n• 'write essay' for another writing topic\n• 'vocabulary practice' for word building\n\nWhat's next?"

    else:
        return "Use the essay analysis feature above to write and analyze your essay!\n\nTopic: **" + conversation_state['essay_topic'] + "**\n\nRemember the structure: Introduction → Body paragraphs → Conclusion\n\nType 'done' when you've completed the analysis."

def handle_vocabulary_practice(message, context):
    """Handle vocabulary practice mode interactions"""
    vocab_answers = {
        "joyful": "Correct! 'Joyful' is a synonym for happy.",
        "everywhere": "Correct! 'Ubiquitous' means present everywhere.",
        "good": "Correct! We use 'good' to describe the weather.",
        "selfish": "Correct! 'Selfish' is the opposite of generous.",
        "collection": "Correct! 'Collection' is the noun form."
    }

    # Simple check - in real app, this would be more sophisticated
    user_answer = message.strip().lower()
    correct_found = False

    for correct_ans, feedback in vocab_answers.items():
        if correct_ans in user_answer:
            correct_found = True
            response = f"✅ {feedback}\n\nGreat work! Keep building your vocabulary.\n\nWant another question? Just type 'vocabulary practice' again!\nOr try 'start speaking practice' or 'write essay' for other skills."
            break

    if not correct_found:
        response = "🤔 Not quite right. Let me give you a hint and try again!\n\n" + random.choice(list(vocab_answers.values())) + "\n\nOr type 'vocabulary practice' for a new question."

    return response
