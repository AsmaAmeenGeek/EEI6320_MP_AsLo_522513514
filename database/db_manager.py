import json
import sqlite3
from pathlib import Path
from contextlib import contextmanager

DATABASE_PATH = Path(__file__).resolve().parent / "aslo.db"

class DatabaseManager:

    def __init__(self, database_path=DATABASE_PATH):
        self.database_path = Path(database_path)
        self.create_tables()

    @contextmanager
    def get_connection(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def create_tables(self):
        with self.get_connection() as connection:
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS students (
                    student_id TEXT PRIMARY KEY,
                    student_name TEXT NOT NULL,
                    grade TEXT,
                    age INTEGER,
                    preferences TEXT,
                    learning_goal TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS diagnostic_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    overall_score REAL,
                    proficiency TEXT,
                    skill_scores TEXT,
                    strengths TEXT,
                    weaknesses TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students(student_id)
                );

                CREATE TABLE IF NOT EXISTS lesson_progress (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    resource_id TEXT NOT NULL,
                    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students(student_id),
                    UNIQUE(student_id, resource_id)
                );

                CREATE TABLE IF NOT EXISTS quiz_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    resource_id TEXT NOT NULL,
                    score REAL NOT NULL,
                    total_questions INTEGER,
                    correct_answers INTEGER,
                    attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students(student_id)
                );
            """)

    def save_student(self, profile):
        with self.get_connection() as connection:
            connection.execute("""
                INSERT INTO students (
                    student_id, student_name, grade, age,
                    preferences, learning_goal
                )
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(student_id) DO UPDATE SET
                    student_name = excluded.student_name,
                    grade = excluded.grade,
                    age = excluded.age,
                    preferences = excluded.preferences,
                    learning_goal = excluded.learning_goal
            """, (
                profile["student_id"],
                profile["student_name"],
                profile["grade"],
                profile["age"],
                json.dumps(profile["preferences"]["preferred_resource_types"]),
                profile["learning_goal"]
            ))

    def get_student(self, student_id):
        with self.get_connection() as connection:
            student = connection.execute(
                "SELECT * FROM students WHERE student_id = ?",
                (student_id,)
            ).fetchone()

        if student is None:
            return None

        return {
            "student_id": student["student_id"],
            "student_name": student["student_name"],
            "grade": student["grade"],
            "age": student["age"],
            "preferences": {
                "preferred_resource_types": json.loads(student["preferences"])
            },
            "learning_goal": student["learning_goal"]
        }

    def save_diagnostic_result(self, student_id, results):
        with self.get_connection() as connection:
            connection.execute("""
                INSERT INTO diagnostic_results (
                    student_id, overall_score, proficiency,
                    skill_scores, strengths, weaknesses
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                student_id,
                results["overall_score"],
                results["proficiency"],
                json.dumps(results["skill_scores"]),
                json.dumps(results["strengths"]),
                json.dumps(results["weaknesses"])
            ))

    def get_latest_diagnostic_result(self, student_id):
        with self.get_connection() as connection:
            result = connection.execute("""
                SELECT * FROM diagnostic_results
                WHERE student_id = ?
                ORDER BY created_at DESC, id DESC
                LIMIT 1
            """, (student_id,)).fetchone()

        if result is None:
            return None

        return {
            "overall_score": result["overall_score"],
            "proficiency": result["proficiency"],
            "skill_scores": json.loads(result["skill_scores"]),
            "strengths": json.loads(result["strengths"]),
            "weaknesses": json.loads(result["weaknesses"])
        }

    def get_first_diagnostic_result(self, student_id):
        with self.get_connection() as connection:
            result = connection.execute("""
                SELECT * FROM diagnostic_results
                WHERE student_id = ?
                ORDER BY created_at ASC, id ASC
                LIMIT 1
            """, (student_id,)).fetchone()

        if result is None:
            return None

        return {
            "overall_score": result["overall_score"],
            "proficiency": result["proficiency"],
            "skill_scores": json.loads(result["skill_scores"]),
            "strengths": json.loads(result["strengths"]),
            "weaknesses": json.loads(result["weaknesses"])
        }
        
    def get_diagnostic_attempt_count(self, student_id):
        with self.get_connection() as connection:
            result = connection.execute("""
                SELECT COUNT(*) AS total
                FROM diagnostic_results
                WHERE student_id = ?
            """, (student_id,)).fetchone()

        return result["total"]

    def save_lesson_progress(self, student_id, resource_id):
        with self.get_connection() as connection:
            connection.execute("""
                INSERT OR IGNORE INTO lesson_progress (student_id, resource_id)
                VALUES (?, ?)
            """, (student_id, resource_id))

    def get_completed_lessons(self, student_id):
        with self.get_connection() as connection:
            results = connection.execute(
                "SELECT resource_id FROM lesson_progress WHERE student_id = ?",
                (student_id,)
            ).fetchall()

        return [row["resource_id"] for row in results]

    def save_quiz_result(self, student_id, resource_id, score, total_questions, correct_answers):
        with self.get_connection() as connection:
            connection.execute("""
                INSERT INTO quiz_results (
                    student_id, resource_id, score,
                    total_questions, correct_answers
                )
                VALUES (?, ?, ?, ?, ?)
            """, (student_id, resource_id, score, total_questions, correct_answers))

    def get_quiz_results(self, student_id):
        with self.get_connection() as connection:
            results = connection.execute("""
                SELECT * FROM quiz_results
                WHERE student_id = ?
                ORDER BY attempted_at DESC, id DESC
            """, (student_id,)).fetchall()

        return [
            {
                "resource_id": row["resource_id"],
                "score": row["score"],
                "total_questions": row["total_questions"],
                "correct_answers": row["correct_answers"],
                "attempted_at": row["attempted_at"]
            }
            for row in results
        ]

if __name__ == "__main__":
    db = DatabaseManager()
    print("AsLo Database Initialised")
    print("Database:", DATABASE_PATH)
    print("Tables created successfully!")
