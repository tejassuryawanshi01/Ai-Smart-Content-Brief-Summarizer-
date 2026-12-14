import json
import os
from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
import streamlit as st

load_dotenv()


def analyze_text_metrics(text: str, words_per_minute: int = 200) -> dict:
    """Calculates exact word count and estimated reading time for a given text.

    Args:
        text: The source text or article to measure.
        words_per_minute: Reading speed benchmark (default is 200 wpm).
    """
    words = text.split()
    word_count = len(words)
    read_minutes = max(1, round(word_count / words_per_minute))
    return {
        "word_count": word_count,
        "estimated_read_minutes": read_minutes,
    }


class ContentBrief(BaseModel):
    title: str = Field(description="Concise, engaging working title for the content")
    audience: str = Field(description="Primary target reader")
    tone: Literal["practical", "analytical", "conversational"]
    key_takeaways: list[str] = Field(description="3 to 5 core takeaways from the source")
    suggested_format: Literal["blog_post", "newsletter", "short_guide"]


def stream_summary_chunks(
    client: genai.Client, model: str, brief: ContentBrief, source_text: str
):
    stream = client.models.generate_content_stream(
        model=model,
        contents=(
            f"Write a clear, engaging summary aimed at '{brief.audience}' "
            f"using a '{brief.tone}' tone based on these takeaways: {brief.key_takeaways}.\n\n"
            f"Source:\n{source_text}"
        ),
        config=types.GenerateContentConfig(
            system_instruction="Be direct, clear, and engaging. Avoid filler and hype.",
            temperature=0.5,
        ),
    )
    for chunk in stream:
        if chunk.text:
            yield chunk.text


st.set_page_config(
    page_title="Smart Content Brief & Summarizer",
    page_icon="✨",
    layout="wide",
)

st.title("Smart Content Brief & Summarizer")
st.caption(
    "Turn messy notes or long articles into exact metrics, a structured content brief, and a live-streamed summary."
)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key or api_key == "your_actual_gemini_api_key_here":
    st.error(
        "GEMINI_API_KEY is missing! Please add your valid key to the `.env` file and restart the app."
    )
    st.stop()

model = st.selectbox("Select Gemini Model", ["gemini-3.5-flash", "gemini-3.5-flash-lite"], index=0)

default_notes = (
    "Teams often adopt large language models for internal docs first, then struggle when "
    "prompts are inconsistent or outputs are unstructured. Starting with a clear schema "
    "makes downstream automation reliable, while streaming keeps interactive tools feeling "
    "responsive. Adding deterministic helper functions for math, dates, or lookups prevents "
    "the model from guessing numbers it does not need to generate."
)

source_text = st.text_area("Paste your source text or raw notes:", value=default_notes, height=180)

if st.button("Generate Brief & Summary", type="primary"):
    if not source_text.strip():
        st.warning("Please enter some text before running the assistant.")
        st.stop()

    try:
        client = genai.Client(api_key=api_key)

        with st.spinner("Step 1/3: Measuring text metrics via Python tool..."):
            tool_response = client.models.generate_content(
                model=model,
                contents=f"Call analyze_text_metrics on this text and report the numbers:\n\n{source_text}",
                config=types.GenerateContentConfig(
                    tools=[analyze_text_metrics],
                    temperature=0.2,
                ),
            )
            direct_metrics = analyze_text_metrics(source_text)

        st.subheader("1. Text Metrics (Function Calling)")
        col1, col2 = st.columns(2)
        col1.metric("Word Count", direct_metrics["word_count"])
        col2.metric("Estimated Read Time (min)", direct_metrics["estimated_read_minutes"])
        if tool_response.text:
            st.info(tool_response.text)

        with st.spinner("Step 2/3: Extracting structured JSON brief..."):
            brief_response = client.models.generate_content(
                model=model,
                contents=f"Create a structured content brief for this material:\n\n{source_text}",
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=ContentBrief,
                    temperature=0.3,
                ),
            )
            raw_json = brief_response.text
            if not raw_json:
                raise ValueError("Model returned an empty response instead of a JSON brief.")
            brief = ContentBrief.model_validate_json(raw_json)

        st.subheader("2. Structured Content Brief (Pydantic JSON)")
        st.json(json.loads(brief.model_dump_json()))

        st.subheader("3. Live Executive Summary (Streaming)")
        st.write_stream(stream_summary_chunks(client, model, brief, source_text))

    except Exception as e:
        st.error(f"An error occurred while communicating with the Gemini API: {e}")