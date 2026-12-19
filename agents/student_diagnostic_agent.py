import json
from pathlib import Path

from communication.message_log import MessageLog

class StudentDiagnosticAgent:
    """Agent 1: Analyses a student's English assessment results."""

    def __init__(self):
        questions_file = (
            Path(__file__).resolve().parent.parent
            / "data" / "assessment_questions.json"
        )

        with open(questions_file, "r", encoding="utf-8") as file:
            self.questions = json.load(file)

        self.message_log = MessageLog()

    def evaluate_answers(self, student_answers):
        if not isinstance(student_answers, dict):
            raise ValueError("Student answers must be provided as a dictionary.")

        for question in self.questions:
            question_id = question["question_id"]

            if question_id not in student_answers:
                raise ValueError(
                    f"Answer missing for question {question_id}."
                )

            answer = student_answers[question_id]

            if not isinstance(answer, str) or not answer.strip():
                raise ValueError(
                    f"Invalid answer for question {question_id}."
                )

        skill_results = {}

        for question in self.questions:
            skill = question["skill"]

            results = skill_results.setdefault(
                skill, {"correct": 0, "total": 0}
            )

            results["total"] += 1

            if (
                student_answers[question["question_id"]]
                == question["correct_answer"]
            ):
                results["correct"] += 1

        skill_scores = {
            skill: round(
                results["correct"] / results["total"] * 100, 2
            )
            for skill, results in skill_results.items()
        }

        return skill_scores, skill_results

    def identify_strengths_and_weaknesses(self, skill_scores):
        strengths = [
            skill for skill, score in skill_scores.items()
            if score >= 75
        ]

        weaknesses = [
            skill for skill, score in skill_scores.items()
            if score < 50
        ]

        return strengths, weaknesses

    def estimate_proficiency(self, overall_score):
        if overall_score < 50:
            return "Beginner"
        if overall_score < 75:
            return "Elementary"
        return "Lower-intermediate"

    def diagnose_student(self, student_id, student_answers, preferences=None):
        skill_scores, skill_results = self.evaluate_answers(student_answers)

        total_correct = sum(
            result["correct"] for result in skill_results.values()
        )
        total_questions = sum(
            result["total"] for result in skill_results.values()
        )

        overall_score = round(
            total_correct / total_questions * 100, 2
        ) if total_questions else 0.0

        strengths, weaknesses = (
            self.identify_strengths_and_weaknesses(skill_scores)
        )

        diagnosis = {
            "student_id": student_id,
            "overall_score": overall_score,
            "proficiency": self.estimate_proficiency(overall_score),
            "skill_scores": skill_scores,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "preferences": preferences or {}
        }

        self.message_log.send_message(
            sender="Student Diagnostic Agent",
            receiver="Curriculum Sequencing Agent",
            performative="INFORM",
            content=diagnosis
        )

        return diagnosis
