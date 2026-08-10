#!/usr/bin/env python3
"""
RangerMate Quiz Module (quiz.py)
Provides question models, multi-level subject datasets (English, Maths, Science, etc.),
option management, tool-based level calculation, and interactive CLI quiz functions.
"""

import random
from typing import Dict, List, Optional, Union, Tuple


class Question:
    """Represents a Quiz Question with hint, correct answer, level, and multiple-choice options."""

    def __init__(self, hint: str, word: str, options: Optional[List[str]] = None, category: str = "General Knowledge", level: int = 1):
        self.hint = hint
        self.word = word
        self.category = category
        self.level = level
        self.options = options or []

    def get_shuffled_options(self, all_category_words: Optional[List[str]] = None) -> List[str]:
        """Returns 4 shuffled options (1 correct answer + 3 distractors)."""
        if self.options and len(self.options) >= 4:
            opts = list(self.options)
        elif self.options and len(self.options) >= 2:
            opts = list(self.options)
            if all_category_words:
                pool = [w for w in all_category_words if w.lower() not in [o.lower() for o in opts]]
                random.shuffle(pool)
                opts.extend(pool[:4 - len(opts)])
        else:
            correct = self.word
            opts = [correct]
            if all_category_words:
                wrong_words = list(set([
                    w for w in all_category_words if w.lower() != correct.lower()
                ]))
                random.shuffle(wrong_words)
                opts.extend(wrong_words[:3])

        while len(opts) < 4:
            opts.append(f"Option {len(opts) + 1}")

        random.shuffle(opts)
        return opts

    def check_answer(self, user_answer: str, current_options: Optional[List[str]] = None) -> bool:
        """
        Checks if user_answer matches the correct answer.
        Supports option letters ('A', 'B', 'C', 'D'), numbers ('1', '2', '3', '4'), or exact text.
        """
        cleaned_user = user_answer.strip().lower()
        cleaned_correct = self.word.strip().lower()

        if current_options:
            prefixes = ['a', 'b', 'c', 'd']
            numbers = ['1', '2', '3', '4']

            if cleaned_user in prefixes:
                idx = prefixes.index(cleaned_user)
                if idx < len(current_options):
                    return current_options[idx].strip().lower() == cleaned_correct
            elif cleaned_user in numbers:
                idx = numbers.index(cleaned_user)
                if idx < len(current_options):
                    return current_options[idx].strip().lower() == cleaned_correct

        return cleaned_user == cleaned_correct

    def to_dict(self) -> Dict:
        return {
            "hint": self.hint,
            "word": self.word,
            "category": self.category,
            "level": self.level,
            "options": self.options
        }


# Multi-level Quiz Question Bank categorized by subject & difficulty level (Level 1: Easy, Level 2: Medium, Level 3: Hard)
QUIZ_DATA: Dict[str, Dict[int, List[Dict]]] = {
    "English": {
        1: [
            {"hint": "What is a word that describes a noun called?", "word": "Adjective", "options": ["Adjective", "Verb", "Adverb", "Pronoun"]},
            {"hint": "What is the past tense of 'run'?", "word": "Ran", "options": ["Ran", "Runned", "Running", "Runs"]},
            {"hint": "What is the opposite of 'Ancient'?", "word": "Modern", "options": ["Modern", "Old", "Historic", "Antique"]},
            {"hint": "Which word is a synonym for 'Happy'?", "word": "Joyful", "options": ["Joyful", "Gloomy", "Angry", "Silent"]},
            {"hint": "Which of these words is a noun?", "word": "Apple", "options": ["Apple", "Quickly", "Sing", "Bright"]}
        ],
        2: [
            {"hint": "Identify the figure of speech: 'The wind whispered through the trees.'", "word": "Personification", "options": ["Personification", "Simile", "Metaphor", "Hyperbole"]},
            {"hint": "Which prefix means 'under' or 'below'?", "word": "Sub-", "options": ["Sub-", "Trans-", "Pre-", "Inter-"]},
            {"hint": "What is an antonym for 'Benevolent'?", "word": "Malevolent", "options": ["Malevolent", "Kind", "Generous", "Helpful"]},
            {"hint": "Which punctuation mark introduces a list or quotation?", "word": "Colon", "options": ["Colon", "Semicolon", "Comma", "Hyphen"]},
            {"hint": "What is a group of lions called?", "word": "Pride", "options": ["Pride", "Pack", "Flock", "Herd"]}
        ],
        3: [
            {"hint": "What literary term describes an incongruity between expectations and reality?", "word": "Irony", "options": ["Irony", "Paradox", "Allegory", "Oxymoron"]},
            {"hint": "What is the meaning of the word 'Ephemeral'?", "word": "Short-lived", "options": ["Short-lived", "Eternal", "Mysterious", "Powerful"]},
            {"hint": "Which sentence uses the subjunctive mood correctly?", "word": "If I were you, I would study.", "options": ["If I were you, I would study.", "If I was you, I will study.", "If I am you, I would study.", "If I be you, I will study."]},
            {"hint": "What is a 14-line poem with a formal rhyme scheme called?", "word": "Sonnet", "options": ["Sonnet", "Haiku", "Ballad", "Limerick"]},
            {"hint": "What figure of speech places contrasting ideas side by side?", "word": "Juxtaposition", "options": ["Juxtaposition", "Alliteration", "Onomatopoeia", "Synecdoche"]}
        ]
    },
    "Maths": {
        1: [
            {"hint": "What is 15 + 27?", "word": "42", "options": ["42", "32", "52", "44"]},
            {"hint": "What is the square root of 64?", "word": "8", "options": ["8", "6", "7", "9"]},
            {"hint": "How many sides does a hexagon have?", "word": "6", "options": ["6", "5", "7", "8"]},
            {"hint": "What is 12 multiplied by 8?", "word": "96", "options": ["96", "84", "108", "92"]},
            {"hint": "What is 100 divided by 4?", "word": "25", "options": ["25", "20", "30", "15"]}
        ],
        2: [
            {"hint": "Solve for x: 3x - 7 = 14", "word": "7", "options": ["7", "5", "6", "8"]},
            {"hint": "What is 15% of 200?", "word": "30", "options": ["30", "20", "25", "35"]},
            {"hint": "If a right triangle has legs of length 3 and 4, what is the hypotenuse?", "word": "5", "options": ["5", "6", "7", "8"]},
            {"hint": "What is the perimeter of a rectangle with length 8 and width 5?", "word": "26", "options": ["26", "40", "13", "30"]},
            {"hint": "What is 2 raised to the power of 5 (2⁵)?", "word": "32", "options": ["32", "16", "64", "25"]}
        ],
        3: [
            {"hint": "What is the derivative of f(x) = 3x² + 5x - 4?", "word": "6x + 5", "options": ["6x + 5", "3x + 5", "6x", "3x²"]},
            {"hint": "What is the value of log₁₀(1000)?", "word": "3", "options": ["3", "2", "4", "10"]},
            {"hint": "What is the sum of interior angles of an 8-sided polygon (octagon)?", "word": "1080°", "options": ["1080°", "720°", "900°", "1260°"]},
            {"hint": "If sin(θ) = 3/5 in Quadrant I, what is cos(θ)?", "word": "4/5", "options": ["4/5", "3/4", "5/4", "5/3"]},
            {"hint": "What is the solution to x² - 9 = 0?", "word": "x = ±3", "options": ["x = ±3", "x = 3", "x = 9", "x = ±9"]}
        ]
    },
    "Science": {
        1: [
            {"hint": "Which planet is known as the Red Planet?", "word": "Mars", "options": ["Mars", "Venus", "Jupiter", "Saturn"]},
            {"hint": "What force pulls objects toward the Earth?", "word": "Gravity", "options": ["Gravity", "Magnetism", "Friction", "Tension"]},
            {"hint": "What process do plants use to make food using sunlight?", "word": "Photosynthesis", "options": ["Photosynthesis", "Respiration", "Digestion", "Evaporation"]},
            {"hint": "What is the state of matter of ice?", "word": "Solid", "options": ["Solid", "Liquid", "Gas", "Plasma"]},
            {"hint": "What gas do humans breathe out during respiration?", "word": "Carbon Dioxide", "options": ["Carbon Dioxide", "Oxygen", "Nitrogen", "Hydrogen"]}
        ],
        2: [
            {"hint": "What is the chemical symbol for Gold?", "word": "Au", "options": ["Au", "Ag", "Fe", "Go"]},
            {"hint": "Which cell organelle is known as the powerhouse of the cell?", "word": "Mitochondria", "options": ["Mitochondria", "Nucleus", "Ribosome", "Golgi Apparatus"]},
            {"hint": "What is Newton's Second Law of Motion formula?", "word": "F = ma", "options": ["F = ma", "E = mc²", "V = IR", "P = IV"]},
            {"hint": "What type of bond involves sharing electrons between atoms?", "word": "Covalent Bond", "options": ["Covalent Bond", "Ionic Bond", "Metallic Bond", "Hydrogen Bond"]},
            {"hint": "What is the neutral pH value of pure water at 25°C?", "word": "7", "options": ["7", "0", "14", "5"]}
        ],
        3: [
            {"hint": "What particle has a negative charge and orbits the atomic nucleus?", "word": "Electron", "options": ["Electron", "Proton", "Neutron", "Positron"]},
            {"hint": "What is the speed of light in a vacuum?", "word": "299,792,458 m/s", "options": ["299,792,458 m/s", "300,000 km/h", "150,000,000 m/s", "1,080,000 m/s"]},
            {"hint": "Which law states energy cannot be created or destroyed?", "word": "First Law of Thermodynamics", "options": ["First Law of Thermodynamics", "Second Law of Thermodynamics", "Hooke's Law", "Boyle's Law"]},
            {"hint": "What enzyme breaks down starches into sugars in human saliva?", "word": "Amylase", "options": ["Amylase", "Pepsin", "Lipase", "Trypsin"]},
            {"hint": "What subatomic particle consists of two up quarks and one down quark?", "word": "Proton", "options": ["Proton", "Neutron", "Electron", "Neutrino"]}
        ]
    },
    "General Knowledge": {
        1: [
            {"hint": "What is the capital of France?", "word": "Paris", "options": ["Paris", "Rome", "Berlin", "Madrid"]},
            {"hint": "What is the currency of Japan?", "word": "Yen", "options": ["Yen", "Yuan", "Won", "Dollar"]},
            {"hint": "What is H2O?", "word": "Water", "options": ["Water", "Hydrogen", "Oxygen", "Carbon Dioxide"]},
            {"hint": "Which continent is Egypt in?", "word": "Africa", "options": ["Africa", "Asia", "Europe", "South America"]},
            {"hint": "What is the currency of USA?", "word": "Dollar", "options": ["Dollar", "Euro", "Pound", "Yen"]}
        ],
        2: [
            {"hint": "Who wrote Romeo and Juliet?", "word": "Shakespeare", "options": ["Shakespeare", "Charles Dickens", "Mark Twain", "Jane Austen"]},
            {"hint": "What is the tallest mountain?", "word": "Everest", "options": ["Everest", "K2", "Kilimanjaro", "Mount Fuji"]},
            {"hint": "What is the longest river?", "word": "Nile", "options": ["Nile", "Amazon", "Mississippi", "Yangtze"]},
            {"hint": "Who painted Mona Lisa?", "word": "Da Vinci", "options": ["Da Vinci", "Picasso", "Van Gogh", "Monet"]},
            {"hint": "Which metal is liquid at room temp?", "word": "Mercury", "options": ["Mercury", "Gallium", "Lead", "Aluminum"]}
        ],
        3: [
            {"hint": "Who is known as the Father of Computers?", "word": "Charles Babbage", "options": ["Charles Babbage", "Alan Turing", "Bill Gates", "Steve Jobs"]},
            {"hint": "What is the longest bone in the human body?", "word": "Femur", "options": ["Femur", "Tibia", "Humerus", "Radius"]},
            {"hint": "What is the hardest natural substance?", "word": "Diamond", "options": ["Diamond", "Quartz", "Titanium", "Granite"]},
            {"hint": "What is the human body's largest organ?", "word": "Skin", "options": ["Skin", "Liver", "Heart", "Brain"]},
            {"hint": "Which country is called the Land of the Rising Sun?", "word": "Japan", "options": ["Japan", "China", "South Korea", "Thailand"]}
        ]
    },
    "Technology": {
        1: [
            {"hint": "What does CPU stand for?", "word": "Central Processing Unit", "options": ["Central Processing Unit", "Core Power Unit", "Computer Processing User", "Central Performance Unit"]},
            {"hint": "What is the brain of the computer?", "word": "CPU", "options": ["CPU", "RAM", "Hard Drive", "GPU"]},
            {"hint": "Which company makes iPhones?", "word": "Apple", "options": ["Apple", "Samsung", "Google", "Microsoft"]},
            {"hint": "What is Google's email service?", "word": "Gmail", "options": ["Gmail", "Outlook", "Yahoo Mail", "iCloud Mail"]},
            {"hint": "What is the shortcut for copy?", "word": "Ctrl+C", "options": ["Ctrl+C", "Ctrl+V", "Ctrl+X", "Ctrl+Z"]}
        ],
        2: [
            {"hint": "What does RAM stand for?", "word": "Random Access Memory", "options": ["Random Access Memory", "Read Access Memory", "Rapid Application Module", "Run Auto Memory"]},
            {"hint": "What does HTML stand for?", "word": "HyperText Markup Language", "options": ["HyperText Markup Language", "High Tech Machine Language", "Hyperlink Text Mode Logic", "Home Tool Markup Language"]},
            {"hint": "Who founded Microsoft?", "word": "Bill Gates", "options": ["Bill Gates", "Steve Jobs", "Mark Zuckerberg", "Jeff Bezos"]},
            {"hint": "What is Google's web browser?", "word": "Chrome", "options": ["Chrome", "Safari", "Firefox", "Edge"]},
            {"hint": "What does PDF stand for?", "word": "Portable Document Format", "options": ["Portable Document Format", "Printable Data File", "Public Document Folder", "Personal Desktop File"]}
        ],
        3: [
            {"hint": "Who invented the World Wide Web?", "word": "Tim Berners-Lee", "options": ["Tim Berners-Lee", "Alan Turing", "Vint Cerf", "Steve Wozniak"]},
            {"hint": "What does SQL stand for?", "word": "Structured Query Language", "options": ["Structured Query Language", "Standard Quick Logic", "Sequential Query List", "System Quality Level"]},
            {"hint": "What does VPN stand for?", "word": "Virtual Private Network", "options": ["Virtual Private Network", "Variable Protocol Node", "Verified Public Network", "Visual Program Network"]},
            {"hint": "What does CSS stand for?", "word": "Cascading Style Sheets", "options": ["Cascading Style Sheets", "Computer Style System", "Creative Sheet Syntax", "Core Structural Script"]},
            {"hint": "What is an algorithm?", "word": "Step by step process", "options": ["Step by step process", "Database server", "Programming language", "Hardware chip"]}
        ]
    },
    "Riddles & Logic": {
        1: [
            {"hint": "What has keys but no locks?", "word": "Keyboard", "options": ["Keyboard", "Piano", "Map", "Treasure chest"]},
            {"hint": "What has to be broken before you can use it?", "word": "Egg", "options": ["Egg", "Coconut", "Promise", "Glowstick"]},
            {"hint": "What goes up but never comes down?", "word": "Age", "options": ["Age", "Balloon", "Smoke", "Temperature"]},
            {"hint": "What has hands but cannot clap?", "word": "Clock", "options": ["Clock", "Robot", "Shadow", "Doll"]},
            {"hint": "What runs without legs?", "word": "Water", "options": ["Water", "Time", "Engine", "Wind"]}
        ],
        2: [
            {"hint": "I speak without a mouth and hear without ears. What am I?", "word": "Echo", "options": ["Echo", "Shadow", "Wind", "Whistle"]},
            {"hint": "I follow you but vanish in the dark. What am I?", "word": "Shadow", "options": ["Shadow", "Reflection", "Memory", "Footsteps"]},
            {"hint": "The more you take, the more you leave behind. What is it?", "word": "Footsteps", "options": ["Footsteps", "Photos", "Time", "Memories"]},
            {"hint": "What can travel around the world while staying in a corner?", "word": "Stamp", "options": ["Stamp", "Envelope", "Postcard", "Compass"]},
            {"hint": "What gets wetter the more it dries?", "word": "Towel", "options": ["Towel", "Sponge", "Cloud", "Raincoat"]}
        ],
        3: [
            {"hint": "What is so fragile even saying its name breaks it?", "word": "Silence", "options": ["Silence", "Glass", "Secret", "Bubble"]},
            {"hint": "What has cities, but no houses; forests, but no trees; and rivers, but no water?", "word": "Map", "options": ["Map", "Globe", "Painting", "Dream"]},
            {"hint": "What has a spine but no bones?", "word": "Book", "options": ["Book", "Notebook", "Cactus", "Feather"]},
            {"hint": "What has 88 keys but cannot open a door?", "word": "Piano", "options": ["Piano", "Organ", "Keyboard", "Typewriter"]},
            {"hint": "What kind of table doesn't have legs?", "word": "Periodic table", "options": ["Periodic table", "Dining table", "Water table", "Time table"]}
        ]
    }
}


def get_categories() -> List[str]:
    """Returns a list of all available quiz subject categories."""
    return list(QUIZ_DATA.keys())


def get_questions(category: Optional[str] = None, level: Optional[int] = None) -> List[Question]:
    """Returns Question objects filtered by subject category and difficulty level."""
    result = []

    def fetch_from_cat(cat_name: str):
        cat_levels = QUIZ_DATA[cat_name]
        if level and level in cat_levels:
            for item in cat_levels[level]:
                result.append(Question(item["hint"], item["word"], item.get("options"), cat_name, level))
        else:
            for lvl, items in cat_levels.items():
                for item in items:
                    result.append(Question(item["hint"], item["word"], item.get("options"), cat_name, lvl))

    if category and category in QUIZ_DATA:
        fetch_from_cat(category)
    else:
        for cat in QUIZ_DATA.keys():
            fetch_from_cat(cat)

    return result


def generate_options(question: Question, category: Optional[str] = None) -> List[str]:
    """Generates 4 options for a question using category pool fallback if necessary."""
    cat = category or question.category
    cat_data = QUIZ_DATA.get(cat, {})
    cat_words = []
    for lvl_items in cat_data.values():
        for q in lvl_items:
            cat_words.append(q["word"])
    return question.get_shuffled_options(all_category_words=cat_words)


def calculate_user_levels(tool_data: Optional[Dict] = None) -> Dict:
    """
    Calculates dynamic subject-wise levels and overall RangerMate level
    based on user activity stats across all RangerMate tools:
    - Study Timer (studyData)
    - Tasks Completed (tasks)
    - Notes Created (topic-notes)
    - Flashcards Created (flashcards)
    - Quiz Accuracy & History (quiz_history)
    """
    tool_data = tool_data or {}
    study_sessions = tool_data.get("study_sessions", [])
    tasks = tool_data.get("tasks", [])
    notes = tool_data.get("notes", [])
    flashcards = tool_data.get("flashcards", [])
    quiz_history = tool_data.get("quiz_history", [])

    subjects = get_categories()
    levels_result = {}
    total_xp = 0

    for subj in subjects:
        subj_lower = subj.lower()
        
        # 1. Study Minutes in subject (1.5 XP per minute)
        mins = sum(int(s.get("minutes", 0)) for s in study_sessions if s.get("subject", "").lower() == subj_lower)
        
        # 2. Completed Tasks in subject (25 XP per task)
        task_cnt = len([t for t in tasks if t.get("completed") and t.get("subject", "").lower() == subj_lower])
        
        # 3. Notes created in subject (15 XP per note)
        note_cnt = len([n for n in notes if isinstance(n, dict) and n.get("subject", "").lower() == subj_lower]) if isinstance(notes, list) else 0
        
        # 4. Flashcards in subject (10 XP per flashcard)
        fc_cnt = len([f for f in flashcards if f.get("subject", "").lower() == subj_lower])
        
        # 5. Quiz Score in subject (20 XP per correct answer)
        quiz_score = sum(q.get("score", 0) for q in quiz_history if q.get("category", "").lower() == subj_lower)

        xp = int((mins * 1.5) + (task_cnt * 25) + (note_cnt * 15) + (fc_cnt * 10) + (quiz_score * 20))
        total_xp += xp

        # Level Thresholds:
        # Level 1 (Beginner): 0 - 99 XP
        # Level 2 (Intermediate): 100 - 299 XP
        # Level 3 (Advanced): 300+ XP
        if xp >= 300:
            lvl = 3
            title = "Advanced / Hard"
        elif xp >= 100:
            lvl = 2
            title = "Intermediate / Medium"
        else:
            lvl = 1
            title = "Beginner / Easy"

        levels_result[subj] = {
            "level": lvl,
            "title": title,
            "xp": xp,
            "metrics": {
                "minutes": mins,
                "tasks": task_cnt,
                "notes": note_cnt,
                "flashcards": fc_cnt,
                "quiz_score": quiz_score
            }
        }

    # Overall RangerMate Scholar Level
    if total_xp >= 3000:
        overall_lvl = 5 + (total_xp - 3000) // 2000
    elif total_xp >= 1500:
        overall_lvl = 4
    elif total_xp >= 800:
        overall_lvl = 3
    elif total_xp >= 300:
        overall_lvl = 2
    else:
        overall_lvl = 1

    overall_title = f"Level {overall_lvl}"

    return {
        "subjects": levels_result,
        "overall": {
            "level": overall_lvl,
            "title": overall_title,
            "total_xp": total_xp
        }
    }


def create_quiz_session(category: str, level: int = 1, count: int = 5) -> List[Dict]:
    """
    Creates a new quiz session with `count` questions filtered by category and level.
    """
    all_qs = get_questions(category, level)
    if not all_qs:
        # Fallback to any level if specific level has no questions
        all_qs = get_questions(category)

    random.shuffle(all_qs)
    selected_qs = all_qs[:count]
    session = []

    for q in selected_qs:
        options = generate_options(q, category)
        session.append({
            "question": q.hint,
            "correct_answer": q.word,
            "options": options,
            "category": q.category,
            "level": q.level
        })

    return session


def evaluate_answer(question_text: str, user_answer: str, options: List[str], correct_answer: str) -> Dict:
    """Evaluates user answer against correct answer and options."""
    q = Question(question_text, correct_answer, options)
    is_correct = q.check_answer(user_answer, current_options=options)
    return {
        "is_correct": is_correct,
        "user_answer": user_answer,
        "correct_answer": correct_answer,
        "message": "Correct!" if is_correct else f"Not quite! The correct answer was: {correct_answer}"
    }


def run_cli_quiz():
    """Runs an interactive multi-level command-line quiz in the terminal."""
    print("=" * 55)
    print(" 🎯 RangerMate Multi-Level Subject Quiz (Python CLI)")
    print("=" * 55)

    categories = get_categories()
    print("\nSelect Subject Category:")
    for idx, cat in enumerate(categories, 1):
        print(f"  {idx}. {cat}")

    try:
        choice = int(input("\nEnter subject number (1-6): ").strip())
        category = categories[choice - 1]
    except (ValueError, IndexError):
        print("Invalid choice, defaulting to English.")
        category = "English"

    print(f"\nSelect Difficulty Level for {category}:")
    print("  1. Level 1 (Easy / Beginner)")
    print("  2. Level 2 (Medium / Intermediate)")
    print("  3. Level 3 (Hard / Advanced)")

    try:
        lvl_choice = int(input("\nEnter Level (1-3): ").strip())
        level = lvl_choice if lvl_choice in [1, 2, 3] else 1
    except ValueError:
        level = 1

    level_names = {1: "Easy / Beginner", 2: "Medium / Intermediate", 3: "Hard / Advanced"}
    session = create_quiz_session(category, level=level, count=5)
    score = 0

    print(f"\n🚀 Starting Quiz: {category} - Level {level} ({level_names[level]})\n")

    for i, item in enumerate(session, 1):
        print(f"Question {i} of 5 [Level {item['level']}]:")
        print(f"❓ {item['question']}")

        prefixes = ['A', 'B', 'C', 'D']
        for p, opt in zip(prefixes, item['options']):
            print(f"   [{p}] {opt}")

        user_input = input("\nYour answer (A, B, C, D or option text): ").strip()

        res = evaluate_answer(
            item['question'],
            user_input,
            item['options'],
            item['correct_answer']
        )

        if res['is_correct']:
            print("✨ ✅ Correct!\n")
            score += 1
        else:
            print(f"❌ {res['message']}\n")

    print("=" * 55)
    print(f"🎉 Quiz Complete! Your Score: {score} / 5 in {category} Level {level}")
    print("=" * 55)


if __name__ == "__main__":
    run_cli_quiz()
