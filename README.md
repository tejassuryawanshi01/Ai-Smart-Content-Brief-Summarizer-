# Smart Content Brief & Summarizer

An interactive LLM-powered web application built with **Python**, **Streamlit**, and the **Google Gemini API (`google-genai`)**. It turns messy notes or long articles into exact reading metrics, a validated JSON content brief, and a live-streamed executive summary.

**Repository:** [Ai-Smart-Content-Brief-Summarizer-Mini-Project](https://github.com/tejassuryawanshi01/Ai-Smart-Content-Brief-Summarizer-Mini-Project.git)

## Preview

![Smart Content Brief & Summarizer UI](assets/screenshot.png)

## Key Features

- **Model Selection**: Switch between `gemini-3.5-flash` (default) and `gemini-3.5-flash-lite` directly from the UI.
- **Function Calling for Exact Metrics**: Calls the deterministic Python helper `analyze_text_metrics` (200 words per minute default) via Gemini tool calling to calculate `word_count` and `estimated_read_minutes`.
- **Structured JSON Outputs**: Generates a schema-enforced content brief (`response_mime_type="application/json"`) validated with Pydantic (`ContentBrief`).
- **Real-Time Streaming Summary**: Streams a tailored summary live into the Streamlit UI via `generate_content_stream` and `st.write_stream`.
- **Secure API Key Handling**: Loads `GEMINI_API_KEY` from `.env` using `python-dotenv` (`.env` is excluded via `.gitignore`).

## How It Works

When you click **Generate Brief & Summary**, the app runs a 3-step pipeline:

1. **Text Metrics (Function Calling)**
   Gemini invokes `analyze_text_metrics(text, words_per_minute=200)` and reports the word count and estimated reading time in minutes.
2. **Structured Content Brief (Pydantic JSON)**
   Gemini returns structured JSON matching the `ContentBrief` model:
   - `title`: Concise, engaging working title
   - `audience`: Primary target reader
   - `tone`: `"practical"`, `"analytical"`, or `"conversational"`
   - `key_takeaways`: List of 3 to 5 core takeaways
   - `suggested_format`: `"blog_post"`, `"newsletter"`, or `"short_guide"`
3. **Live Executive Summary (Streaming)**
   Uses the generated `ContentBrief` (`audience`, `tone`, and `key_takeaways`) alongside the original source text to stream a direct, engaging summary.

## Tech Stack

- **Python** 3.10+
- **[google-genai](https://pypi.org/project/google-genai/)** — Official Google GenAI SDK
- **[Pydantic](https://docs.pydantic.dev/)** — Schema definition and JSON validation
- **[Streamlit](https://streamlit.io/)** — Interactive web UI and streaming display
- **[python-dotenv](https://pypi.org/project/python-dotenv/)** — Local `.env` environment variable loading

## Project Structure

```text
Ai-Smart-Content-Brief-Summarizer-Mini-Project/
├── assets/
│   └── screenshot.png  # Application UI screenshot
├── app.py              # Main Streamlit application and Gemini 3-step pipeline
├── requirements.txt    # Python dependencies
├── .gitignore          # Excludes .env, virtual environments, and cache files
├── .env                # Local environment variables (not committed)
└── README.md           # Project documentation
```

## Setup & Run

1. **Clone the repository:**
   ```bash
   git clone https://github.com/tejassuryawanshi01/Ai-Smart-Content-Brief-Summarizer-Mini-Project.git
   cd Ai-Smart-Content-Brief-Summarizer-Mini-Project
   ```

2. **Create and activate a virtual environment (recommended):**
   - Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - macOS / Linux:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your Gemini API key:**
   Create a `.env` file in the project root and add your key:
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key_here
   ```

5. **Run the application:**
   ```bash
   streamlit run app.py
   ```

## Usage

1. Choose a Gemini model (`gemini-3.5-flash` or `gemini-3.5-flash-lite`) in the **Select Gemini Model** dropdown.
2. Paste your source text or raw notes into the text area (or test with the pre-filled sample text).
3. Click **Generate Brief & Summary** to view the text metrics, JSON content brief, and live-streamed summary.
