import json
from pathlib import Path

from communication.message_log import MessageLog

class CurriculumSequencingAgent:
    """Agent 2: Creates personalised English-learning pathways."""

    def __init__(self, message_log):
        resources_file = (
            Path(__file__).resolve().parent.parent
            / "data" / "learning_resources.json"
        )

        with open(resources_file, "r", encoding="utf-8") as file:
            self.resources = json.load(file)

        self.message_log = message_log
        self.agent_name = "Curriculum Sequencing Agent"


    def receive_diagnosis(self, student_id):
        messages = self.message_log.get_messages(
            receiver=self.agent_name
        )

        for message in reversed(messages):
            if not isinstance(message, dict):
                continue

            if (
                message.get("sender") != "Student Diagnostic Agent"
                or message.get("performative") != "INFORM"
            ):
                continue

            content = message.get("content")

            if not isinstance(content, dict):
                continue

            if content.get("student_id") != student_id:
                continue

            required_fields = [
                "overall_score",
                "proficiency",
                "skill_scores",
                "strengths",
                "weaknesses",
                "preferences"
            ]

            if not all(field in content for field in required_fields):
                continue

            if (
                not isinstance(content["overall_score"], (int, float))
                or isinstance(content["overall_score"], bool)
                or not 0 <= content["overall_score"] <= 100
            ):
                continue

            if content["proficiency"] not in [
                "Beginner",
                "Elementary",
                "Lower-intermediate"
            ]:
                continue

            if (
                not isinstance(content["skill_scores"], dict)
                or not content["skill_scores"]
            ):
                continue

            if not all(
                isinstance(skill, str)
                and isinstance(score, (int, float))
                and not isinstance(score, bool)
                and 0 <= score <= 100
                for skill, score in content["skill_scores"].items()
            ):
                continue

            if not all(
                isinstance(content[field], list)
                and all(isinstance(item, str) for item in content[field])
                for field in ["strengths", "weaknesses"]
            ):
                continue

            if not isinstance(content["preferences"], dict):
                continue

            return content

        raise ValueError(
            f"No valid diagnostic message found for student {student_id}."
        )

    def identify_learning_priorities(self, diagnosis):
        weaknesses = diagnosis["weaknesses"]
        scores = diagnosis["skill_scores"]

        if weaknesses:
            return weaknesses

        if all(score == 100 for score in scores.values()):
            return []

        return [min(scores, key=scores.get)]

    def calculate_difficulty_suitability(
        self, resource_difficulty, proficiency
    ):
        levels = {
            "beginner": 1,
            "elementary": 2,
            "lower-intermediate": 3
        }

        target = levels.get(proficiency.lower(), 1)
        resource = levels.get(resource_difficulty.lower(), 1)
        difference = abs(target - resource)

        if difference == 0:
            return 1.0
        if difference == 1:
            return 0.7
        return 0.3

    def calculate_preference_match(self, resource_type, preferences):
        preferred = preferences.get("preferred_resource_types", [])

        if not preferred:
            return 0.5

        def normalise(value):
            value = value.lower().strip()
            return value[:-1] if value.endswith("s") else value

        preferred = [normalise(item) for item in preferred]
        return 1.0 if normalise(resource_type) in preferred else 0.0

    def calculate_utility(self, resource, diagnosis, learning_priorities):
        skill_score = diagnosis["skill_scores"].get(resource["skill"], 0)
        relevance = 1 - skill_score / 100

        if resource["skill"] in learning_priorities:
            relevance = max(relevance, 0.5)

        difficulty = self.calculate_difficulty_suitability(
            resource["difficulty"], diagnosis["proficiency"]
        )

        preference = self.calculate_preference_match(
            resource["resource_type"], diagnosis["preferences"]
        )

        # prerequisites are checked before calculating utility
        readiness = 1.0

        utility = (
            0.35 * relevance
            + 0.20 * difficulty
            + 0.30 * preference
            + 0.15 * readiness
        )

        return round(utility, 4)
    
    def is_valid_resource(self, resource):
        """Check whether a learning resource has valid information."""

        if not isinstance(resource, dict):
            return False

        required_fields = [
            "resource_id",
            "topic",
            "skill",
            "difficulty",
            "resource_type",
            "prerequisites",
            "description"
        ]

        if not all(field in resource for field in required_fields):
            return False

        if not all(
            isinstance(resource[field], str) and resource[field].strip()
            for field in [
                "resource_id",
                "topic",
                "skill",
                "difficulty",
                "resource_type",
                "description"
            ]
        ):
            return False

        if resource["difficulty"].lower() not in [
            "beginner",
            "elementary",
            "lower-intermediate"
        ]:
            return False

        if (
            not isinstance(resource["prerequisites"], list)
            or not all(
                isinstance(item, str)
                for item in resource["prerequisites"]
            )
        ):
            return False

        return True

    def generate_learning_pathway(
        self, student_id, completed_resources=None
    ):
        completed = completed_resources or []
        diagnosis = self.receive_diagnosis(student_id)

        priorities = self.identify_learning_priorities(diagnosis)
        ranked_resources = []

        for resource in self.resources:
            if not self.is_valid_resource(resource):
                print("Skipping invalid learning resource.")
                continue
            
            if resource["resource_id"] in completed:
                continue

            if not all(
                item in completed for item in resource["prerequisites"]
            ):
                continue

            ranked_resources.append({
                "resource_id": resource["resource_id"],
                "topic": resource["topic"],
                "skill": resource["skill"],
                "difficulty": resource["difficulty"],
                "resource_type": resource["resource_type"],
                "utility_score": self.calculate_utility(
                    resource, diagnosis, priorities
                ),
                "description": resource["description"]
            })

        ranked_resources.sort(
            key=lambda item: item["utility_score"],
            reverse=True
        )

        pathway = {
            "student_id": student_id,
            "proficiency": diagnosis["proficiency"],
            "learning_priorities": priorities,
            "recommended_resources": ranked_resources
        }

        self.message_log.send_message(
            sender=self.agent_name,
            receiver="Student",
            performative="PROPOSE",
            content=pathway
        )

        return pathway
