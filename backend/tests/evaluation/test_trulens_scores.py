"""Evaluation tests for TruLens scores."""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from backend.app.evaluation.trulens_evaluator import TruLensEvaluator


class TestTruLensEvaluation:
    """Test cases for TruLens evaluation metrics."""

    @pytest.fixture
    def mock_trulens_response(self):
        """Mock TruLens evaluation response."""
        return {
            "groundedness": 0.88,
            "relevance": 0.92,
            "coherence": 0.85
        }

    @pytest.fixture
    def evaluator(self, mock_trulens_response):
        """Create TruLensEvaluator instance."""
        with patch('trulens.tru_app.TruApp') as mock_tru:
            mock_instance = MagicMock()
            mock_instance.get_records = MagicMock(return_value=[
                {"groundedness": 0.88, "relevance": 0.92, "coherence": 0.85}
            ])
            mock_tru.return_value = mock_instance
            
            yield TruLensEvaluator()

    def test_evaluate_groundedness(self, evaluator):
        """Test groundedness metric evaluation."""
        question = "What is the company's 401k matching policy?"
        answer = "The company matches 50% up to 6% of salary."
        contexts = [
            "401k matching is 50% of employee contributions up to 6% of annual salary.",
            "Vesting schedule is 3 years."
        ]
        
        score = evaluator.evaluate_groundedness(question, answer, contexts)
        
        assert 0 <= score <= 1
        assert score > 0.5  # Should be well-grounded

    def test_evaluate_relevance(self, evaluator):
        """Test relevance metric evaluation."""
        question = "How does performance review work?"
        answer = "Annual reviews are conducted in Q4 with self-assessment and manager feedback."
        contexts = ["Performance reviews happen annually in Q4."]
        
        score = evaluator.evaluate_relevance(question, answer, contexts)
        
        assert 0 <= score <= 1
        assert score > 0.7  # Highly relevant

    def test_evaluate_coherence(self, evaluator):
        """Test coherence metric evaluation."""
        answer = """
        The health insurance plan includes medical, dental, and vision coverage. 
        Employees can choose between PPO and HMO plans. 
        Premiums are shared 80/20 between company and employee.
        """
        
        score = evaluator.evaluate_coherence(answer)
        
        assert 0 <= score <= 1
        assert score > 0.6  # Should be coherent

    def test_full_trulens_evaluation(self, evaluator):
        """Test complete TruLens evaluation suite."""
        question = "What is the sick leave policy?"
        answer = "Employees receive 10 days of paid sick leave annually, accruing monthly."
        contexts = [
            "Sick leave entitlement is 10 days per year.",
            "Sick leave accrues at 0.83 days per month."
        ]
        
        results = evaluator.evaluate_all(question, answer, contexts)
        
        assert "groundedness" in results
        assert "relevance" in results
        assert "coherence" in results
        assert all(0 <= v <= 1 for v in results.values())

    def test_feedback_function_creation(self, evaluator):
        """Test creating custom feedback functions."""
        feedback_fn = evaluator.create_feedback_function("groundedness")
        
        assert feedback_fn is not None
        assert callable(feedback_fn)

    def test_leaderboard_generation(self, evaluator):
        """Test generating evaluation leaderboard."""
        records = [
            {"app_id": "v1", "groundedness": 0.80, "relevance": 0.85},
            {"app_id": "v2", "groundedness": 0.88, "relevance": 0.92},
            {"app_id": "v3", "groundedness": 0.85, "relevance": 0.89}
        ]
        
        leaderboard = evaluator.generate_leaderboard(records)
        
        assert len(leaderboard) > 0
        assert "rank" in leaderboard[0] or leaderboard[0].get("app_id") == "v2"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
