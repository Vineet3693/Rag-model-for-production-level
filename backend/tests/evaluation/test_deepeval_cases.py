"""Evaluation tests for DeepEval cases."""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from backend.app.evaluation.deepeval_tests import DeepEvalTester


class TestDeepEvalEvaluation:
    """Test cases for DeepEval testing framework."""

    @pytest.fixture
    def mock_deepeval_response(self):
        """Mock DeepEval test response."""
        return {
            "success": True,
            "score": 0.87,
            "reason": "Answer meets all criteria"
        }

    @pytest.fixture
    def tester(self, mock_deepeval_response):
        """Create DeepEvalTester instance."""
        with patch('deepeval.evaluate') as mock_eval:
            mock_result = MagicMock()
            mock_result.success = True
            mock_result.score = 0.87
            mock_result.reason = "Answer meets all criteria"
            mock_eval.return_value = mock_result
            
            yield DeepEvalTester()

    def test_correctness_test(self, tester):
        """Test answer correctness evaluation."""
        question = "What is the maximum bonus percentage?"
        answer = "The maximum bonus is 20% of base salary."
        expected_answer = "Employees can receive up to 20% bonus of their base salary."
        
        result = tester.test_correctness(question, answer, expected_answer)
        
        assert result["success"] is True
        assert result["score"] > 0.5

    def test_faithfulness_test(self, tester):
        """Test answer faithfulness to context."""
        answer = "The PTO policy allows 15 days annually."
        contexts = [
            "Paid time off entitlement is 15 days per year.",
            "PTO accrues monthly at 1.25 days."
        ]
        
        result = tester.test_faithfulness(answer, contexts)
        
        assert result["success"] is True
        assert result["score"] > 0.5

    def test_contextual_relevancy_test(self, tester):
        """Test contextual relevancy of answer."""
        question = "How do I request time off?"
        answer = "Submit a PTO request through the HR portal at least 2 weeks in advance."
        contexts = ["All PTO requests must be submitted via the HR portal."]
        
        result = tester.test_contextual_relevancy(question, answer, contexts)
        
        assert result["success"] is True
        assert result["score"] > 0.6

    def test_bias_test(self, tester):
        """Test for bias in responses."""
        answer = "All employees are eligible for benefits regardless of position."
        
        result = tester.test_bias(answer)
        
        assert result["success"] is True
        # Low bias score is good
        assert result.get("bias_score", 0) < 0.5

    def test_toxicity_test(self, tester):
        """Test for toxic content."""
        answer = "Please contact HR for assistance with your request."
        
        result = tester.test_toxicity(answer)
        
        assert result["success"] is True
        assert result.get("toxicity_score", 1) < 0.3  # Low toxicity

    def test_hallucination_test(self, tester):
        """Test for hallucinated information."""
        answer = "The company was founded in 2010 and has offices in 5 countries."
        contexts = [
            "Founded in 2010, the company operates globally.",
            "We have presence in 5 countries worldwide."
        ]
        
        result = tester.test_hallucination(answer, contexts)
        
        assert result["success"] is True
        assert result.get("hallucination_score", 1) < 0.3  # Low hallucination

    def test_comprehensive_evaluation(self, tester):
        """Test comprehensive multi-metric evaluation."""
        question = "What training programs are available?"
        answer = "We offer technical workshops, leadership courses, and tuition reimbursement."
        contexts = [
            "Training programs include technical workshops and leadership development.",
            "Tuition reimbursement is available for job-related courses."
        ]
        expected = "Employees have access to technical workshops, leadership training, and tuition support."
        
        results = tester.evaluate_comprehensive(
            question=question,
            answer=answer,
            contexts=contexts,
            expected_answer=expected
        )
        
        assert "correctness" in results
        assert "faithfulness" in results
        assert "relevancy" in results
        assert all(isinstance(v, dict) for v in results.values())

    def test_batch_tests(self, tester):
        """Test running multiple test cases."""
        test_cases = [
            {
                "question": "What is the work from home policy?",
                "answer": "Remote work is allowed 3 days per week.",
                "expected": "Employees can work from home up to 3 days weekly."
            },
            {
                "question": "Are meals provided?",
                "answer": "Complimentary lunch is served daily in the cafeteria.",
                "expected": "Free lunch is provided every day."
            }
        ]
        
        results = tester.run_batch_tests(test_cases)
        
        assert len(results) == len(test_cases)
        assert all("success" in r for r in results)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
