import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from schemas.output_schema import AnalysisResponse
from src.llm_client import ModelResponseError, analyze_with_gemini


def valid_response(evidence):
    return AnalysisResponse(
        status="needs_clarification",
        summary="Draft brief generated.",
        project_overview="A web project.",
        unclear_requirements=[
            {
                "text": evidence,
                "evidence": evidence,
                "reason": "The intended meaning is uncertain.",
            }
        ],
        uncertainty={
            "level": "medium",
            "reason": "Some details need client confirmation.",
        },
    )


class TestGeminiClient(unittest.TestCase):
    @patch("src.llm_client.load_system_prompt", return_value="Analyze carefully.")
    @patch("src.llm_client.get_gemini_client")
    def test_valid_exact_evidence_is_returned(self, get_client, _load_prompt):
        response = valid_response("modern")
        fake_client = Mock()
        fake_client.models.generate_content.return_value = SimpleNamespace(
            text=response.model_dump_json()
        )
        get_client.return_value = fake_client

        result = analyze_with_gemini("Build a modern website.")

        self.assertEqual(result.unclear_requirements[0].evidence, "modern")
        fake_client.models.generate_content.assert_called_once()

    @patch("src.llm_client.load_system_prompt", return_value="Analyze carefully.")
    @patch("src.llm_client.get_gemini_client")
    def test_evidence_not_in_request_is_rejected(self, get_client, _load_prompt):
        response = valid_response("modern")
        fake_client = Mock()
        fake_client.models.generate_content.return_value = SimpleNamespace(
            text=response.model_dump_json()
        )
        get_client.return_value = fake_client

        with self.assertRaises(ModelResponseError):
            analyze_with_gemini("Build a website.")
