# 📄 Resume Evaluator

An AI-powered Resume Evaluator built using Python and Large Language Models (LLMs). The application analyzes resumes, extracts relevant information, evaluates candidate skills, and provides intelligent feedback using the Groq API.

It uses document parsing and loading libraries to process resume files, Pydantic for structured data validation, and LLM-based analysis to generate meaningful evaluation results.

## 🚀 Features

- **Resume Upload & Parsing:** Load and extract text from resume documents.
- **Document Processing:** Process resume content using document loaders and parsing libraries.
- **LLM-Powered Analysis:** Use Groq API to analyze resume content.
- **Skill Extraction:** Identify technical skills, soft skills, education, and experience.
- **Resume Evaluation:** Evaluate resume quality based on its content.
- **Structured Output:** Use Pydantic models to validate and structure LLM responses.
- **Improvement Suggestions:** Generate AI-based recommendations to improve resumes.
- **Job Description Matching:** Analyze how well a resume matches a given job description.

## 🛠️ Tech Stack & Libraries

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Groq API | LLM-powered resume analysis |
| LangChain | LLM integration and document processing |
| Document Loaders | Resume document loading |
| Pydantic | Structured output and data validation |
| PyPDF / PDF Parser | Extract text from PDF resumes |
| dotenv | Manage environment variables |

## 📂 Project Structure

```text
Resume-Evaluator/
│
├── main.py
├── config.py
├── models/
│   └── resume_model.py
│
├── services/
│   ├── resume_parser.py
│   └── resume_analyzer.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/Resume-Evaluator.git
```

### 2. Navigate to the Project

```bash
cd Resume-Evaluator
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
uv sync
```

### 5. Configure Groq API Key

For local use, create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from [Groq Console](https://console.groq.com/).

For Streamlit Community Cloud, add the key in your app's **Settings > Secrets**:

```toml
GROQ_API_KEY = "your_groq_api_key"
```

If Groq rejects an evaluation because of its tokens-per-minute limit, wait about a minute and retry. If it continues, shorten the resume or job description, or increase the model quota in Groq Console.

### 6. Run the Application

```bash
uv run streamlit run streamlit_app.py
```

## 🔄 How It Works

1. **Document Loading:** The resume is uploaded and loaded using document parsing libraries.
2. **Text Extraction:** Relevant text is extracted from the uploaded document.
3. **LLM Processing:** Extracted resume content is passed to an LLM through the Groq API.
4. **Information Extraction:** The LLM identifies candidate details, skills, education, and experience.
5. **Pydantic Validation:** The generated response is validated against predefined Pydantic models.
6. **Resume Evaluation:** The LLM evaluates the resume and generates scores and feedback.
7. **Final Output:** Structured evaluation results and improvement suggestions are returned.

## 🧠 Core Concepts Used

- **LLM Integration:** Connecting Python applications with Groq-hosted language models.
- **Prompt Engineering:** Designing prompts for accurate resume evaluation.
- **Document Parsing:** Extracting meaningful text from resume documents.
- **Pydantic Models:** Enforcing structured and validated LLM responses.
- **API Integration:** Communicating with external LLM services.

## 🔮 Future Improvements

- Add ATS compatibility analysis.
- Support multiple resume formats.
- Improve job description matching.
- Generate downloadable resume evaluation reports.
- Add detailed skill gap analysis.
- Introduce customizable evaluation criteria.

## 👨‍💻 Author

**Ritik Raj**

- GitHub: (https://github.com/ritikrak)
- LINK: (https://resume-evaluator-6tpktnepbopewstnxlfpim.streamlit.app/)

## 📜 License

This project is licensed under the MIT License.
