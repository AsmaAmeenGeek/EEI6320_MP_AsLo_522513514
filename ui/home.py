import streamlit as st

def show_home():
    st.html(
        """
        <div style="background:linear-gradient(120deg,#6F4933,#A87955);
                    border-radius:18px; padding:38px 35px; margin-bottom:25px;">
            <div style="color:#F5E6C8; font-size:13px; font-weight:700;
                        letter-spacing:2px; margin-bottom:12px;">
                WELCOME TO YOUR LEARNING SPACE
            </div>
            <h1 style="color:white !important; font-size:34px;
                       margin:0 0 12px;">
                Learn English with confidence.
            </h1>
            <p style="color:#FAF7F2 !important; font-size:16px;
                      max-width:650px; line-height:1.7; margin-bottom:0;">
                Discover your English level, explore personalised lessons
                and build your language skills one step at a time with AsLo.
            </p>
        </div>
        """
    )

    st.subheader("Your learning journey")
    st.write(
        "Everything you need to practise and improve your English, organised in one simple learning space."
    )

    cards = [
        ("Your Learning Profile", "Tell us about yourself and choose the learning activities that you enjoy."),
        ("Discover Your English Level", "Complete a short assessment to understand your current English skills."),
        ("Personalised Lessons", "Explore recommended learning materials and practise English through activities."),
        ("Track Your Progress", "Review your achievements and see how your English skills develop over time.")
    ]

    for start in (0, 2):
        columns = st.columns(2)
        for column, (title, description) in zip(columns, cards[start:start + 2]):
            with column:
                st.html(
                    f"""
                    <div style="background:white; border:1px solid #E8D5C0; border-radius:14px;padding:22px; min-height:175px;">
                        <h3 style="margin:12px 0 8px;">{title}</h3>
                        <p style="font-size:14px; line-height:1.6;"> {description} </p>
                    </div>
                    """
                )

    st.html(
        """
        <div style="background:#F1E5D8; border:1px solid #E8D5C0; border-radius:14px; padding:22px 25px; margin-top:25px;">
            <h3 style="margin-top:0;">Ready to get started?</h3>
            <p style="line-height:1.7; margin-bottom:0;">
                Begin by creating your student profile. Then complete your English assessment to receive learning recommendations suited to your needs. Select <b>Student Profile</b> from the left
                navigation to begin.
            </p>
        </div>
        """
    )
