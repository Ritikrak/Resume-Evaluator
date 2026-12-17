import json
import os
import time
import sys
from pathlib import Path
from typing import BinaryIO

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()
client: Groq | None = None
model = "openai/gpt-oss-120b"


job_description = """
Description
How We Work

At Proofpoint, you will be part of a global team committed to redefining cybersecurity, guided by our BRAVE core values: Bold, Responsive, Accountable, Visionary, and Exceptional.

Are you passionate about artificial intelligence and excited by the opportunity to turn emerging AI research into real-world cybersecurity solutions? Are you curious about how autonomous agents can transform the way organizations detect and respond to evolving threats?

Proofpoint is building the next generation of AI-powered security systems. We are looking for a highly motivated AI Research Intern to contribute to the design, development, and deployment of production-grade agentic AI systems that power intelligent security workflows at scale.

In this role, you will work alongside security researchers, platform engineers, and product teams to explore cutting-edge agentic AI techniques and translate them into reliable, scalable, and cost-efficient automated detection and response capabilities.

Qualifications

Artificial Intelligence: Foundational knowledge of AI and machine learning concepts, with an interest in generative AI.
Large Language Models (LLMs): Familiarity with LLMs, their capabilities, and practical applications.
Agentic AI: Interest in autonomous agents, multi-agent architectures, and tool-using LLMs.
Software Engineering: Understanding of software development principles and system design.
AI Systems: Interest in building reliable, scalable, observable, and cost-efficient AI workflows.
Research and Experimentation: Ability to explore emerging technologies, evaluate different approaches, and translate findings into practical solutions.
What You Need to Bring to the Team

Strong technical curiosity and a genuine passion for artificial intelligence and emerging technologies.
Analytical thinking and the ability to approach complex problems creatively.
A research-oriented mindset, with enthusiasm for experimentation and continuous improvement.
A proactive and collaborative approach to problem-solving.
Willingness to take initiative and gradually develop technical autonomy.
Ability to work effectively in a fast-paced, multidisciplinary engineering environment.
Openness to feedback, mentorship, and knowledge sharing.
Your Day-to-Day

AI Research and Experimentation: Explore emerging agentic AI techniques and evaluate their potential applications in cybersecurity.
Agentic AI Development: Contribute to the design and implementation of autonomous agents and multi-agent systems supporting intelligent security workflows.
LLM Orchestration: Explore and implement approaches for coordinating tool-using LLMs within automated detection and response systems.
Performance and Reliability: Help optimize AI systems for reliability, scalability, composability, and cost efficiency in high-throughput production environments.
Observability: Contribute to building observable AI pipelines that enable monitoring, evaluation, and continuous improvement.
Security Applications: Collaborate with security researchers to translate AI capabilities into practical solutions for complex cybersecurity challenges.
Cross-Functional Collaboration: Work alongside security researchers, platform engineers, and product teams to bridge the gap between AI research and production-ready solutions.
Continuous Learning: Develop technical and research capabilities through hands-on experimentation, mentorship, and participation in innovative AI initiatives.
Candidate Profile

Currently pursuing a degree in Artificial Intelligence, Computer Science, Software Engineering, or a related technical field.
Strong interest in generative AI, autonomous agents, and intelligent systems.
Enthusiasm for exploring emerging research and applying it to real-world engineering challenges.
Interest in cybersecurity and AI-powered detection and response capabilities.
Eagerness to learn, experiment, and contribute to innovative projects.
Ability to collaborate effectively within a multidisciplinary team.
"""
class JobD(BaseModel):
    role: str
    required_skills: list[str]
    preferred_skills: list[str]
    minimum_experience: float | None
    education_requirements: list[str]
    responsibilities: list[str]

jobd_schema = json.dumps(JobD.model_json_schema(), separators=(",", ":"))

system_prompt = f"""
You are an expert HR assistant.

Your job is to analyze job descriptions and extract
structured information from them.

Return ONLY valid JSON matching this schema:

{jobd_schema}
IMPORTANT:
Do NOT return the schema itself.
Do NOT return fields like "properties", "title" or "type".
Fill the schema with actual information extracted from the job description.

If minimum experience is not mentioned, return null.
If information for a list is missing, return an empty list.
Do not invent information.
"""

message_system = {
    "role": "system",
    "content": system_prompt,
}


def get_client() -> Groq:
    global client
    if client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is not set. Add it to .env or configure it in Streamlit secrets."
            )
        client = Groq(api_key=api_key)
    return client


def parse_job_description(description: str) -> JobD:
    user_message = {
        "role": "user",
        "content": f"Analyze the following job description:\n\n{description}",
    }
    response = get_client().chat.completions.create(
        model=model,
        messages=[message_system, user_message],
        response_format={"type": "json_object"},
        max_completion_tokens=1000,
    )
    data = json.loads(response.choices[0].message.content)
    return JobD(**data)



#parse real
class MatchResult(BaseModel):
    score: float
    details: dict
class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = []

class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None

    total_experience_years: float | None = None

    skills: list[str] = []
    experiences: list[Experience] = []
    education: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []


resume_schema = json.dumps(Resume.model_json_schema(), separators=(",", ":"))
def final_score(job,resume):
    match_schema = json.dumps(MatchResult.model_json_schema(), separators=(",", ":"))
    prompt = f"""
    You are an HR recruiter.

    Compare the candidate's resume with the job description.

    JOB DESCRIPTION:
    {job.model_dump_json()}

    CANDIDATE RESUME:
    {resume.model_dump_json()}
    Return JSON matching this schema:

    {match_schema}

    Give me:

    1. Candidate name
    2. Matching skills
    3. Missing important skills
    4. Whether experience requirement is met
    5. Overall match percentage from 0 to 100
    6. A short final verdict

    Keep the response concise and easy to read.
    """
    message={
        "role": "user",
        "content" : prompt
    }
    messages=[message]
    response_format={
        "type": "json_object"
    }
    response = get_client().chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format,
        max_completion_tokens=1000,
    )
    data = json.loads(response.choices[0].message.content)
    return MatchResult(**data)
def parse_resume(resume_text):
    system_prompt = f"""
    You are an expert resume parser.

    Extract information from the resume based on its meaning,
    not only based on exact section headings.

    Different resumes may use different headings.

    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employment
    - Internships

    These may all contain relevant experience.

    Skills may also appear in the skills section, work experience,
    internships or projects.

    Return ONLY valid JSON matching this schema:

    {resume_schema}

    Important rules:

    1. Do not invent information.
    2. If a value is not available, return null.
    3. If a list has no information, return an empty list.
    4. Include internships inside experiences.
    5. Extract skills mentioned across the entire resume.
    """
    user_prompt = f"""
    Parse the following resume:

    {resume_text}
    """
    message_system={
        "role" : "system",
        "content" : system_prompt
    }
    message_user={
        "role" : "user",
        "content" : user_prompt
    }
    messages=[message_system, message_user]
    response_format={
        "type": "json_object"
    }
    response = get_client().chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format,
        max_completion_tokens=1800,
    )
    raw_output = response.choices[0].message.content
    data = json.loads(raw_output)
    resume = Resume(**data)
    return resume


from pypdf import PdfReader
from docx import Document
def read_pdf(file_path: Path | str | BinaryIO):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def read_docx(file_path: Path | str | BinaryIO):
    document = Document(file_path)
    text = ""
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"
    
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"
    return text


def read_resume(file_path: Path | str | BinaryIO, file_name: str | None = None):
    suffix = Path(file_name or getattr(file_path, "name", file_path)).suffix.lower()
    if suffix == ".pdf":
        return read_pdf(file_path)
    elif suffix == ".docx":
        return read_docx(file_path)
    else:
        return None


def main() -> None:
    resume_folder = Path("resumes")
    job = parse_job_description(job_description)
    print(job.minimum_experience)
    print(job.education_requirements)
    all_results = []

    for file_path in resume_folder.iterdir():
        if file_path.suffix.lower() not in [".pdf", ".docx"]:
            continue
        print("\nProcessing:", file_path.name)
        resume_text = read_resume(file_path)
        if not resume_text:
            print("No readable text found.")
            continue
        parsed_resume = parse_resume(resume_text)
        time.sleep(5)
        result = final_score(job, parsed_resume)
        time.sleep(5)
        print("Score:", result.score)
        all_results.append({
            "name": parsed_resume.name,
            "score": result.score,
            "details": result.details,
        })

    all_results.sort(key=lambda candidate: candidate["score"], reverse=True)

    print("TOP 2 CANDIDATES")
    for candidate in all_results[:2]:
        print(candidate["name"], "-", candidate["score"], "%")
        print(candidate["details"])

    print("LOWEST 2 CANDIDATES")
    for candidate in all_results[-2:]:
        print(candidate["name"], "-", candidate["score"], "%")
        print(candidate["details"])


if __name__ == "__main__":
    main()