# AI Resume Analyzer (Streamlit)

A single-page Streamlit application that extracts text from PDF resumes and uses Groq-hosted Llama models to provide resume feedback and job-description matching.

## Features
- PDF resume upload (up to 10 MB; text-based PDFs)
- AI-generated resume overview and indicative score
- Skills, education, experience, projects and certifications extraction
- Strengths, improvement recommendations and missing-information checks
- Resume-to-job-description comparison and skill-gap suggestions
- Downloadable JSON reports
- No MongoDB, Node.js, React or Express required

## Run locally

Requires Python 3.10 or newer.

### Windows PowerShell
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run streamlit_app.py
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501). Enter a Groq API key in the sidebar. Alternatively, create `.streamlit/secrets.toml` using `.streamlit/secrets.toml.example` and add your key there. Never commit the real secrets file.

## Deploy on Streamlit Community Cloud
1. Push this folder to a GitHub repository.
2. Sign in at https://share.streamlit.io/ and deploy the repository.
3. Set the main file path to `streamlit_app.py`.
4. In App settings → Secrets, add:
   ```toml
   GROQ_API_KEY = "your-real-key"
   ```
5. Deploy. Streamlit installs dependencies from `requirements.txt`.

## Notes and limitations
- Groq API key and internet access are required for AI features. API quotas and model availability depend on your Groq account.
- The default model is `llama-3.3-70b-versatile`; change it in the sidebar if it is unavailable to your account.
- The PDF extractor reads selectable text. Scanned/image-only PDFs need OCR and are not supported in this starter version.
- Files are processed in memory and are not stored in a database by this app. Resume text is sent to Groq when you request analysis. Review provider privacy terms before uploading personal information.
- Scores are indicative AI feedback, not a real ATS score or a hiring decision.
- The app is designed as a simple single-user demo; it does not include account registration or persistent resume history.

## Project structure
```text
.
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── .gitignore
├── README.md
├── requirements.txt
└── streamlit_app.py
```

## License
Add a license before distributing this project. Ensure you have rights to any source code and assets you include.
