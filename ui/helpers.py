from agents.student_diagnostic_agent import StudentDiagnosticAgent

def load_student_data(db, student_id, session_state):
    """Restore a saved profile, diagnosis and learning progress."""

    profile = db.get_student(student_id)

    if not profile:
        return False

    session_state["student_profile"] = profile
    session_state.pop("learning_pathway", None)

    # rebuildng the agent msg log for the restored diagnosis
    diagnostic_agent = StudentDiagnosticAgent()
    session_state["diagnostic_agent"] = diagnostic_agent

    diagnosis = db.get_latest_diagnostic_result(student_id)

    if diagnosis:
        diagnosis["student_id"] = student_id
        diagnosis["preferences"] = profile.get("preferences", {})
        session_state["diagnostic_results"] = diagnosis

        diagnostic_agent.message_log.send_message(
            sender="Student Diagnostic Agent",
            receiver="Curriculum Sequencing Agent",
            performative="INFORM",
            content=diagnosis
        )
    else:
        session_state.pop("diagnostic_results", None)

    session_state["completed_resources"] = db.get_completed_lessons(
        student_id
    )

    # db return newest quiz attempt first
    latest_results = {}
    for result in db.get_quiz_results(student_id):
        resource_id = result["resource_id"]

        if resource_id not in latest_results:
            latest_results[resource_id] = {
                "score": result["score"],
                "correct": result["correct_answers"],
                "total": result["total_questions"]
            }

    session_state["lesson_quiz_results"] = latest_results
    return True
