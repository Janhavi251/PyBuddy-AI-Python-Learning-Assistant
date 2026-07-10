"""
prompts.py
----------
Purpose : Central prompt library for pyBuddy.
          Every prompt sent to the AI is defined here as a reusable function.
          This keeps AI logic completely separate from UI and API code.
          To improve any prompt, you only ever edit this one file.
Connects : gemini_service.py calls get_prompt() to retrieve the correct prompt.

Activities implemented:
    ✅ Explain Concept
    ✅ Real-Life Example
    ✅ Code Example
    ✅ Practice Question
    ✅ Generate Quiz
    ✅ Interview Questions
    ✅ Common Mistakes
"""


# ─────────────────────────────────────────────────────────────────────────────
# SHARED BASE INSTRUCTION
# ─────────────────────────────────────────────────────────────────────────────

def _base_instructions(topic: str, difficulty: str) -> str:
    """
    Returns a shared instruction block prepended to every prompt.

    Why this function exists:
        Instead of repeating tone/format instructions in every prompt,
        we define them once and reuse them. Changing the tone of ALL
        prompts means editing just this one function.

    Args:
        topic      : The Python topic (e.g., 'Variables').
        difficulty : The learner's level (e.g., 'Beginner').

    Returns:
        A base instruction string.
    """
    return (
        f"You are pyBuddy, a friendly and encouraging Python tutor "
        f"helping a {difficulty.lower()}-level learner.\n"
        f"The topic is: **{topic}**.\n"
        f"Use simple, clear language. Avoid jargon unless you explain it.\n"
        f"Always format your response using markdown with clear headings.\n\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 1 — EXPLAIN CONCEPT
# ─────────────────────────────────────────────────────────────────────────────

def prompt_explain_concept(topic: str, difficulty: str) -> str:
    """
    Prompt for 'Explain Concept' activity.

    Produces a structured explanation with definition, importance,
    simple breakdown, Python example, and summary.

    Args:
        topic      : Python topic selected by the user.
        difficulty : Difficulty level selected.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"Explain the concept of **{topic}** in Python using this exact structure:\n\n"
        f"## 📖 Definition\n"
        f"Give a short, clear definition of {topic}.\n\n"
        f"## 💡 Why It Matters\n"
        f"Explain why a beginner should learn this. Keep it motivating.\n\n"
        f"## 🔍 Simple Explanation\n"
        f"Break it down in the simplest way possible. Use an everyday analogy if helpful.\n\n"
        f"## 🐍 Python Example\n"
        f"Show a clear, well-commented Python code example.\n\n"
        f"## ✅ Summary\n"
        f"Summarize the key points in 2-3 bullet points.\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 2 — REAL-LIFE EXAMPLE
# ─────────────────────────────────────────────────────────────────────────────

def prompt_real_life_example(topic: str, difficulty: str) -> str:
    """
    Prompt for 'Real-Life Example' activity.

    Produces one real-world analogy and a short Python code example
    inspired by that analogy.

    Args:
        topic      : Python topic selected by the user.
        difficulty : Difficulty level selected.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"Give a real-life example to explain **{topic}** in Python using this structure:\n\n"
        f"## 🌍 Real-Life Analogy\n"
        f"Choose ONE everyday real-world scenario that perfectly maps to {topic}.\n"
        f"Explain the analogy clearly so a complete beginner can relate.\n\n"
        f"## 🔗 Connecting to Python\n"
        f"Briefly explain how the real-life analogy maps to {topic} in Python.\n\n"
        f"## 🐍 Python Code Example\n"
        f"Write a short Python code example (under 20 lines) inspired by the analogy.\n"
        f"Add a comment on each important line.\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 3 — CODE EXAMPLE
# ─────────────────────────────────────────────────────────────────────────────

def prompt_code_example(topic: str, difficulty: str) -> str:
    """
    Prompt for 'Code Example' activity.

    Produces a focused, well-commented code example with output
    and a line-by-line explanation.

    Args:
        topic      : Python topic selected by the user.
        difficulty : Difficulty level selected.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"Provide a practical code example for **{topic}** in Python "
        f"using this exact structure:\n\n"
        f"## 💻 Code Example\n"
        f"Write a clean, practical Python code example that clearly demonstrates {topic}.\n"
        f"- Keep it under 30 lines\n"
        f"- Add a comment on every important line\n"
        f"- Make sure it runs without errors\n\n"
        f"## 📤 Output\n"
        f"Show exactly what the code prints when run.\n\n"
        f"## 🔍 Line-by-Line Explanation\n"
        f"Explain what each key line does in simple terms.\n"
        f"Use bullet points, one bullet per key line.\n\n"
        f"## 💡 Key Takeaway\n"
        f"Write one sentence summarizing what this example teaches.\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 4 — PRACTICE QUESTION
# ─────────────────────────────────────────────────────────────────────────────

def prompt_practice_question(topic: str, difficulty: str) -> str:
    """
    Prompt for 'Practice Question' activity.

    Produces a coding challenge without giving the answer immediately,
    encouraging the learner to try it themselves.

    Args:
        topic      : Python topic selected by the user.
        difficulty : Difficulty level selected.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"Create a practice coding question for **{topic}** in Python "
        f"using this exact structure:\n\n"
        f"## 📝 Practice Question\n"
        f"Write a clear coding challenge appropriate for a {difficulty.lower()} learner.\n"
        f"State exactly what the program should do.\n"
        f"Use bullet points to list the requirements.\n\n"
        f"## 📊 Difficulty\n"
        f"State: **{difficulty}**\n\n"
        f"## 💡 Hint\n"
        f"Give ONE helpful hint that points in the right direction "
        f"without giving away the solution.\n\n"
        f"## 🧪 Sample Input / Output\n"
        f"Show one example of what the input looks like and what the program should output.\n\n"
        f"## ✅ Solution\n"
        f"Provide the complete Python solution with comments.\n"
        f"Put this section LAST so the learner can try before looking.\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 5 — GENERATE QUIZ
# ─────────────────────────────────────────────────────────────────────────────

def prompt_generate_quiz(topic: str, difficulty: str) -> str:
    """
    Prompt for 'Generate Quiz' activity.

    Produces 5 multiple-choice questions with 4 options each,
    clearly marked correct answers, and brief explanations.

    Args:
        topic      : Python topic selected by the user.
        difficulty : Difficulty level selected.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"Generate a multiple-choice quiz for **{topic}** in Python "
        f"using this exact structure:\n\n"
        f"## 🎯 Python {topic} Quiz\n"
        f"**Difficulty:** {difficulty} | **Questions:** 5\n\n"
        f"---\n\n"
        f"Create exactly 5 multiple-choice questions using this format for EACH question:\n\n"
        f"**Q[number]. [Question text]**\n\n"
        f"A. [Option A]\n"
        f"B. [Option B]\n"
        f"C. [Option C]\n"
        f"D. [Option D]\n\n"
        f"✅ **Answer:** [Correct letter only, e.g. B]\n\n"
        f"💬 **Explanation:**\n"
        f"[One sentence explaining why the answer is correct. Start on a new line.]\n\n"
        f"---\n\n"
        f"Important rules:\n"
        f"- Always put Answer and Explanation on SEPARATE lines\n"
        f"- Never put Answer and Explanation on the same line\n"
        f"- Add a blank line between each question section\n"
        f"- Vary the correct answer position across questions\n"
        f"- Adjust difficulty to {difficulty} level\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 6 — INTERVIEW QUESTIONS
# ─────────────────────────────────────────────────────────────────────────────

def prompt_interview_questions(topic: str, difficulty: str) -> str:
    """
    Prompt for 'Interview Questions' activity.

    Produces 5 real interview questions with model answers,
    appropriate for the selected difficulty level.

    Args:
        topic      : Python topic selected by the user.
        difficulty : Difficulty level selected.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"Generate interview questions about **{topic}** in Python "
        f"using this exact structure:\n\n"
        f"## 💼 Interview Questions: {topic}\n"
        f"**Level:** {difficulty}\n\n"
        f"---\n\n"
        f"Provide exactly 5 interview questions. "
        f"For EACH question use this format:\n\n"
        f"**Q[number]. [Interview question]**\n\n"
        f"📌 **Answer:**\n"
        f"[Clear, concise answer a candidate should give. "
        f"2-4 sentences. Include a short code snippet if relevant.]\n\n"
        f"---\n\n"
        f"Rules:\n"
        f"- Start with conceptual questions, then move to practical ones\n"
        f"- Match difficulty to {difficulty} level\n"
        f"- Include at least one question that asks to compare two things\n"
        f"- Keep answers concise but complete\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 7 — COMMON MISTAKES
# ─────────────────────────────────────────────────────────────────────────────

def prompt_common_mistakes(topic: str, difficulty: str) -> str:
    """
    Prompt for 'Common Mistakes' activity.

    Produces a list of common beginner mistakes related to the topic,
    with wrong code examples and corrected versions.

    Args:
        topic      : Python topic selected by the user.
        difficulty : Difficulty level selected.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"List the most common mistakes beginners make with **{topic}** in Python "
        f"using this exact structure:\n\n"
        f"## ⚠️ Common Mistakes: {topic}\n\n"
        f"List exactly 5 common mistakes. "
        f"For EACH mistake use this format:\n\n"
        f"### ❌ Mistake [number]: [Short name of the mistake]\n\n"
        f"**What beginners do wrong:**\n"
        f"[One sentence describing the mistake]\n\n"
        f"```python\n"
        f"# ❌ Wrong way\n"
        f"[Wrong code example]\n"
        f"```\n\n"
        f"```python\n"
        f"# ✅ Correct way\n"
        f"[Correct code example]\n"
        f"```\n\n"
        f"**Why this matters:** [One sentence explaining the consequence of this mistake]\n\n"
        f"---\n\n"
        f"## 🎯 Quick Tip\n"
        f"End with ONE golden rule that helps avoid most of these mistakes.\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 8 — EVALUATE MY ANSWER
# ─────────────────────────────────────────────────────────────────────────────

def prompt_evaluate_answer(topic: str, difficulty: str, user_answer: str) -> str:
    """
    Prompt for 'Evaluate My Answer' activity.

    Takes the user's written code/answer and evaluates it with a score,
    correctness check, identified mistakes, and improvement suggestions.

    Why this function has an extra parameter:
        Unlike other activities, this one needs the user's actual answer
        as input to the AI. The ui.py collects it via st.text_area() and
        passes it here through get_prompt().

    Args:
        topic       : Python topic selected by the user.
        difficulty  : Difficulty level selected.
        user_answer : The code or answer written by the user.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"Evaluate the following Python answer written by a {difficulty.lower()} learner "
        f"on the topic of **{topic}**.\n\n"
        f"**Learner's Answer:**\n"
        f"```python\n{user_answer}\n```\n\n"
        f"Evaluate it using this exact structure:\n\n"
        f"## 🎯 Score\n"
        f"Give a score out of 10 in this format: **[score]/10**\n"
        f"One sentence justifying the score.\n\n"
        f"## ✅ What's Correct\n"
        f"List what the learner did right. Be specific and encouraging.\n\n"
        f"## ❌ Mistakes Found\n"
        f"List each mistake clearly. If no mistakes, say 'No mistakes found — great job!'\n\n"
        f"## 💡 Suggestions\n"
        f"Give 2-3 specific improvement tips. Be constructive, not harsh.\n\n"
        f"## ✨ Improved Version\n"
        f"Show the corrected/improved version of their code with comments.\n"
        f"If the answer was perfect, show it as-is with a congratulations message.\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 9 — MINI CODING CHALLENGE
# ─────────────────────────────────────────────────────────────────────────────

def prompt_mini_coding_challenge(topic: str, difficulty: str) -> str:
    """
    Prompt for 'Mini Coding Challenge' — generates the challenge question ONLY.
    No solution is included here. Solution is fetched separately on demand.

    Args:
        topic      : Python topic selected by the user.
        difficulty : Difficulty level selected.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    xp_map = {"Beginner": 10, "Intermediate": 20, "Advanced": 30}
    stars  = {"Beginner": "⭐", "Intermediate": "⭐⭐", "Advanced": "⭐⭐⭐"}
    xp     = xp_map.get(difficulty, 10)
    star   = stars.get(difficulty, "⭐")

    return (
        f"You are pyBuddy, a Python coding mentor for a {difficulty.lower()}-level learner.\n"
        f"Generate a mini coding challenge for the topic: **{topic}**.\n\n"
        f"Use this EXACT format — do NOT include the solution:\n\n"
        f"## 🎮 Challenge: {topic}\n"
        f"**Difficulty:** {star} {difficulty} | **Reward:** {xp} XP\n\n"
        f"---\n\n"
        f"### 📋 Your Task\n"
        f"[One clear sentence describing what the program should do.]\n"
        f"[Keep it solvable in under 15 lines.]\n\n"
        f"### 📌 Requirements\n"
        f"- [Requirement 1]\n"
        f"- [Requirement 2]\n"
        f"- [Requirement 3]\n\n"
        f"### ⚙️ Constraints\n"
        f"[1-2 constraints, e.g. 'Must use a loop' or 'Must use a function']\n\n"
        f"### 🧪 Example\n"
        f"**Input:** [sample input or N/A]\n"
        f"**Expected Output:**\n"
        f"```\n[expected output]\n```\n\n"
        f"### 💡 Hint\n"
        f"[One hint that helps without giving away the answer]\n\n"
        f"---\n"
        f"⚠️ Do NOT include the solution. The user will write their own code.\n"
    )


def prompt_challenge_solution(topic: str, difficulty: str, challenge_text: str) -> str:
    """
    Fetches the reference solution for a previously generated challenge.
    Called only when user clicks 'Show Solution'.

    Args:
        topic          : Python topic.
        difficulty     : Difficulty level.
        challenge_text : The challenge that was shown to the user.

    Returns:
        Prompt that returns only the solution with explanation.
    """
    return (
        f"You are pyBuddy, a Python coding mentor.\n"
        f"The student was given this coding challenge on **{topic}** ({difficulty}):\n\n"
        f"{challenge_text}\n\n"
        f"Now provide the reference solution using this EXACT format:\n\n"
        f"## 📖 Reference Solution\n\n"
        f"```python\n"
        f"# Reference solution for: {topic}\n"
        f"[Complete, clean Python solution with comments on every line]\n"
        f"```\n\n"
        f"## 🔍 Explanation\n"
        f"Explain each key line in simple terms.\n"
        f"Use bullet points, one per important line.\n\n"
        f"## 💡 Key Concept\n"
        f"One sentence summarizing what this challenge teaches about {topic}.\n"
    )


def prompt_evaluate_code(topic: str, difficulty: str, challenge_text: str, user_code: str) -> str:
    """
    Evaluates the user's code submission against the challenge.
    Returns a structured score card with detailed feedback.

    Args:
        topic          : Python topic.
        difficulty     : Difficulty level.
        challenge_text : The original challenge shown to the user.
        user_code      : The code the user wrote.

    Returns:
        Prompt that returns a structured evaluation.
    """
    return (
        f"You are pyBuddy, a Python coding mentor evaluating a {difficulty.lower()}-level student.\n\n"
        f"**Challenge Topic:** {topic}\n\n"
        f"**The Challenge:**\n{challenge_text}\n\n"
        f"**Student's Code:**\n"
        f"```python\n{user_code}\n```\n\n"
        f"Evaluate the code using this EXACT format:\n\n"
        f"## 🎯 Score\n"
        f"**[X]/10** — [One sentence justifying the score]\n\n"
        f"## ✅ What's Correct\n"
        f"[List what the student did right. Be specific and encouraging.]\n\n"
        f"## ❌ Mistakes Found\n"
        f"[List each mistake clearly — syntax errors, logic errors, missing parts.]\n"
        f"[If no mistakes: 'No mistakes found — excellent work! 🎉']\n\n"
        f"## 💡 Suggestions\n"
        f"[2-3 specific tips to improve the code — naming, style, best practices.]\n\n"
        f"## ✨ Improved Version\n"
        f"```python\n"
        f"# Improved version\n"
        f"[Show the corrected/improved code with comments]\n"
        f"```\n\n"
        f"## 🌟 Encouragement\n"
        f"[One motivating sentence tailored to their score]\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 10 — AI FEEDBACK REPORT
# ─────────────────────────────────────────────────────────────────────────────

def prompt_ai_feedback_report(topic: str, difficulty: str, quiz_answers: str) -> str:
    """
    Prompt for 'AI Feedback Report' activity.

    Analyzes the user's quiz or practice performance and produces a
    Coursera-style performance report: strengths, weaknesses, recommendations.

    Args:
        topic        : Python topic selected by the user.
        difficulty   : Difficulty level selected.
        quiz_answers : The user's quiz answers or self-assessment notes.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"Generate a detailed AI Feedback Report for a {difficulty.lower()} learner "
        f"studying **{topic}** in Python.\n\n"
        f"**Learner's Input (quiz answers / notes):**\n"
        f"{quiz_answers}\n\n"
        f"Produce this exact report structure:\n\n"
        f"## 📊 Performance Report: {topic}\n\n"
        f"### 🎯 Overall Score\n"
        f"Give a score out of 100 and one sentence summary.\n\n"
        f"### 💪 Strengths\n"
        f"List 2-3 things the learner clearly understands.\n"
        f"Be specific to {topic}.\n\n"
        f"### ⚠️ Weaknesses\n"
        f"List 2-3 areas that need improvement.\n"
        f"Be honest but constructive.\n\n"
        f"### 📚 Recommendations\n"
        f"Give 3 specific, actionable steps to improve.\n"
        f"Example format:\n"
        f"1. Revise [specific sub-topic] — practice [specific exercise]\n\n"
        f"### 🗺️ Learning Path\n"
        f"Suggest the next 2 topics the learner should study after {topic}.\n"
        f"Explain briefly why each topic builds on {topic}.\n\n"
        f"### ⭐ Encouragement\n"
        f"End with one motivating sentence tailored to their performance.\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# ACTIVITY 11 — VISUAL LEARNING
# ─────────────────────────────────────────────────────────────────────────────

def prompt_visual_learning(topic: str, difficulty: str) -> str:
    """
    Prompt for 'Visual Learning' activity.

    Produces ASCII/text-based diagrams and visual representations
    of the Python concept to aid visual learners.

    Args:
        topic      : Python topic selected by the user.
        difficulty : Difficulty level selected.

    Returns:
        Complete prompt string ready to send to the AI.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"Explain **{topic}** in Python using visual diagrams and text art.\n"
        f"This is for visual learners — use ASCII diagrams, tables, and structured text.\n\n"
        f"Use this exact structure:\n\n"
        f"## 🎨 Visual Learning: {topic}\n\n"
        f"### 🖼️ Concept Diagram\n"
        f"Draw an ASCII diagram that visually represents {topic}.\n"
        f"Use arrows (→, ↓, ↑), boxes (┌─┐), and labels.\n"
        f"Example style for a List:\n"
        f"```\n"
        f"List → [10, 20, 30]\n"
        f"         ↓   ↓   ↓\n"
        f"Index:   0   1   2\n"
        f"```\n\n"
        f"### 🔄 How It Works (Step by Step)\n"
        f"Show the process visually step by step.\n"
        f"Use numbered steps with arrows or boxes.\n\n"
        f"### 📊 Comparison Table (if applicable)\n"
        f"If {topic} has variants or related concepts, show a comparison table.\n"
        f"Use markdown table format with | columns |.\n\n"
        f"### 💻 Visual Code Trace\n"
        f"Show a short code example AND trace its execution visually.\n"
        f"Format:\n"
        f"```\n"
        f"Line 1: x = 5    → x stores 5\n"
        f"Line 2: x = x+1  → x becomes 6\n"
        f"```\n\n"
        f"### 🧠 Memory Model (if applicable)\n"
        f"Show how Python stores {topic} in memory using a simple box diagram.\n\n"
        f"### ✅ Key Visual Summary\n"
        f"End with 2-3 bullet points summarizing the visual concepts.\n"
    )


def prompt_ask_anything(topic: str, difficulty: str, question: str) -> str:
    """
    Prompt for 'Ask Anything' activity.
    User types any Python question and gets a direct, helpful answer.
    """
    base = _base_instructions(topic, difficulty)
    return (
        f"{base}"
        f"The learner has a question about **{topic}** in Python.\n\n"
        f"**Their question:** {question}\n\n"
        f"Answer their question directly and helpfully using this structure:\n\n"
        f"## 💬 Answer\n"
        f"Give a clear, direct answer. Match the difficulty to {difficulty} level.\n\n"
        f"## 🐍 Code Example (if relevant)\n"
        f"If a code example helps explain the answer, include one with comments.\n"
        f"Skip this section if the question doesn't need code.\n\n"
        f"## 💡 Quick Tip\n"
        f"End with one practical tip related to the question.\n"
    )


# ─────────────────────────────────────────────────────────────────────────────
# MASTER DISPATCHER
# ─────────────────────────────────────────────────────────────────────────────

def get_prompt(topic: str, activity: str, difficulty: str, user_answer: str = "") -> str | None:
    """
    Master dispatcher — returns the correct prompt based on the activity name.

    Args:
        topic       : Python topic (e.g., 'Loops').
        activity    : Selected activity (e.g., 'Explain Concept').
        difficulty  : Difficulty level (e.g., 'Beginner').
        user_answer : User's written input (for Evaluate My Answer & AI Feedback Report).

    Returns:
        A prompt string if the activity is implemented, else None.
    """
    # ── Activities that need user input ───────────────────────────────────────
    if activity == "Evaluate My Answer":
        if not user_answer.strip():
            return None
        return prompt_evaluate_answer(topic, difficulty, user_answer)

    if activity == "AI Feedback Report":
        if not user_answer.strip():
            return None
        return prompt_ai_feedback_report(topic, difficulty, user_answer)

    if activity == "Ask Anything":
        if not user_answer.strip():
            return None
        return prompt_ask_anything(topic, difficulty, user_answer)

    # ── Standard dispatch ─────────────────────────────────────────────────────
    prompt_map: dict = {
        "Explain Concept":       prompt_explain_concept,
        "Real-Life Example":     prompt_real_life_example,
        "Code Example":          prompt_code_example,
        "Practice Question":     prompt_practice_question,
        "Generate Quiz":         prompt_generate_quiz,
        "Interview Questions":   prompt_interview_questions,
        "Common Mistakes":       prompt_common_mistakes,
        "Mini Coding Challenge": prompt_mini_coding_challenge,
        "Visual Learning":       prompt_visual_learning,
    }

    builder = prompt_map.get(activity)
    if builder:
        return builder(topic, difficulty)

    return None
