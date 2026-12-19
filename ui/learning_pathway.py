import json
from pathlib import Path

import streamlit as st

from agents.curriculum_sequencing_agent import CurriculumSequencingAgent

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def generate_pathway(student_id, completed):
    agent = st.session_state["diagnostic_agent"]
    curriculum_agent = CurriculumSequencingAgent(agent.message_log)
    return curriculum_agent.generate_learning_pathway(student_id, completed)

def show_learning_pathway(db):
    st.header("My Personalised Learning Pathway")

    profile = st.session_state.get("student_profile")
    diagnosis = st.session_state.get("diagnostic_results")

    if not profile:
        st.warning("Please complete your Student Profile first.")
        return

    student_id = profile["student_id"]

    if not diagnosis or diagnosis.get("student_id") != student_id:
        st.warning("Please complete the Diagnostic Assessment before generating your learning pathway.")
        return

    st.session_state.setdefault("completed_resources", [])
    st.session_state.setdefault("lesson_quiz_results", {})

    completed = st.session_state["completed_resources"]

    st.write(f"Your personalised learning recommendations, {profile['student_name']}.")

    content_file = PROJECT_ROOT / "data" / "learning_content.json"
    with open(content_file, "r", encoding="utf-8") as file:
        content = json.load(file)

    content_lookup = {item["resource_id"]: item for item in content}

    if "learning_pathway" not in st.session_state or st.button("Generate My Learning Pathway"):
        st.session_state["learning_pathway"] = generate_pathway(student_id, completed)

    pathway = st.session_state["learning_pathway"]
    resources = pathway["recommended_resources"]

    st.success("Your personalised learning pathway is ready!")
    st.subheader("Your Learning Profile")
    st.write(f"**Proficiency:** {pathway['proficiency']}")

    st.subheader("Your Learning Priorities")
    for skill in pathway["learning_priorities"]:
        st.write(skill.title())

    st.divider()
    st.subheader("Recommended Learning Resources")
    st.write(f"**Completed lessons:** {len(completed)}")

    if not resources:
        st.info("No new resources are currently available. Complete your existing learning activities first.")
    else:
        for number, resource in enumerate(resources, 1):
            with st.container(border=True):
                st.markdown(f"**{number}. {resource['topic']}**")
                st.write(f"Skill: {resource['skill'].title()}")
                st.write(f"Difficulty: {resource['difficulty'].title()}")
                st.write(f"Learning format: {resource['resource_type'].title()}")
                st.write(resource["description"])
                st.caption(f"Recommendation score: {resource['utility_score']:.2f}")

                if resource["resource_id"] in completed:
                    st.success("Completed")

    st.divider()
    st.subheader("Open a Learning Lesson")

    available = [
        item for item in resources
        if item["resource_id"] in content_lookup and item["resource_id"] not in completed
    ]

    if not available:
        st.info("There are no new lessons to open right now. Generate your pathway after completing available lessons.")
    else:
        topics = {item["resource_id"]: item["topic"] for item in available}

        selected_id = st.selectbox(
            "Choose a recommended lesson",
            list(topics),
            format_func=lambda item_id: topics[item_id]
        )

        lesson = content_lookup[selected_id]

        st.markdown("---")
        st.subheader(lesson["lesson_title"])
        st.write(lesson["introduction"])

        for section in lesson["sections"]:
            st.markdown(f"### {section['heading']}")
            st.write(section["content"])

        st.markdown("### Examples")
        for example in lesson["examples"]:
            if "word" in example:
                st.write(f"**{example['word']}**")
                st.write(example["meaning"])
                st.caption(example["sentence"])
            else:
                st.write(f"**{example['sentence']}**")
                st.caption(
                    f"Subject: {example['subject']} | Verb: {example['verb']} | Object: {example['object']}"
                )

        st.divider()
        st.subheader("Test Your Understanding")

        questions = lesson["practice_questions"]

        with st.form(f"lesson_quiz_{selected_id}"):
            answers = []

            for number, question in enumerate(questions, 1):
                st.markdown(f"**Question {number}: {question['question']}**")
                answers.append(st.radio(
                    "Select your answer:",
                    question["options"],
                    index=None,
                    key=f"lesson_answer_{selected_id}_{number - 1}"
                ))

            quiz_submitted = st.form_submit_button("Submit Practice Answers")

        if quiz_submitted:
            if any(answer is None for answer in answers):
                st.warning("Please answer all practice questions before submitting.")
            else:
                correct = sum(
                    answer == question["correct_answer"]
                    for answer, question in zip(answers, questions)
                )
                total = len(questions)
                score = round(correct / total * 100, 2)

                db.save_quiz_result(student_id, selected_id, score, total, correct)

                st.session_state["lesson_quiz_results"][selected_id] = {
                    "score": score,
                    "correct": correct,
                    "total": total
                }

                if score >= 66.67 and selected_id not in completed:
                    db.save_lesson_progress(student_id, selected_id)
                    completed.append(selected_id)
                    st.session_state["learning_pathway"] = generate_pathway(student_id, completed)

                st.rerun()

        result = st.session_state["lesson_quiz_results"].get(selected_id)

        if result:
            st.markdown("### Practice Results")
            st.metric("Your Score", f"{result['score']:.2f}%")
            st.write(f"You answered {result['correct']} out of {result['total']} questions correctly.")

            for number, question in enumerate(questions, 1):
                st.markdown(f"**Question {number}: {question['question']}**")
                st.write(f"Correct answer: {question['correct_answer']}")
                st.caption(question["explanation"])

            if result["score"] >= 66.67:
                st.success("Well done! You achieved the required score. This lesson is completed!")
            else:
                st.warning("You need at least 2 correct answers out of 3 to complete this lesson. Review the lesson and try again.")
                