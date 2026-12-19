import json
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def show_progress_dashboard(db):
    st.header("Progress Dashboard")
    st.write(
        "Track your learning achievements and monitor your English language development."
    )

    profile = st.session_state.get("student_profile")
    diagnosis = st.session_state.get("diagnostic_results")

    if not profile:
        st.warning("Please complete your Student Profile first.")
        return

    if not diagnosis or diagnosis.get("student_id") != profile["student_id"]:
        st.warning(
            "Please complete the Diagnostic Assessment to view your learning progress."
        )
        return

    first_diagnosis = db.get_first_diagnostic_result(
        profile["student_id"]
    )

    attempt_count = db.get_diagnostic_attempt_count(
        profile["student_id"]
    )

    resources_file = PROJECT_ROOT / "data" / "learning_resources.json"
    with open(resources_file, "r", encoding="utf-8") as file:
        resources = json.load(file)

    completed = st.session_state.get("completed_resources", [])
    quiz_results = st.session_state.get("lesson_quiz_results", {})

    total = len(resources)
    completed_count = sum(
        1 for item in resources
        if item["resource_id"] in completed
    )
    progress = completed_count / total * 100 if total else 0

    st.subheader(f"Welcome back, {profile['student_name']}!")

    col1, col2, col3 = st.columns(3)
    col1.metric("Lessons Completed", f"{completed_count} / {total}")
    col2.metric("Overall Learning Progress", f"{progress:.1f}%")
    col3.metric("English Proficiency", diagnosis["proficiency"])

    # pre-test and post-test comparison
    st.divider()
    st.subheader("Pre-test and Post-test Evaluation")

    if first_diagnosis:
        pre_test_score = first_diagnosis["overall_score"]

        if attempt_count >= 2:
            post_test_score = diagnosis["overall_score"]
            improvement = post_test_score - pre_test_score

            col1, col2, col3 = st.columns(3)

            col1.metric("Pre-test Score", f"{pre_test_score:.1f}%")
            col2.metric("Post-test Score", f"{post_test_score:.1f}%")
            col3.metric(
                "Score Improvement",
                f"{improvement:+.1f}%",
                delta=f"{improvement:+.1f} percentage points"
            )

            if improvement > 0:
                st.success(
                    f"Great progress! Your assessment score has improved by {improvement:.1f} percentage points."
                )
            elif improvement < 0:
                st.warning(
                    "Your latest assessment score is lower than your initial score. Keep practising and try again!"
                )
            else:
                st.info(
                    "Your assessment score has remained the same. Continue practising to improve your English skills."
                )

        else:
            col1, col2, col3 = st.columns(3)

            col1.metric("Pre-test Score", f"{pre_test_score:.1f}%")
            col2.metric("Post-test Score", "—")
            col3.metric("Score Improvement", "—")

            st.info(
                "Complete more lessons and retake your diagnostic assessment to see your learning improvement."
            )

    st.divider()
    st.subheader("Overall Learning Progress")
    st.progress(progress / 100)
    st.caption(
        f"You have completed {completed_count} out of {total} available lessons."
    )

    st.divider()
    st.subheader("English Skill Performance")

    skill_scores = diagnosis.get("skill_scores", {})
    if skill_scores:
        st.bar_chart(skill_scores, y_label="Score (%)")
        for skill, score in skill_scores.items():
            st.write(f"**{skill}:** {score:.1f}%")
            st.progress(max(0.0, min(1.0, score / 100)))

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Your Strengths")
        strengths = diagnosis.get("strengths", [])
        if strengths:
            for skill in strengths:
                st.success(skill)
        else:
            st.info("Keep practising to develop your strengths.")

    with col2:
        st.subheader("Areas to Improve")
        weaknesses = diagnosis.get("weaknesses", [])
        if weaknesses:
            for skill in weaknesses:
                st.warning(skill)
        else:
            st.success("Great! No major improvement areas identified.")

    st.divider()
    st.subheader("Lesson Completion History")

    for resource in resources:
        resource_id = resource["resource_id"]

        if resource_id in completed:
            st.success(f"✓ {resource['topic']} - Completed")
        else:
            st.write(f"○ {resource['topic']} - Not completed")

        if resource_id in quiz_results:
            quiz = quiz_results[resource_id]
            st.caption(f"Latest quiz score: {quiz['score']:.1f}%")

    remaining = total - completed_count
    st.divider()
    st.subheader("Keep Learning!")

    if remaining:
        st.info(
            f"You have {remaining} lessons remaining. Continue following your personalised learning pathway."
        )
    else:
        st.success(
            "Congratulations! You have completed all available learning lessons!"
        )
