import streamlit as st

def show_diagnostic_assessment(db, questions):
    st.header("English Diagnostic Assessment")
    st.write(
        "Answer the following questions to help AsLo understand your current English proficiency."
    )

    profile = st.session_state.get("student_profile")

    if not profile:
        st.warning(
            "Please complete your Student Profile before starting the diagnostic assessment."
        )
        return

    st.write(
        f"**Student:** {profile['student_name']} "
        f"| **Student ID:** {profile['student_id']} "
        f"| **Grade:** {profile['grade']}"
    )

    # showing the current student latest diagnostic results
    diagnosis = st.session_state.get("diagnostic_results")

    if diagnosis and diagnosis["student_id"] == profile["student_id"]:
        st.divider()
        st.header("Your Diagnostic Results")
        st.write(f"Results for **{profile['student_name']}**")

        col1, col2 = st.columns(2)
        col1.metric("Overall Score", f"{diagnosis['overall_score']}%")
        col2.metric("English Proficiency", diagnosis["proficiency"])

        st.subheader("Skill-wise Performance")

        for skill, score in diagnosis["skill_scores"].items():
            st.write(f"**{skill.capitalize()} – {score}%**")
            st.progress(max(0.0, min(1.0, score / 100)))

        st.subheader("Your Strengths")

        if diagnosis["strengths"]:
            for skill in diagnosis["strengths"]:
                st.write(skill.capitalize())
        else:
            st.write("Continue practising to develop your strengths.")

        st.subheader("Areas to Improve")

        if diagnosis["weaknesses"]:
            for skill in diagnosis["weaknesses"]:
                st.write(skill.capitalize())
        else:
            st.write("Great work! No major weak areas were identified.")

        st.info(
            "Your diagnostic results are ready to create your personalised learning pathway."
        )

        st.divider()
        st.subheader("Retake Your Diagnostic Assessment")

    else:
        st.info(
            "You have not completed a diagnostic assessment yet. Complete the questions to discover your English level."
        )

    st.info(
        "This assessment contains 16 questions covering Grammar, Vocabulary, Reading and Writing."
    )
    st.progress(0, text=f"{len(questions)} questions")
    answers = {}

    with st.form("diagnostic_assessment_form"):
        current_skill = None

        for number, question in enumerate(questions, start=1):
            skill = question["skill"].capitalize()

            if skill != current_skill:
                st.divider()
                st.subheader(skill)
                current_skill = skill

            st.markdown(f"**Question {number} – {question['topic']}**")
            st.write(question["question"])

            answers[question["question_id"]] = st.radio(
                "Choose your answer:",
                question["options"],
                index=None,
                key=f"answer_{question['question_id']}",
                label_visibility="collapsed"
            )

        st.divider()

        submitted = st.form_submit_button(
            "Submit My Assessment",
            use_container_width=True
        )

    if submitted:
        unanswered = [
            question["question_id"]
            for question in questions
            if not answers.get(question["question_id"])
        ]

        if unanswered:
            st.error(
                f"You have {len(unanswered)} unanswered question(s). Please answer all questions."
            )

        else:
            agent = st.session_state["diagnostic_agent"]

            diagnosis = agent.diagnose_student(
                student_id=profile["student_id"],
                student_answers=answers,
                preferences=profile["preferences"]
            )

            st.session_state["diagnostic_results"] = diagnosis

            db.save_diagnostic_result(
                profile["student_id"],
                diagnosis
            )

            st.success(
                "Assessment submitted successfully! Your English skills have been analysed."
            )
            st.rerun()
