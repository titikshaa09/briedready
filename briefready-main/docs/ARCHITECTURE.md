# BriefReady — System Architecture

## Overview

BriefReady is a Flask application that turns client requests across project
domains into a structured, editable project brief. It separates explicitly
confirmed details from unclear statements and important missing information,
then prepares prioritized questions for client review.

The application uses Google Gemini when configured. If no Gemini key is
available or the provider is unavailable, the local rule-based analyzer
provides a best-effort draft and clearly discloses that limitation.

## Technology

- Python and Flask
- HTML, CSS, and JavaScript
- Google Gemini API through `google-genai`
- Pydantic response validation
- Pytest
- JSON over the `/analyze` endpoint

## Request flow

1. The browser submits the client request to `POST /analyze`.
2. Flask validates that the request is a non-empty string no longer than
   10,000 characters.
3. If Gemini is configured, `src/llm_client.py` sends the request as untrusted
   data with the versioned prompt.
4. Pydantic validates Gemini's response. Unclear-item evidence must be an exact
   substring of the submitted request.
5. If Gemini is unconfigured or unavailable, `src/analyzer.py` creates a local
   best-effort analysis and adds limitations to the response.
6. The browser renders the classifications, structured brief, and prioritized
   questions. Brief fields can be edited before copying or sharing.

## Main components

| Component | Responsibility |
|---|---|
| `app.py` | Flask routes, input validation, Gemini/fallback selection |
| `src/config.py` | Gemini model and API-key configuration |
| `src/llm_client.py` | Gemini requests, schema validation, evidence verification |
| `src/analyzer.py` | Local rule-based analysis and project discovery prompts |
| `src/validation.py` | Request input validation |
| `schemas/output_schema.py` | Pydantic brief, classification, and question schemas |
| `prompts/v1.0.0.txt` | Gemini analysis instructions |
| `templates/index.html` | BriefReady page structure |
| `static/css/style.css` | Responsive visual design |
| `static/js/app.js` | Analysis, editing, copy, and reset interactions |
| `tests/` | API, schema, validation, and local analyzer tests |

## Analysis response

The `/analyze` response includes a project overview, confirmed requirements,
unclear requirements with evidence, missing information, definition of done,
prioritized questions, ambiguity findings, uncertainty, and limitations.
Missing information is presented as a prompt for client confirmation, not as
an established project fact.

## Configuration

Set `GEMINI_API_KEY` and optionally `GEMINI_MODEL` in the local `.env` file.
The default model is `gemini-2.5-flash`. `.env` is ignored by Git; do not commit
real API credentials.

## Limitations

- The local fallback uses heuristics and is less context-aware than Gemini.
- Gemini output can vary; schema and exact-evidence checks reduce but do not
  eliminate errors.
- Brief classifications and generated questions require human/client review.
- The application has no project-history database.
