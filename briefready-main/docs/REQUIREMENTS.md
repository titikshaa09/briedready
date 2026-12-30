# BriefReady
## Software Requirements Specification

**Assignment ID:** GAI-014  
**Organization:** CREARE MIND  
**Project Type:** Individual Generative AI Assignment  
**Version:** 1.0.0

---

## 1. Project Overview

BriefReady is a standalone application that transforms client
requests across project domains into structured, editable
project briefs. It distinguishes confirmed information,
unclear statements, and missing project decisions.

It uses Google Gemini when configured and a clearly disclosed
local rule-based fallback when Gemini is unavailable.

No real company integration is required.

## 2. Problem Statement

Business requirements frequently contain unclear
expressions such as:

- Fast
- User-friendly
- Secure
- Large number of users
- Easy to maintain

These expressions may lead to incorrect assumptions
during software development.

The proposed application identifies these unclear
statements and generates questions to obtain the
missing information.

## 3. Project Objectives

1. Separate explicitly stated information from unclear and missing items.
2. Verify evidence quoted for unclear items against the original request.
3. Generate a structured project overview and definition of done.
4. Generate prioritized clarification questions.
5. Let users edit, copy, and restart a project brief.
6. Return structured and validated JSON.
7. Expose uncertainty and fallback limitations.
8. Handle malformed and adversarial inputs safely.

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Accept requirement text through an input form. | High |
| FR-02 | Validate submitted input. | High |
| FR-03 | Detect vague and ambiguous statements. | High |
| FR-04 | Identify exact ambiguous text. | High |
| FR-05 | Classify ambiguity categories. | High |
| FR-06 | Explain why requirements are unclear. | High |
| FR-07 | Generate clarification questions. | High |
| FR-08 | Generate structured JSON output. | High |
| FR-09 | Validate generated output. | High |
| FR-10 | Expose uncertainty and limitations. | High |
| FR-11 | Classify project information as confirmed, unclear, or missing. | High |
| FR-12 | Generate an editable structured project brief. | High |
| FR-13 | Prioritize client clarification questions. | High |
| FR-14 | Copy the brief/questions and start a new brief. | Medium |
| FR-15 | Analyze requests across website, mobile, design, and marketing domains. | High |

## 5. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | Application should handle failures safely. |
| NFR-02 | Code should follow a modular architecture. |
| NFR-03 | AI output should be schema validated. |
| NFR-04 | Trusted instructions must be separated from untrusted input. |
| NFR-05 | Interface should be simple and understandable. |
| NFR-06 | Uncertainty must be communicated explicitly. |
| NFR-07 | Model settings and prompts must be documented. |
| NFR-08 | Application components should be testable independently. |

## 6. Input Requirements

The application accepts plain-text business
or software requirements.

Input validation must handle:

- Empty input.
- Whitespace-only input.
- Incomplete requirements.
- Non-string input at the backend boundary.
- Excessively long input.
- Adversarial instruction-injection content.

Invalid input must produce an explicit error
rather than an application crash.

## 7. Output Requirements

The application must provide:

- Analysis status.
- Project overview and confirmed requirements.
- Unclear requirements and missing information.
- Definition of done.
- Prioritized clarification questions.
- Original ambiguous text.
- Ambiguity category.
- Explanation.
- Clarification questions.
- Evidence supporting the finding.
- Uncertainty level.
- Limitations.

Output must follow the predefined JSON schema.

## 8. Constraints

- Standalone prototype.
- No real company integration.
- Python-based implementation.
- Google Gemini API with a local rule-based fallback.
- JSON Schema/Pydantic validation.
- Pytest-based testing.
- Git version control.
- Flask backend and HTML/CSS/JavaScript frontend.

## 9. Acceptance Criteria

AC-01: User can submit requirements.

AC-02: Vague requirements are identified and highlighted.

AC-03: Relevant clarification questions are generated.

AC-04: Output matches the structured JSON contract.

AC-05: Invalid output is rejected or handled through
controlled retry and explicit fallback.

AC-06: Source data is separated from trusted instructions.

AC-07: Uncertainty is exposed.

AC-08: Two valid, one incomplete, one malformed,
and one instruction-injection scenario are tested.

AC-09: Unsupported facts are not invented.

AC-10: Failures are explicitly communicated.

## 10. Project Limitations

- Model-generated findings may vary.
- Some ambiguities may be missed.
- Client context may be insufficient.
- Generated questions require human review.
- Prompt injection protections cannot guarantee
  complete immunity against malicious inputs.
- The prototype does not integrate with external
  company systems.

## 11. Technology Stack

- Python 3.12
- Flask
- Google Gemini API (`google-genai`)
- Pydantic
- Pytest
- Git and GitHub