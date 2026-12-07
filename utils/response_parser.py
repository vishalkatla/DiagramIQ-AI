import json
import re


class ResponseParseError(Exception):
    """Raised when Gemma's response cannot be cleanly converted into structured sections."""
    pass


def _extract_json_text(raw_text: str) -> str:
    """Strips markdown fences or preamble text and isolates the JSON object."""
    if not raw_text:
        return ""

    cleaned = raw_text.strip()

    # Handle complete or unclosed ```json fences
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)(?:```|$)", cleaned, re.IGNORECASE)
    if fence_match and "{" in fence_match.group(1):
        cleaned = fence_match.group(1).strip()

    start_idx = cleaned.find("{")
    end_idx = cleaned.rfind("}")
    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
        return cleaned[start_idx : end_idx + 1]

    return cleaned


def _repair_common_json_issues(candidate: str) -> str:
    """Fixes common trailing commas before } or ] without altering meaning."""
    return re.sub(r",\s*([}\]])", r"\1", candidate)


def _safe_str(value, default: str = "") -> str:
    if value is None:
        return default
    text = str(value).strip()
    return text if text else default


def _safe_list(value) -> list:
    return value if isinstance(value, list) else []


def normalize_analysis_data(data: dict) -> dict:
    """
    Validates and normalizes every section for clean educational display.
    Never invents missing components or connections.
    """
    components = []
    for item in _safe_list(data.get("components")):
        if isinstance(item, dict):
            components.append(
                {
                    "name": _safe_str(item.get("name"), "Visible Component"),
                    "visible_label": _safe_str(
                        item.get("visible_label"), "Not clearly readable in the image"
                    ),
                    "what_is_it": _safe_str(
                        item.get("what_is_it"),
                        "This is one of the main visible parts shown in the diagram.",
                    ),
                    "what_does_it_do": _safe_str(
                        item.get("what_does_it_do"),
                        "Its exact function is not fully explained by the visible label alone.",
                    ),
                    "why_used": _safe_str(
                        item.get("why_used"),
                        "It supports the overall workflow shown in the diagram.",
                    ),
                    "how_it_works": _safe_str(
                        item.get("how_it_works"),
                        "It interacts with neighboring parts based on the drawn connections.",
                    ),
                    "how_connected": _safe_str(
                        item.get("how_connected"),
                        "Please check the arrows next to this component in the image.",
                    ),
                    "clarity_note": _safe_str(
                        item.get("clarity_note"), "Visible in the uploaded diagram."
                    ),
                }
            )

    connections = []
    for conn in _safe_list(data.get("connections")):
        if isinstance(conn, dict):
            connections.append(
                {
                    "title": _safe_str(conn.get("title"), "Component Connection"),
                    "explanation": _safe_str(
                        conn.get("explanation"),
                        "A connection line is visible between these parts, though the exact details are limited.",
                    ),
                }
            )

    working_steps = []
    for idx, step in enumerate(_safe_list(data.get("working_steps")), start=1):
        if isinstance(step, dict):
            working_steps.append(
                {
                    "step_title": _safe_str(step.get("step_title"), f"Step {idx}"),
                    "description": _safe_str(step.get("description"), ""),
                }
            )
        elif isinstance(step, str) and step.strip():
            working_steps.append(
                {
                    "step_title": f"Step {idx}",
                    "description": step.strip(),
                }
            )

    technical_terms = []
    for term_obj in _safe_list(data.get("technical_terms")):
        if isinstance(term_obj, dict):
            term = _safe_str(term_obj.get("term"))
            if term:
                technical_terms.append(
                    {
                        "term": term,
                        "simple_meaning": _safe_str(
                            term_obj.get("simple_meaning"),
                            "A key term used in this diagram.",
                        ),
                        "why_important": _safe_str(
                            term_obj.get("why_important"),
                            "Understanding this term helps you follow how the system operates.",
                        ),
                    }
                )

    important_points = [
        _safe_str(p) for p in _safe_list(data.get("important_points")) if _safe_str(p)
    ]

    uncertainties = [
        _safe_str(u) for u in _safe_list(data.get("uncertainties")) if _safe_str(u)
    ]
    if not uncertainties:
        uncertainties = [
            "All major labels and connections in this image appear clear and readable."
        ]

    viva_questions = []
    for vq in _safe_list(data.get("viva_questions")):
        if isinstance(vq, dict):
            q_text = _safe_str(vq.get("question"))
            a_text = _safe_str(vq.get("answer"))
            if q_text:
                viva_questions.append(
                    {
                        "question": q_text,
                        "answer": a_text
                        or "Review the diagram connections above to answer this clearly.",
                    }
                )

    return {
        "diagram_title": _safe_str(data.get("diagram_title"), "Technical Diagram Guide"),
        "diagram_type": _safe_str(data.get("diagram_type"), "Technical Diagram"),
        "image_clarity": _safe_str(data.get("image_clarity"), "Mostly Clear"),
        "what_is_this_about": _safe_str(
            data.get("what_is_this_about"),
            "This diagram illustrates a technical process and how its parts work together.",
        ),
        "how_to_read": _safe_str(
            data.get("how_to_read"),
            "Follow the shapes and connecting arrows from the starting point to see how information or control moves.",
        ),
        "components": components,
        "connections": connections,
        "working_steps": working_steps,
        "real_world_example": _safe_str(
            data.get("real_world_example"),
            "No specific real-world example was returned for this diagram. Ask DiagramIQ below for an everyday example!",
        ),
        "technical_terms": technical_terms,
        "important_points": important_points,
        "uncertainties": uncertainties,
        "viva_questions": viva_questions,
        "revision_summary": _safe_str(data.get("revision_summary"), ""),
        "user_question_answer": _safe_str(data.get("user_question_answer"), ""),
        "conclusion": _safe_str(
            data.get("conclusion"),
            "Studying each component and how the arrows connect them gives a clear picture of how the whole system works.",
        ),
    }


def parse_gemma_analysis(raw_text: str) -> dict:
    """
    Parses Gemma's structured response cleanly.
    Never returns raw JSON or unformatted model output to the frontend.
    """
    if not raw_text or not raw_text.strip():
        raise ResponseParseError(
            "The AI returned an empty response. Please click Analyze Diagram again."
        )

    json_candidate = _extract_json_text(raw_text)

    for attempt_text in (json_candidate, _repair_common_json_issues(json_candidate)):
        try:
            parsed = json.loads(attempt_text)
            if isinstance(parsed, dict) and (
                "what_is_this_about" in parsed
                or "components" in parsed
                or "diagram_title" in parsed
            ):
                return normalize_analysis_data(parsed)
        except json.JSONDecodeError:
            continue

    raise ResponseParseError(
        "The AI explanation was cut off or formatted unexpectedly. Please click Analyze Diagram to try again."
    )