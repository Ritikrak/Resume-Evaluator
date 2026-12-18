import json
import os
from io import BytesIO

import streamlit as st
from groq import APIStatusError
from streamlit.errors import StreamlitSecretNotFoundError

from resume_parser import (
    final_score,
    job_description,
    parse_job_description,
    parse_resume,
    read_resume,
)


def configure_groq_api_key() -> bool:
    if os.getenv("GROQ_API_KEY"):
        return True

    try:
        api_key = st.secrets.get("GROQ_API_KEY")
    except StreamlitSecretNotFoundError:
        return False

    if not isinstance(api_key, str) or not api_key.strip():
        return False

    os.environ["GROQ_API_KEY"] = api_key.strip()
    return True


st.set_page_config(
    page_title="AI Resume Evaluator",
    page_icon="📄",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container { max-width: 1100px; padding-top: 2rem; }
    [data-testid="stMetric"] {
        background: #f4f7fb;
        border: 1px solid #e5eaf2;
        padding: 1rem 1.2rem;
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("AI-Powered Resume Evaluator")
st.caption("Compare a resume with a job description and get a clear, AI-generated match report.")

with st.sidebar:
    st.header("How it works")
    st.write("1. Add the role's job description.")
    st.write("2. Upload one PDF or DOCX resume.")
    st.write("3. Review the match score and extracted details.")
    st.divider()
    st.caption("Configure GROQ_API_KEY in .env or Streamlit secrets to use the Groq API.")

st.subheader("Job description")
description = st.text_area(
    "Paste the job description",
    value=job_description.strip(),
    height=260,
    label_visibility="collapsed",
    placeholder="Paste the full job description here...",
)

st.subheader("Candidate resume")
uploaded_resume = st.file_uploader(
    "Upload a PDF or DOCX file",
    type=["pdf", "docx"],
    accept_multiple_files=False,
)

evaluate = st.button("Evaluate resume", type="primary", use_container_width=True)

if evaluate:
    st.session_state.pop("evaluation", None)
    if not description.strip():
        st.error("Enter a job description before starting the evaluation.")
    elif uploaded_resume is None:
        st.error("Upload a PDF or DOCX resume before starting the evaluation.")
    elif not configure_groq_api_key():
        st.error(
            "GROQ_API_KEY is missing. Add it to .env for local use or to "
            "Streamlit Community Cloud app settings under Secrets."
        )
    else:
        try:
            with st.spinner("Reading the resume and evaluating the match..."):
                resume_text = read_resume(
                    BytesIO(uploaded_resume.getvalue()),
                    uploaded_resume.name,
                )
                if not resume_text or not resume_text.strip():
                    st.error("No readable text was found in the uploaded resume.")
                else:
                    job = parse_job_description(description.strip())
                    resume = parse_resume(resume_text)
                    match = final_score(job, resume)
                    st.session_state["evaluation"] = {
                        "file_name": uploaded_resume.name,
                        "resume": resume.model_dump(exclude_none=True),
                        "score": match.score,
                        "details": match.details,
                    }
        except APIStatusError as error:
            if error.status_code == 413:
                st.error(
                    "Groq rejected this evaluation because it exceeded the model's "
                    "tokens-per-minute limit. Wait about a minute and retry, shorten "
                    "the job description or resume, or increase the model quota in "
                    "Groq Console."
                )
            elif error.status_code == 400:
                error_body = error.body
                api_error = (
                    error_body.get("error")
                    if isinstance(error_body, dict)
                    else None
                )
                if (
                    isinstance(api_error, dict)
                    and api_error.get("code") == "json_validate_failed"
                ):
                    st.error(
                        "Groq couldn't finish generating the structured response "
                        "within the model's token limit. Try shortening the resume "
                        "or job description, then retry."
                    )
                else:
                    raise
            else:
                raise
        except ValueError as error:
            st.error(f"Could not complete the evaluation: {error}")

evaluation = st.session_state.get("evaluation")
if evaluation:
    st.divider()
    st.subheader("Evaluation results")
    st.caption(f"Resume: {evaluation['file_name']}")

    score_column, details_column = st.columns([1, 2])
    with score_column:
        st.metric("Overall match", f"{evaluation['score']:.1f}%")
    with details_column:
        st.markdown("#### Match breakdown")
        st.json(evaluation["details"], expanded=True)

    with st.expander("View extracted resume information"):
        st.json(evaluation["resume"], expanded=True)

    report = json.dumps(evaluation, indent=2, ensure_ascii=False)
    st.download_button(
        "Download evaluation report",
        data=report,
        file_name="resume_evaluation.json",
        mime="application/json",
    )
