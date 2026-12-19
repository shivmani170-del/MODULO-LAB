"""Interactive Practice and Quiz Bank (Python-verified questions & grading)."""

from __future__ import annotations

from typing import Any, Dict, List

QUIZ_QUESTIONS: List[Dict[str, Any]] = [
    # Beginner
    {
        "id": "q1",
        "difficulty": "beginner",
        "topic": "Modular Arithmetic",
        "type": "mcq",
        "question": "What is 100 mod 7?",
        "options": ["1", "2", "3", "5"],
        "answer": "2",
        "explanation": "100 = 7 × 14 + 2, so the remainder is 2. If today is Monday, 100 days later is Wednesday.",
    },
    {
        "id": "q2",
        "difficulty": "beginner",
        "topic": "Negative Modular Arithmetic",
        "type": "numerical",
        "question": "Compute the non-negative remainder of -17 mod 5 (0 ≤ r < 5).",
        "answer": "3",
        "explanation": "-17 = 5 × (-4) + 3, so -17 mod 5 = 3.",
    },
    {
        "id": "q3",
        "difficulty": "beginner",
        "topic": "Congruences",
        "type": "mcq",
        "question": "Which pair is congruent modulo 10?",
        "options": ["23 and 13", "23 and 4", "19 and 8", "42 and 13"],
        "answer": "23 and 13",
        "explanation": "23 - 13 = 10, which is divisible by 10 (both leave remainder 3).",
    },
    {
        "id": "q4",
        "difficulty": "beginner",
        "topic": "Calendar & Clock (Real-Life)",
        "type": "mcq",
        "question": "On a 12-hour clock, if it is 10:00 now, what hour will it be after 27 hours?",
        "options": ["1:00", "2:00", "3:00", "11:00"],
        "answer": "1:00",
        "explanation": "(10 + 27) mod 12 = 37 mod 12 = 1, so the clock shows 1:00.",
    },
    {
        "id": "q5",
        "difficulty": "beginner",
        "topic": "Seasonal Cycle",
        "type": "mcq",
        "question": "Starting in March (month 3), which month is 15 months later using modulo 12?",
        "options": ["May (5)", "June (6)", "July (7)", "April (4)"],
        "answer": "June (6)",
        "explanation": "((3 - 1 + 15) mod 12) + 1 = (17 mod 12) + 1 = 5 + 1 = 6 (June).",
    },
    # Intermediate
    {
        "id": "q6",
        "difficulty": "intermediate",
        "topic": "Linear Congruences",
        "type": "mcq",
        "question": "How many distinct solutions modulo 6 does 2x ≡ 4 (mod 6) have?",
        "options": ["0", "1", "2", "3"],
        "answer": "2",
        "explanation": "gcd(2, 6) = 2 divides 4, so there are exactly 2 solutions modulo 6: x ≡ 2 and x ≡ 5 (mod 6).",
    },
    {
        "id": "q7",
        "difficulty": "intermediate",
        "topic": "Remainder Theorem",
        "type": "numerical",
        "question": "By the Remainder Theorem, what is the remainder when P(x) = x³ - 2x + 5 is divided by (x - 3)?",
        "answer": "26",
        "explanation": "P(3) = 3³ - 2(3) + 5 = 27 - 6 + 5 = 26.",
    },
    {
        "id": "q8",
        "difficulty": "intermediate",
        "topic": "Chinese Remainder Theorem",
        "type": "numerical",
        "question": "Find the smallest non-negative integer x satisfying x ≡ 2 (mod 3) and x ≡ 3 (mod 5).",
        "answer": "8",
        "explanation": "Testing residues ≡ 3 (mod 5): 3, 8, 13... Here 8 mod 3 = 2 and 8 mod 5 = 3, so x ≡ 8 (mod 15).",
    },
    {
        "id": "q9",
        "difficulty": "intermediate",
        "topic": "Linear Diophantine Equations",
        "type": "mcq",
        "question": "Does the Diophantine equation 6x + 9y = 14 have any integer solutions (x, y)?",
        "options": [
            "Yes, infinitely many",
            "Yes, exactly one",
            "No, because gcd(6, 9) = 3 does not divide 14",
            "No, because 14 is even",
        ],
        "answer": "No, because gcd(6, 9) = 3 does not divide 14",
        "explanation": "ax + by = c has integer solutions if and only if gcd(a, b) divides c. Since 3 ∤ 14, no integer solution exists.",
    },
    {
        "id": "q10",
        "difficulty": "intermediate",
        "topic": "ISBN-10 Verification",
        "type": "mcq",
        "question": "ISBN-10 check digits use weights 10 down to 1 modulo which number?",
        "options": ["9", "10", "11", "13"],
        "answer": "11",
        "explanation": "ISBN-10 uses prime modulus 11 (with 'X' representing 10) so single-digit errors and adjacent transpositions are caught.",
    },
    # Advanced
    {
        "id": "q11",
        "difficulty": "advanced",
        "topic": "Euler's Theorem",
        "type": "numerical",
        "question": "What is Euler's totient φ(10)?",
        "answer": "4",
        "explanation": "10 = 2 × 5, so φ(10) = (2 - 1)(5 - 1) = 4 (coprimes: 1, 3, 7, 9). Thus 3⁴ ≡ 1 (mod 10).",
    },
    {
        "id": "q12",
        "difficulty": "advanced",
        "topic": "Fermat's Little Theorem",
        "type": "numerical",
        "question": "Using Fermat's Little Theorem, compute 2^10 mod 7.",
        "answer": "2",
        "explanation": "Since 7 is prime, 2⁶ ≡ 1 (mod 7). Thus 2¹⁰ = 2⁶ · 2⁴ ≡ 1 · 16 ≡ 2 (mod 7).",
    },
    {
        "id": "q13",
        "difficulty": "advanced",
        "topic": "Wilson's Theorem",
        "type": "mcq",
        "question": "According to Wilson's Theorem, for any prime p, what is (p - 1)! mod p?",
        "options": ["0", "1", "p - 1 (i.e. -1 mod p)", "p - 2"],
        "answer": "p - 1 (i.e. -1 mod p)",
        "explanation": "Wilson's Theorem states (p - 1)! ≡ -1 ≡ p - 1 (mod p) if and only if p is prime.",
    },
    {
        "id": "q14",
        "difficulty": "advanced",
        "topic": "RSA Cryptography",
        "type": "numerical",
        "question": "In RSA with p = 61 and q = 53, what is φ(n) = (p - 1)(q - 1)?",
        "answer": "3120",
        "explanation": "φ(3233) = (61 - 1)(53 - 1) = 60 × 52 = 3120.",
    },
    {
        "id": "q15",
        "difficulty": "advanced",
        "topic": "RSA Encryption",
        "type": "numerical",
        "question": "In RSA with public key (e = 17, n = 3233), what is the ciphertext C for message M = 65?",
        "answer": "2790",
        "explanation": "C = 65¹⁷ mod 3233 = 2790, and decrypting 2790²⁷⁵³ mod 3233 recovers 65.",
    },
]


def get_quiz_questions(difficulty: str = "all") -> List[Dict[str, Any]]:
    diff = (difficulty or "all").strip().lower()
    if diff == "all":
        items = QUIZ_QUESTIONS
    else:
        items = [q for q in QUIZ_QUESTIONS if q["difficulty"] == diff]
    # Return sanitized view (without exposing answer until checked, or return full for instant client+server check)
    return [
        {
            "id": q["id"],
            "difficulty": q["difficulty"],
            "topic": q["topic"],
            "type": q["type"],
            "question": q["question"],
            "options": q.get("options", []),
        }
        for q in items
    ]


def check_quiz_answer(question_id: str, user_answer: Any) -> Dict[str, Any]:
    for q in QUIZ_QUESTIONS:
        if q["id"] == question_id:
            ans_str = str(user_answer or "").strip()
            is_correct = ans_str.lower() == str(q["answer"]).strip().lower()
            return {
                "ok": True,
                "id": q["id"],
                "user_answer": ans_str,
                "correct_answer": q["answer"],
                "is_correct": is_correct,
                "explanation": q["explanation"],
            }
    return {"ok": False, "error": f"Unknown question id '{question_id}'."}
