import json
import os
import sys
from pathlib import Path
from typing import BinaryIO

from dotenv import load_dotenv
from docx import Document
from groq import Groq
from pydantic import BaseModel, Field
from pypdf import PdfReader

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()
client: Groq | None = None
model = "openai/gpt-oss-120b"

job_description = """
Description
Do you want to solve real customer problems through innovative technology? Do you enjoy working on scalable services in a collaborative team environment? Do you want to see your code directly impact millions of customers worldwide?

At Amazon, we hire the best minds in technology to innovate and build on behalf of our customers. Customer obsession is part of our company DNA, which has made us one of the world's most beloved brands.

Our Software Development Engineers (SDEs) use modern technology to solve complex problems while seeing their work's impact first-hand. The challenges SDEs solve at Amazon are meaningful and influence millions of customers, sellers, and products globally. We seek individuals passionate about creating new products, features, and services while managing ambiguity in an environment where development cycles are measured in weeks, not years.

At Amazon, we believe in ownership at every level. As an SDE-I, you'll own the entire lifecycle of your code - from design through deployment and ongoing operations. This ownership mindset, combined with our commitment to operational excellence, ensures we deliver the highest quality solutions for our customers.

We're looking for curious minds who think big and want to define tomorrow's technology. At Amazon, you'll grow into the high-impact engineer you know you can be, supported by a culture of learning and mentorship. Every day brings exciting new challenges and opportunities for personal growth.
Key job responsibilities
• Collaborate and communicate effectively with experienced cross-disciplinary Amazonians to design, build, and operate innovative products and services that delight our customers, while participating in technical discussions to drive solutions forward.
• Design and develop scalable solutions using cloud-native architectures and microservices in a large distributed computing environment.
• Participate in code reviews and contribute to technical documentation.
• Build and maintain resilient distributed systems that are scalable, fault-tolerant, and cost-effective.
• Leverage and contribute to the development of GenAI and AI-powered tools to enhance development productivity while staying current with emerging technologies.
• Write clean, maintainable code following best practices and design patterns.
• Work in an agile environment practicing CI/CD principles while participating in operational responsibilities including on-call duties.
• Demonstrate operational excellence through monitoring, troubleshooting, and resolving production issues.
Basic Qualifications
- Experience with at least one general-purpose programming language such as Java, Python, C++, C#, Go, Rust, or TypeScript
- Experience with data structure implementation, basic algorithm development, and/or object-oriented design principles
- Currently has, or is in the process of obtaining a bachelor's degree in Computer Science, Computer Engineering, Data Science, Information Systems, or related STEM fields
- Must be 18 years of age of older
Preferred Qualifications
- Experience from previous technical internship(s) or demonstrated project experience
- Experience with one or more of the following: AI tools for development productivity, Cloud platforms (preferably AWS), Database systems (SQL and NoSQL), Contributing to open-source projects, Version control systems, Debugging and troubleshooting complex systems
- Demonstrated ability to learn and adapt to new technologies quickly
- Basic understanding of software development lifecycle (SDLC)
- Strong problem-solving and analytical skills
- Excellent written and verbal communication skills
"""


class JobD(BaseModel):
    role: str
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None
    education_requirements: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)


class MatchResult(BaseModel):
    score: float
    details: dict


class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = Field(default_factory=list)


class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    total_experience_years: float | None = None
    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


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
    schema = json.dumps(JobD.model_json_schema(), separators=(",", ":"))
    system_prompt = f"""
You are an expert HR assistant. Analyze the job description and extract
structured information matching this schema:

{schema}

Return only valid JSON with actual information from the description.
Do not return the schema itself or invent information. Use null when
minimum experience is not mentioned and empty lists when list information
is missing.
"""
    response = get_client().chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Analyze the following job description:\n\n{description}",
            },
        ],
        response_format={"type": "json_object"},
        max_completion_tokens=2048,
    )
    data = json.loads(response.choices[0].message.content)
    return JobD(**data)


def final_score(job: JobD, resume: Resume) -> MatchResult:
    schema = json.dumps(MatchResult.model_json_schema(), separators=(",", ":"))
    prompt = f"""
You are an HR recruiter. Compare the candidate's resume with the job description.

JOB DESCRIPTION:
{job.model_dump_json(indent=2)}

CANDIDATE RESUME:
{resume.model_dump_json(indent=2)}

Return concise JSON matching this schema:
{schema}
Include matching skills, missing important skills, whether the experience
requirement is met, an overall match percentage from 0 to 100, and a short
final verdict.
"""
    response = get_client().chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_completion_tokens=2048,
    )
    data = json.loads(response.choices[0].message.content)
    return MatchResult(**data)


def parse_resume(resume_text: str) -> Resume:
    schema = json.dumps(Resume.model_json_schema(), separators=(",", ":"))
    system_prompt = f"""
You are an expert resume parser. Extract information based on meaning,
not only exact section headings. Include internships in experiences and
skills mentioned across the resume.

Return only valid JSON matching this schema:
{schema}

Do not invent information. Use null when a value is unavailable and empty
lists when list information is missing.
"""
    response = get_client().chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Parse the following resume:\n\n{resume_text}"},
        ],
        response_format={"type": "json_object"},
        max_completion_tokens=4096,
    )
    data = json.loads(response.choices[0].message.content)
    return Resume(**data)


def read_pdf(file_path: Path | str | BinaryIO) -> str:
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def read_docx(file_path: Path | str | BinaryIO) -> str:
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


def read_resume(
    file_path: Path | str | BinaryIO,
    file_name: str | None = None,
) -> str | None:
    suffix = Path(file_name or getattr(file_path, "name", file_path)).suffix.lower()
    if suffix == ".pdf":
        return read_pdf(file_path)
    if suffix == ".docx":
        return read_docx(file_path)
    return None


def main() -> None:
    resume_folder = Path("resumes")
    job = parse_job_description(job_description)
    results = []

    for file_path in resume_folder.iterdir():
        if file_path.suffix.lower() not in {".pdf", ".docx"}:
            continue
        print(f"\nProcessing: {file_path.name}")
        resume_text = read_resume(file_path)
        if not resume_text:
            print("No readable text found.")
            continue
        resume = parse_resume(resume_text)
        result = final_score(job, resume)
        print("Score:", result.score)
        results.append(
            {"name": resume.name, "score": result.score, "details": result.details}
        )

    results.sort(key=lambda candidate: candidate["score"], reverse=True)
    print("TOP 2 CANDIDATES")
    for candidate in results[:2]:
        print(candidate["name"], "-", candidate["score"], "%")
        print(candidate["details"])

    print("LOWEST 2 CANDIDATES")
    for candidate in results[-2:]:
        print(candidate["name"], "-", candidate["score"], "%")
        print(candidate["details"])


if __name__ == "__main__":
    main()
