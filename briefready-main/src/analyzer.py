import re

from schemas.output_schema import (
    AnalysisResponse,
    AmbiguityFinding,
    MissingInformation,
    PrioritizedQuestion,
    UnclearRequirement,
)


AMBIGUITY_RULES = [
    {
        "pattern": r"\b(?:fast|quick|quickly|rapid|speedy)\b",
        "category": "performance",
        "reason": "The performance expectation has no measurable response-time or throughput target.",
        "question": "What response-time or throughput target should the project meet?",
        "priority": "high",
    },
    {
        "pattern": r"\b(?:many|a lot of|large number of)\s+(?:concurrent\s+)?users\b",
        "category": "scalability",
        "reason": "The expected number of users or concurrent workload is not defined.",
        "question": "How many users should the product support, and how many at once?",
        "priority": "high",
    },
    {
        "pattern": r"\b(?:easy(?:[- ]to[- ]use)?|user[- ]friendly|intuitive|simple)\b",
        "category": "usability",
        "reason": "The usability expectation is subjective and has no observable success criteria.",
        "question": "What user tasks or usability outcomes should be used to evaluate this?",
        "priority": "medium",
    },
    {
        "pattern": r"\b(?:modern|attractive|beautiful|appealing|professional|clean)\b",
        "category": "usability",
        "reason": "The requested visual direction is subjective and does not specify a style or reference.",
        "question": "What visual style, examples, or brand guidelines should the design follow?",
        "priority": "medium",
    },
    {
        "pattern": r"\b(?:secure|highly secure|very secure|safe)\b",
        "category": "security",
        "reason": "The required security controls, standards, or threat model are not specified.",
        "question": "Which security controls or standards must the product meet?",
        "priority": "high",
    },
    {
        "pattern": r"\b(?:scalable|robust|reliable|highly available)\b",
        "category": "reliability",
        "reason": "The quality goal is not tied to measurable operating or recovery criteria.",
        "question": "What measurable availability, workload, or recovery targets are required?",
        "priority": "high",
    },
    {
        "pattern": r"\b(?:seamless|smooth|great|good|best)\b",
        "category": "other",
        "reason": "This subjective quality term does not describe an observable outcome.",
        "question": "What specific, observable outcome should this describe?",
        "priority": "medium",
    },
    {
        "pattern": r"\b(?:increase|improve|grow|boost)\s+(?:brand\s+)?(?:awareness|sales|engagement|traffic|conversions?)\b",
        "category": "functionality",
        "reason": "The desired marketing outcome is not tied to a baseline, measurable target, or timeframe.",
        "question": "Which metric, baseline, target change, and timeframe define success?",
        "priority": "high",
    },
    {
        "pattern": r"\b(?:soon|asap|as soon as possible)\b",
        "category": "completeness",
        "reason": "The requested timing is not a specific date or agreed delivery window.",
        "question": "What is the required delivery date or acceptable delivery window?",
        "priority": "high",
    },
    {
        "pattern": r"\b(?:should|must|needs? to)\s+support\s*(?:\.{3}|…)?$",
        "category": "completeness",
        "reason": "The request does not say what capability should be supported.",
        "question": "What capability or user action should be supported?",
        "priority": "high",
    },
]

COMMON_MISSING_INFORMATION = [
    (
        "Project scope and deliverables",
        "The request does not define the complete in-scope work and expected deliverables.",
        "What exactly is in scope, and which deliverables should be handed over?",
        "high",
    ),
    (
        "Budget",
        "No budget or budget range is stated.",
        "What is the approved budget or budget range?",
        "high",
    ),
    (
        "Delivery deadline",
        "No target launch or delivery date is stated.",
        "When does the project need to be delivered or launched?",
        "high",
    ),
    (
        "Acceptance criteria",
        "No objective criteria are provided for approving the finished work.",
        "What conditions must be met for the client to accept the completed project?",
        "high",
    ),
    (
        "Target audience",
        "The intended users or audience are not identified.",
        "Who is the primary target audience or user group?",
        "medium",
    ),
]


def _request_segments(requirement: str) -> list[str]:
    segments = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", requirement.strip()):
        segments.extend(
            part.strip(" \t,;")
            for part in re.split(r"[,;]", sentence)
            if part.strip(" \t,;")
        )
    return segments


def _missing_information(requirement: str) -> list[tuple[str, str, str, str]]:
    lowered = requirement.casefold()
    missing = list(COMMON_MISSING_INFORMATION)

    if re.search(r"\b(?:website|web site|webpage|web page)\b", lowered):
        missing.extend(
            [
                (
                    "Page count and sitemap",
                    "The requested website's page count and information structure are not stated.",
                    "How many pages are needed, and what should each page contain?",
                    "medium",
                ),
                (
                    "Content and assets",
                    "It is not clear who will supply copy, images, and other website assets.",
                    "Who will provide and approve the website content and assets?",
                    "medium",
                ),
            ]
        )
    if re.search(r"\b(?:payment|checkout|pay|billing)\b", lowered):
        missing.append(
            (
                "Payment methods and provider",
                "The payment methods and payment provider are not identified.",
                "Which payment methods and payment provider should be supported?",
                "high",
            )
        )
    if re.search(r"\b(?:mobile app|mobile application|ios|android)\b", lowered):
        missing.append(
            (
                "Mobile platforms and devices",
                "Supported operating systems, devices, and versions are not stated.",
                "Which mobile platforms, devices, and minimum OS versions are in scope?",
                "medium",
            )
        )
    if re.search(r"\b(?:logo|graphic design|brand identity|illustration|poster)\b", lowered):
        missing.extend(
            [
                (
                    "Design usage and placements",
                    "The intended uses and placements for the design are not described.",
                    "Where will the design be used, and which versions or placements are needed?",
                    "medium",
                ),
                (
                    "Source files and export formats",
                    "Required editable source files and final export formats are not stated.",
                    "Which editable source files, file formats, and sizes should be delivered?",
                    "medium",
                ),
            ]
        )
    if re.search(
        r"\b(?:marketing|brand awareness|campaign|social media|advertising|promote)\b",
        lowered,
    ):
        missing.extend(
            [
                (
                    "Marketing channels",
                    "The channels or placements for the marketing work are not identified.",
                    "Which channels and placements should the campaign use?",
                    "medium",
                ),
                (
                    "Campaign measurement",
                    "No measurement source or success target is defined for the campaign.",
                    "Which metric, baseline, target, and reporting source will define campaign success?",
                    "high",
                ),
            ]
        )
    return missing


def analyze_requirement(requirement: str) -> AnalysisResponse:
    """Create a best-effort local BriefReady analysis without an AI service."""
    confirmed = []
    unclear = []
    findings = []
    questions = []

    for segment in _request_segments(requirement):
        matched = []
        for rule in AMBIGUITY_RULES:
            for match in re.finditer(rule["pattern"], segment, re.IGNORECASE):
                matched.append((rule, match))

        if not matched:
            confirmed.append(segment)
            continue

        for rule, match in matched:
            evidence = match.group(0)
            unclear.append(
                UnclearRequirement(
                    text=evidence,
                    evidence=evidence,
                    reason=rule["reason"],
                )
            )
            findings.append(
                AmbiguityFinding(
                    original_text=evidence,
                    category=rule["category"],
                    explanation=rule["reason"],
                    evidence=segment,
                    clarification_questions=[rule["question"]],
                )
            )
            questions.append(
                PrioritizedQuestion(
                    question=rule["question"],
                    priority=rule["priority"],
                    related_to=evidence,
                )
            )

    missing = _missing_information(requirement)
    missing_items = []
    for topic, reason, question, priority in missing:
        if topic == "Target audience" and re.search(
            r"\b(?:user|audience|customer|visitor|client|employee|patient)\b",
            requirement,
            re.IGNORECASE,
        ):
            continue
        missing_items.append(MissingInformation(topic=topic, reason=reason))
        questions.append(
            PrioritizedQuestion(
                question=question,
                priority=priority,
                related_to=topic,
            )
        )

    if not confirmed:
        confirmed = []

    overview = " ".join(_request_segments(requirement))
    if not overview:
        overview = "Project overview to be confirmed with the client."

    return AnalysisResponse(
        status="needs_clarification" if unclear or missing_items else "analysis_complete",
        summary=(
            f"Draft project brief created with {len(confirmed)} confirmed, "
            f"{len(unclear)} unclear, and {len(missing_items)} missing item(s)."
        ),
        project_overview=overview,
        confirmed_requirements=confirmed,
        unclear_requirements=unclear,
        missing_information=missing_items,
        definition_of_done=(
            "To be confirmed. The client must define measurable acceptance "
            "conditions for considering the project complete."
        ),
        prioritized_questions=questions,
        findings=findings,
        uncertainty={
            "level": "high",
            "reason": (
                "This local fallback uses keyword patterns and standard project "
                "discovery prompts; review all classifications with the client."
            ),
        },
        limitations=[
            "Gemini is not used for this result; it was generated by local rules.",
            "The local analyzer may miss context-specific ambiguity or over-identify common project gaps.",
            "Human review and client confirmation are required.",
        ],
    )
