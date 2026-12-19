import streamlit as st

from ui.helpers import load_student_data

def show_student_profile(db):
    st.header("Student Profile")
    st.write(
        "Tell us a little about yourself so AsLo can personalise your English learning experience."
    )

    existing_profile = st.session_state.get("student_profile", {})

    st.subheader("Already have an account?")
    with st.form("load_student_form"):
        lookup_id = st.text_input(
            "Enter your Student ID", placeholder="Example: STU001"
        )
        load_submitted = st.form_submit_button("Load My Profile")

    if load_submitted:
        if not lookup_id.strip():
            st.warning("Please enter your Student ID.")
        else:
            try:
                if load_student_data(db, lookup_id.strip(), st.session_state):
                    st.success(
                        "Your profile and learning progress have been successfully restored!"
                    )
                    st.rerun()
                else:
                    st.error("No saved profile found for this Student ID.")
            except Exception as error:
                st.error(f"Could not load student data: {error}")

    st.divider()

    with st.form("student_profile_form"):
        st.subheader("Personal Information")

        name = st.text_input(
            "Student Name", value=existing_profile.get("student_name", ""), placeholder="Enter your name"
        )
        student_id = st.text_input(
            "Student ID", value=existing_profile.get("student_id", ""), placeholder="Example: STU001"
        )

        col1, col2 = st.columns(2)
        grades = ["Grade 6", "Grade 7", "Grade 8", "Grade 9"]
        current_grade = existing_profile.get("grade", "Grade 6")

        with col1:
            grade = st.selectbox(
                "School Grade",
                grades,
                index=grades.index(current_grade)
            )

        with col2:
            age = st.number_input(
                "Age",
                min_value=10,
                max_value=16,
                value=int(existing_profile.get("age", 12))
            )

        st.divider()
        st.subheader("Learning Preferences")

        preference_options = [
            "videos", "notes", "examples", "exercises", "flashcards", "reading"
        ]
        current_preferences = existing_profile.get(
            "preferences", {}
        ).get("preferred_resource_types", ["videos", "exercises"])

        preferences = st.multiselect(
            "How do you prefer to learn English?",
            preference_options,
            default=current_preferences
        )

        goals = [
            "Improve grammar",
            "Improve vocabulary",
            "Improve reading skills",
            "Improve writing skills",
            "Improve overall English"
        ]
        current_goal = existing_profile.get(
            "learning_goal", "Improve overall English"
        )

        goal = st.selectbox(
            "What is your main English learning goal?",
            goals,
            index=goals.index(current_goal)
        )

        submitted = st.form_submit_button(
            "Save My Profile",
            use_container_width=True
        )

    if submitted:
        if not name.strip() or not student_id.strip():
            st.error("Please enter your name and student ID.")
        elif not preferences:
            st.error("Please select at least one learning preference.")
        else:
            profile = {
                "student_id": student_id.strip(),
                "student_name": name.strip(),
                "grade": grade,
                "age": int(age),
                "preferences": {
                    "preferred_resource_types": preferences
                },
                "learning_goal": goal
            }

            try:
                db.save_student(profile)
                st.session_state["student_profile"] = profile
                st.success(f"Profile saved successfully! Welcome, {name.strip()}!")
                st.rerun()
            except Exception as error:
                st.error(f"Could not save student profile: {error}")

    # showing the currently loaded profile
    profile = st.session_state.get("student_profile")
    if profile:
        st.divider()
        st.subheader("Your Learning Profile")
        st.write("Here is a summary of your personal and learning information.")

        columns = st.columns(3)
        cards = [
            ("STUDENT", profile["student_name"], profile["student_id"]),
            ("EDUCATION", profile["grade"], f"Age: {profile['age']}"),
            ("LEARNING GOAL", profile["learning_goal"], "")
        ]

        for column, (label, heading, detail) in zip(columns, cards):
            with column:
                st.html(
                    f"""
                    <div style="background:white; border:1px solid #E8D5C0; border-radius:12px; padding:18px; min-height:125px;">
                        <p style="color:#8A6046; font-size:12px; margin:8px 0 4px;"> {label} </p>
                        <h3 style="margin:0; font-size:17px;">{heading}</h3>
                        <p style="font-size:12px; margin-top:5px;">{detail}</p>
                    </div>
                    """
                )

        st.html(
            """
            <div style="background:#F1E5D8; border-radius:12px; padding:18px; margin-top:15px;">
                <h4 style="margin:0;">Learning Preferences</h4>
            </div>
            """
        )

        labels = {
            "videos": "Videos",
            "notes": "Notes",
            "examples": "Examples",
            "exercises": "Exercises",
            "flashcards": "Flashcards",
            "reading": "Reading"
        }
        selected = profile["preferences"]["preferred_resource_types"]
        st.write("  •  ".join(labels.get(item, item.title()) for item in selected))
