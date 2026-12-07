import os
import time
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

from prompts.diagram_prompts import (
    build_diagram_analysis_prompt,
    build_followup_prompt,
)
from utils.response_parser import ResponseParseError, parse_gemma_analysis


class GemmaServiceError(Exception):
    """Custom error raised when the Gemma API fails or is misconfigured."""
    pass


class GemmaService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = os.getenv("GEMMA_MODEL", "").strip()

        if not self.api_key or self.api_key == "your_google_gemini_api_key_here":
            raise GemmaServiceError(
                "GEMINI_API_KEY is missing in your .env file. Please add your valid API key."
            )

        if not self.model_name:
            raise GemmaServiceError("GEMMA_MODEL is not set in your .env file.")

        if "gemma" not in self.model_name.lower():
            raise GemmaServiceError(
                f"Invalid model '{self.model_name}'. Only permitted Gemma models are allowed."
            )

        self.client = genai.Client(api_key=self.api_key)

    def _call_gemma_with_retry(self, contents: list, max_retries: int = 2) -> str:
        """
        Calls ONLY the configured Gemma model with a generous output token limit
        so detailed beginner-friendly explanations never get cut off.
        """
        last_error = None

        for attempt in range(max_retries + 1):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        temperature=0.2,
                        max_output_tokens=8192,
                    ),
                )
                if response and getattr(response, "text", None):
                    return response.text
                raise GemmaServiceError(
                    "Gemma returned an empty response. Please click Retry."
                )

            except genai_errors.APIError as err:
                last_error = err
                status_code = getattr(err, "code", None)
                err_msg = str(err)

                if status_code == 503 and attempt < max_retries:
                    time.sleep(2)
                    continue

                if status_code in (401, 403):
                    raise GemmaServiceError(
                        "API key was rejected or lacks permission. Please verify GEMINI_API_KEY in .env."
                    )
                if status_code == 404:
                    raise GemmaServiceError(
                        f"Configured model '{self.model_name}' was not found. Check GEMMA_MODEL in .env."
                    )
                if status_code == 429:
                    raise GemmaServiceError(
                        "Too many requests right now. Please wait a few seconds and click Retry."
                    )
                if status_code == 503:
                    raise GemmaServiceError(
                        f"The AI server ({self.model_name}) is temporarily busy. Please click Retry in a few seconds."
                    )
                if "image input modality" in err_msg.lower():
                    raise GemmaServiceError(
                        f"Model '{self.model_name}' does not support image inputs. Choose a multimodal Gemma model in .env."
                    )

                raise GemmaServiceError(f"Gemma API error: {err_msg}")

            except Exception as err:
                raise GemmaServiceError(f"Unexpected error calling Gemma: {str(err)}")

        raise GemmaServiceError(f"Gemma request failed after retries: {last_error}")

    def analyze_diagram(
        self,
        image_bytes: bytes,
        mime_type: str,
        mode: str = "beginner",
        user_question: str = "",
    ) -> dict:
        """
        Sends the diagram image and teaching prompt to Gemma and parses the result.
        Retries once automatically if formatting was incomplete.
        """
        prompt = build_diagram_analysis_prompt(mode=mode, user_question=user_question)
        image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)

        last_parse_error = None
        for _ in range(2):
            raw_text = self._call_gemma_with_retry([prompt, image_part])
            try:
                return parse_gemma_analysis(raw_text)
            except ResponseParseError as err:
                last_parse_error = err
                continue

        raise last_parse_error

    def ask_followup(
        self,
        image_bytes: bytes,
        mime_type: str,
        question: str,
        mode: str,
        analysis_summary: dict,
        chat_history: list,
    ) -> str:
        """
        Answers a student's follow-up question in clear, simple sentences.
        """
        if not question or not question.strip():
            raise GemmaServiceError("Please type a question before sending.")

        prompt = build_followup_prompt(
            question=question,
            mode=mode,
            analysis_summary=analysis_summary,
            chat_history=chat_history,
        )
        image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)

        return self._call_gemma_with_retry([prompt, image_part]).strip()