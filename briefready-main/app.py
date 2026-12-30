import os

from flask import Flask, jsonify, request, render_template

from src.config import get_gemini_api_key
from src.llm_client import analyze_with_gemini, ModelResponseError
from src.analyzer import analyze_requirement
from src.validation import validate_requirement
from schemas.output_schema import (
    AnalysisError,
    AnalysisServiceError,
)


app = Flask(__name__)


def gemini_is_configured() -> bool:
    return get_gemini_api_key() is not None


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy"
    }), 200


@app.route("/analyze", methods=["POST"])
def analyze():
    # Read JSON request body.
    payload = request.get_json(silent=True)

    # Extract requirement from the JSON object.
    raw_input = (
        payload.get("requirement")
        if isinstance(payload, dict)
        else None
    )

    # Validate input before calling the AI model.
    validation_result = validate_requirement(raw_input)

    if isinstance(validation_result, AnalysisError):
        return jsonify(validation_result.model_dump()), 400

    if not gemini_is_configured():
        fallback_result = analyze_requirement(validation_result.requirement)
        fallback_result.limitations.insert(
            0,
            "Gemini is not configured, so this result uses local rule-based analysis.",
        )
        return jsonify(fallback_result.model_dump()), 200

    # Call Gemini only after successful validation.
    try:
        result = analyze_with_gemini(
            validation_result.requirement
        )

        return jsonify(result.model_dump()), 200

    except ModelResponseError:
        fallback_result = analyze_requirement(validation_result.requirement)
        fallback_result.limitations.insert(
            0,
            "Gemini is temporarily unavailable, so this result uses local rule-based analysis.",
        )
        return jsonify(fallback_result.model_dump()), 200

    except Exception:
        app.logger.exception("Unexpected error during requirement analysis.")

        error = AnalysisServiceError(
            status="error",
            error_code="MODEL_ERROR",
            message=(
                "An unexpected error occurred during analysis. "
                "Please try again later."
            )
        )

        return jsonify(error.model_dump()), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )