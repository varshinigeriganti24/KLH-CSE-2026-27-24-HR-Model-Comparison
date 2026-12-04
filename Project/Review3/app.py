import streamlit as st
from pathlib import Path

from modules.bert_resume import process_resume, match_skills
from modules.bert_classifier import classify_resume
from modules.t5_page import render_t5_page


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="HRModelSelect | Intelligent HR Automation",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================================
# SESSION STATE
# ==========================================================

PAGES = [
    "Home",
    "BERT - Resume Screening",
    "GPT - HR Assistant",
    "T5 - Resume Summarisation",
    "Model Comparison",
]

if "main_navigation" not in st.session_state:
    st.session_state["main_navigation"] = "Home"

if "dark_mode" not in st.session_state:
    st.session_state["dark_mode"] = True


def navigate_to(page):
    st.session_state["main_navigation"] = page


# ==========================================================
# LOAD DESIGN SYSTEM
# ==========================================================

STYLE_PATH = Path(__file__).parent / "assets" / "style.css"


DARK_VARIABLES = """
:root {
    color-scheme: dark;

    --bg: #090811;
    --sidebar: #0e0b18;
    --surface: #141020;
    --surface-2: #1b152a;
    --surface-3: #211a32;

    --text: #f6f1ff;
    --muted: #b4a9c8;
    --subtle: #837894;

    --accent: #b58aff;
    --accent-2: #8b5cf6;
    --cyan: #76e5ff;
    --mint: #83e6c0;

    --border: rgba(190, 155, 255, .15);
    --glow: rgba(165, 115, 255, .20);

    --shadow: 0 15px 50px rgba(0,0,0,.30);
}
"""


LIGHT_VARIABLES = """
:root {
    color-scheme: light;

    --bg: #f7f4fa;
    --sidebar: #f0eaf5;
    --surface: #ffffff;
    --surface-2: #f5eff9;
    --surface-3: #eee5f5;

    --text: #30243b;
    --muted: #75677f;
    --subtle: #988ca0;

    --accent: #8654b5;
    --accent-2: #7040a5;
    --cyan: #318fa7;
    --mint: #398d75;

    --border: rgba(110,75,145,.15);
    --glow: rgba(145,95,190,.13);

    --shadow: 0 12px 35px rgba(70,45,90,.08);
}
"""


def apply_theme():

    if not STYLE_PATH.exists():
        st.error(
            "Design stylesheet not found. "
            "Please check assets/style.css."
        )
        return

    css = STYLE_PATH.read_text(encoding="utf-8")

    theme_variables = (
        DARK_VARIABLES
        if st.session_state["dark_mode"]
        else LIGHT_VARIABLES
    )

    st.html(
        f"""
        <style>
            {css}

            {theme_variables}

            .stApp {{
                background: var(--bg) !important;
                color: var(--text) !important;
            }}

            [data-testid="stSidebar"],
            [data-testid="stSidebar"] > div {{
                background: var(--sidebar) !important;
            }}

            .hero-title {{
                color: var(--text) !important;
            }}

            .hero-description {{
                color: var(--muted) !important;
            }}

            .top-header,
            .interactive-model-card,
            .custom-card,
            .progress-card {{
                background: linear-gradient(
                    145deg,
                    var(--surface-2),
                    var(--surface)
                ) !important;
            }}

            .stTextInput input,
            .stTextArea textarea,
            [data-testid="stChatInput"] textarea {{
                background: var(--surface-2) !important;
                color: var(--text) !important;
            }}

            [data-testid="stChatInput"] {{
                background: var(--surface-2) !important;
            }}

            [data-testid="stChatInput"] textarea {{
                -webkit-text-fill-color: var(--text) !important;
            }}

            [data-testid="stMetric"] {{
                background: var(--surface-2) !important;
            }}
        </style>
        """
    )


# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.html(
    """
    <div class="sidebar-brand-name">
        HRModelSelect
    </div>

    <div class="sidebar-brand-caption">
        Intelligent HR Automation
    </div>

    <div class="sidebar-brand-line"></div>
    """
)

st.sidebar.markdown("### WORKSPACE")

menu = st.sidebar.radio(
    "Select Module",
    PAGES,
    label_visibility="collapsed",
    key="main_navigation",
)

st.sidebar.divider()

st.sidebar.markdown("### APPEARANCE")

st.sidebar.toggle(
    "🌙 Midnight Nebula",
    key="dark_mode",
    help="Switch between Midnight Nebula and Pearl Light themes.",
)

st.sidebar.caption(
    "Currently using Midnight Nebula"
    if st.session_state["dark_mode"]
    else "Currently using Pearl Light"
)

st.sidebar.divider()

st.sidebar.html(
    """
    <div class="sidebar-project-heading">
        GENERATIVE AI & AI PLATFORM ENGINEERING
    </div>

    <div class="sidebar-project-models">
        BERT · GPT · T5
    </div>

    <div class="sidebar-workspace">
        <div class="sidebar-workspace-title">
            PROJECT WORKSPACE
        </div>

        <div class="sidebar-workspace-caption">
            Review 3 · Partial Implementation
        </div>
    </div>
    """
)

# Apply theme after the sidebar toggle has been evaluated.
apply_theme()


# ==========================================================
# TOP HEADER
# ==========================================================

st.html(
    """
    <div class="top-header">

        <div>
            <div class="brand-name">
                HRModelSelect
            </div>

            <div class="brand-caption">
                Intelligent HR Automation Platform
            </div>
        </div>

        <div class="status-badge">
            ● REVIEW 3 · PARTIAL IMPLEMENTATION
        </div>

    </div>
    """
)


# ==========================================================
# HOME DASHBOARD
# ==========================================================

if menu == "Home":

    st.html(
        """
        <div class="hero-section">

            <div class="hero-content">

                <div class="hero-eyebrow">
                    ✦ INTELLIGENT HUMAN RESOURCE AUTOMATION
                </div>

                <div class="hero-title">
                    Smarter HR Decisions,<br>
                    <span class="hero-gradient-text">
                        Powered by Intelligence.
                    </span>
                </div>

                <div class="hero-description">
                    Explore the next generation of human resource
                    automation through specialised transformer-based
                    AI models. Screen resumes, understand employee
                    queries and transform candidate information with AI.
                </div>

                <div class="hero-pills">
                    <span class="pill pill-bert">◈ BERT</span>
                    <span class="pill pill-gpt">✧ GPT</span>
                    <span class="pill pill-t5">▤ T5</span>
                </div>

            </div>
        </div>
        """
    )

    st.subheader("Explore Our AI Models")

    st.caption(
        "Three specialised language models. "
        "Three different HR applications."
    )

    col1, col2, col3 = st.columns(3)

    # ---------------- BERT CARD ----------------

    with col1:

        st.html(
            """
            <div class="interactive-model-card">

                <div class="card-top-line bert-line"></div>

                <div class="card-icon bert-icon">◈</div>

                <div class="card-model">BERT</div>

                <div class="card-title">
                    Resume Intelligence
                </div>

                <div class="card-description">
                    Analyse candidate resumes, identify skills,
                    match job requirements and classify candidates.
                </div>

                <div class="card-watermark">B</div>

            </div>
            """
        )

        st.button(
            "Explore BERT →",
            key="home_bert",
            use_container_width=True,
            on_click=navigate_to,
            args=("BERT - Resume Screening",),
        )

    # ---------------- GPT CARD ----------------

    with col2:

        st.html(
            """
            <div class="interactive-model-card">

                <div class="card-top-line gpt-line"></div>

                <div class="card-icon gpt-icon">✧</div>

                <div class="card-model">GPT</div>

                <div class="card-title">
                    HR Assistant
                </div>

                <div class="card-description">
                    Interact with an AI assistant for HR questions,
                    company policies and workplace guidance.
                </div>

                <div class="card-watermark">G</div>

            </div>
            """
        )

        st.button(
            "Explore GPT →",
            key="home_gpt",
            use_container_width=True,
            on_click=navigate_to,
            args=("GPT - HR Assistant",),
        )

    # ---------------- T5 CARD ----------------

    with col3:

        st.html(
            """
            <div class="interactive-model-card">

                <div class="card-top-line t5-line"></div>

                <div class="card-icon t5-icon">▤</div>

                <div class="card-model">T5</div>

                <div class="card-title">
                    Resume Summarisation
                </div>

                <div class="card-description">
                    Generate concise resume summaries and extract
                    important candidate information.
                </div>

                <div class="card-watermark">T</div>

            </div>
            """
        )

        st.button(
            "Explore T5 →",
            key="home_t5",
            use_container_width=True,
            on_click=navigate_to,
            args=("T5 - Resume Summarisation",),
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------------- PROGRESS ----------------

    st.subheader("Implementation Progress")

    st.caption(
        "Current development status of the three AI models."
    )

    p1, p2, p3 = st.columns(3)

    with p1:

        st.html(
            """
            <div class="progress-card">

                <div class="progress-card-header">

                    <span class="progress-model bert-text">
                        BERT
                    </span>

                    <span class="progress-status status-complete">
                        COMPLETED
                    </span>

                </div>

                <div class="progress-task">
                    Resume Screening & Classification
                </div>

            </div>
            """
        )

        st.progress(1.0)
        st.caption("Implementation complete")

    with p2:

        st.html(
            """
            <div class="progress-card">

                <div class="progress-card-header">

                    <span class="progress-model gpt-text">
                        GPT
                    </span>

                    <span class="progress-status status-progress">
                        IN PROGRESS
                    </span>

                </div>

                <div class="progress-task">
                    HR Question Answering
                </div>

            </div>
            """
        )

        st.progress(0.70)
        st.caption("Core assistant implemented")

    with p3:

        st.html(
            """
            <div class="progress-card">

                <div class="progress-card-header">

                    <span class="progress-model t5-text">
                        T5
                    </span>

                    <span class="progress-status status-testing">
                        TESTING
                    </span>

                </div>

                <div class="progress-task">
                    Resume Summarisation
                </div>

            </div>
            """
        )

        st.progress(0.85)
        st.caption("Implemented · Testing and validation")

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------------- OVERVIEW ----------------

    st.subheader("Platform Overview")

    a, b, c = st.columns(3)

    with a:
        st.metric("AI Models", "03")

    with b:
        st.metric("HR Applications", "03")

    with c:
        st.metric("Project Domain", "Human Resources")


# ==========================================================
# BERT RESUME SCREENING
# ==========================================================

elif menu == "BERT - Resume Screening":

    st.header("BERT — Resume Intelligence")

    st.write(
        "Analyse candidate resumes and evaluate their "
        "compatibility with job requirements."
    )

    st.divider()

    st.subheader("Candidate Information")

    uploaded_file = st.file_uploader(
        "Upload Candidate Resume",
        type=["pdf"],
        key="bert_resume",
    )

    job_description = st.text_area(
        "Job Description",
        height=150,
        placeholder="Enter required skills and qualifications...",
        key="bert_job_description",
    )

    if st.button(
        "Analyse Resume",
        use_container_width=True,
    ):

        if uploaded_file is None:

            st.warning("Please upload a resume.")

        elif not job_description.strip():

            st.warning("Please enter a job description.")

        else:

            try:

                with st.spinner("Extracting resume content..."):

                    resume_text = process_resume(uploaded_file)

                if not resume_text:

                    st.error(
                        "Unable to extract text from the uploaded PDF."
                    )

                else:

                    # ---------------- SKILL MATCHING ----------------

                    results = match_skills(
                        resume_text,
                        job_description,
                    )

                    st.success("Resume analysis completed!")

                    st.divider()

                    st.subheader("Skill Matching Results")

                    if not results["required_skills"]:

                        st.warning(
                            "No recognized skills were found "
                            "in the job description."
                        )

                    else:

                        score_col, matched_col, missing_col = st.columns(3)

                        with score_col:

                            st.metric(
                                "Skill Matching Score",
                                f"{results['matching_percentage']}%",
                            )

                        with matched_col:

                            st.metric(
                                "Matched Skills",
                                len(results["matched_skills"]),
                            )

                        with missing_col:

                            st.metric(
                                "Missing Skills",
                                len(results["missing_skills"]),
                            )

                        st.progress(
                            max(
                                0,
                                min(
                                    1,
                                    results["matching_percentage"] / 100,
                                ),
                            )
                        )

                        left, right = st.columns(2)

                        with left:

                            st.subheader("Matched Skills")

                            if results["matched_skills"]:

                                for skill in results["matched_skills"]:
                                    st.success(f"✓ {skill}")

                            else:

                                st.info("No matching skills found.")

                        with right:

                            st.subheader("Missing Skills")

                            if results["missing_skills"]:

                                for skill in results["missing_skills"]:
                                    st.error(f"✗ {skill}")

                            else:

                                st.success(
                                    "All recognized required skills matched!"
                                )

                    # ---------------- BERT CLASSIFICATION ----------------

                    st.divider()

                    st.subheader("BERT Resume Classification")

                    with st.spinner(
                        "Loading BERT and analysing resume..."
                    ):

                        classification = classify_resume(resume_text)

                    st.success("Classification completed!")

                    x, y = st.columns(2)

                    with x:

                        st.metric(
                            "Predicted Job Category",
                            classification["predicted_category"],
                        )

                    with y:

                        st.metric(
                            "Classification Confidence",
                            f"{classification['confidence'] * 100:.2f}%",
                        )

                    st.caption(
                        "This score is the model's softmax confidence "
                        "for its predicted category. It is not the "
                        "model's overall accuracy or a guarantee "
                        "that the prediction is correct."
                    )

                    # ---------------- TOP PREDICTIONS ----------------

                    if classification.get("top_k"):

                        st.subheader("Top Predicted Categories")

                        top_predictions = classification["top_k"]

                        for item in top_predictions:

                            category = item["category"]

                            probability = item["probability"]

                            st.write(
                                f"**{category}** — "
                                f"{probability * 100:.2f}%"
                            )

                            st.progress(
                                max(0.0, min(1.0, probability))
                            )

                    # ---------------- CATEGORY CHART ----------------

                    st.divider()

                    st.subheader("Category-wise Classification Scores")

                    st.bar_chart(
                        classification["similarity_scores"]
                    )

                    if classification.get("low_confidence"):

                        st.warning(
                            "The model has relatively low confidence "
                            "in this prediction. Review the resume "
                            "manually before making recruitment decisions."
                        )

                    if classification.get("truncated"):

                        st.info(
                            "Only the first 512 tokens were used for "
                            "classification. Some resume information "
                            "may not have been considered."
                        )

            except Exception as error:

                st.error(
                    f"An error occurred during resume analysis: {error}"
                )


# ==========================================================
# GPT HR ASSISTANT
# ==========================================================

elif menu == "GPT - HR Assistant":

    st.header("GPT — HR Assistant")

    st.write(
        "Your conversational assistant for HR policies, "
        "employee benefits and workplace guidance."
    )

    st.divider()

    from modules.gpt_page import render_gpt_page

    render_gpt_page()


# ==========================================================
# T5 RESUME SUMMARISATION
# ==========================================================

elif menu == "T5 - Resume Summarisation":

    st.header("T5 — Resume Summarisation")

    st.write(
        "Extract important candidate information and "
        "generate concise resume summaries."
    )

    st.divider()

    render_t5_page()


# ==========================================================
# MODEL COMPARISON
# ==========================================================

elif menu == "Model Comparison":

    st.header("Model Comparison")

    st.write(
        "Explore the architectures and HR applications "
        "of BERT, GPT and T5."
    )

    st.divider()

    c1, c2, c3 = st.columns(3)

    # ---------------- BERT ----------------

    with c1:

        st.html(
            """
            <div class="custom-card comparison-card">

                <div class="card-top-line bert-line"></div>

                <div class="card-icon bert-icon">◈</div>

                <div class="card-model">BERT</div>

                <div class="card-title">
                    Encoder-only
                </div>

                <div class="card-description">
                    Designed for contextual understanding,
                    resume classification and skill analysis.
                </div>

                <div class="card-watermark">BERT</div>

            </div>
            """
        )

    # ---------------- GPT ----------------

    with c2:

        st.html(
            """
            <div class="custom-card comparison-card">

                <div class="card-top-line gpt-line"></div>

                <div class="card-icon gpt-icon">✧</div>

                <div class="card-model">GPT</div>

                <div class="card-title">
                    Decoder-only
                </div>

                <div class="card-description">
                    Designed for natural language generation
                    and conversational HR assistance.
                </div>

                <div class="card-watermark">GPT</div>

            </div>
            """
        )

    # ---------------- T5 ----------------

    with c3:

        st.html(
            """
            <div class="custom-card comparison-card">

                <div class="card-top-line t5-line"></div>

                <div class="card-icon t5-icon">▤</div>

                <div class="card-model">T5</div>

                <div class="card-title">
                    Encoder-Decoder
                </div>

                <div class="card-description">
                    Designed for text-to-text tasks,
                    including resume summarisation.
                </div>

                <div class="card-watermark">T5</div>

            </div>
            """
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------------- COMPARISON TABLE ----------------

    st.subheader("Model Overview")

    comparison_data = {
        "Model": [
            "BERT",
            "GPT",
            "T5",
        ],

        "Primary Task": [
            "Resume Classification",
            "HR Question Answering",
            "Resume Summarisation",
        ],

        "Architecture": [
            "Encoder-only",
            "Decoder-only",
            "Encoder-Decoder",
        ],

        "Implementation Status": [
            "Completed",
            "In Progress",
            "Implemented - Testing",
        ],
    }

    st.dataframe(
        comparison_data,
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    st.subheader("Architecture Comparison")

    architecture_data = {
        "Feature": [
            "Architecture",
            "Main Purpose",
            "Input Processing",
            "HR Application",
        ],

        "BERT": [
            "Encoder-only",
            "Language understanding",
            "Bidirectional",
            "Resume classification",
        ],

        "GPT": [
            "Decoder-only",
            "Text generation",
            "Autoregressive",
            "HR assistant",
        ],

        "T5": [
            "Encoder-Decoder",
            "Text-to-text transformation",
            "Encoder-decoder",
            "Resume summarisation",
        ],
    }

    st.dataframe(
        architecture_data,
        use_container_width=True,
        hide_index=True,
    )

    st.info(
        "Experimental performance results will be displayed "
        "after evaluating all three models using a common "
        "evaluation methodology."
    )


# ==========================================================
# FOOTER
# ==========================================================

st.html(
    """
    <div class="custom-footer">

        <strong>HRModelSelect</strong>

        &nbsp; | &nbsp; BERT · GPT · T5

        &nbsp; | &nbsp; Generative AI and AI Platform Engineering

        <br><br>

        Intelligent HR Automation · Review 3

    </div>
    """
)