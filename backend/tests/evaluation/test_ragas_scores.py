"""Evaluation tests for RAGAS scores."""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from backend.app.evaluation.ragas_evaluator import RagasEvaluator


class TestRagasEvaluation:
    """Test cases for RAGAS evaluation metrics."""

    @pytest.fixture
    def mock_ragas_response(self):
        """Mock RAGAS evaluation response."""
        return {
            "faithfulness": 0.85,
            "answer_relevancy": 0.90,
            "context_precision": 0.88,
            "context_recall": 0.82,
            "answer_similarity": 0.91
        }

    @pytest.fixture
    def evaluator(self, mock_ragas_response):
        """Create RagasEvaluator instance."""
        with patch('ragas.evaluate') as mock_evaluate:
            mock_result = MagicMock()
            mock_result.to_pandas = MagicMock(return_value=MagicMock(mean=lambda: mock_ragas_response))
            mock_evaluate.return_value = mock_result
            
            yield RagasEvaluator()

    def test_evaluate_faithfulness(self, evaluator):
        """Test faithfulness metric evaluation."""
        question = "What is the company's remote work policy?"
        answer = "Employees can work remotely up to 3 days per week."
        contexts = [
            "The company allows remote work for up to 3 days weekly.",
            "Office attendance is required for 2 days minimum."
        ]
        
        score = evaluator.evaluate_faithfulness(question, answer, contexts)
        
        assert 0 <= score <= 1
        assert score > 0.5  # Should be reasonably faithful

    def test_evaluate_answer_relevancy(self, evaluator):
        """Test answer relevancy metric."""
        question = "How many vacation days do employees get?"
        answer = "Employees receive 20 vacation days annually."
        contexts = ["Annual leave policy grants 20 days of vacation."]
        
        score = evaluator.evaluate_relevancy(question, answer, contexts)
        
        assert 0 <= score <= 1
        assert score > 0.7  # Highly relevant answer

    def test_evaluate_context_precision(self, evaluator):
        """Test context precision metric."""
        question = "What is the health insurance coverage?"
        answer = "Full medical, dental, and vision coverage."
        contexts = [
            "Health insurance includes medical, dental, and vision.",
            "Retirement plans include 401k matching."  # Irrelevant
        ]
        
        score = evaluator.evaluate_context_precision(question, answer, contexts)
        
        assert 0 <= score <= 1

    def test_evaluate_context_recall(self, evaluator):
        """Test context recall metric."""
        question = "What are the parental leave benefits?"
        answer = "12 weeks paid parental leave."
        contexts = [
            "Parental leave policy provides 12 weeks paid time off.",
            "Sick leave is separate from parental leave."
        ]
        ground_truth = "The company offers 12 weeks of paid parental leave."
        
        score = evaluator.evaluate_context_recall(question, answer, contexts, ground_truth)
        
        assert 0 <= score <= 1

    def test_full_evaluation(self, evaluator):
        """Test complete RAGAS evaluation suite."""
        question = "What is the tuition reimbursement policy?"
        answer = "Up to $5000 per year for approved courses."
        contexts = [
            "Tuition reimbursement covers up to $5000 annually.",
            "Courses must be job-related for reimbursement."
        ]
        ground_truth = "Employees can receive up to $5000 per year for tuition."
        
        results = evaluator.evaluate_all(
            question=question,
            answer=answer,
            contexts=contexts,
            ground_truth=ground_truth
        )
        
        assert "faithfulness" in results
        assert "answer_relevancy" in results
        assert "context_precision" in results
        assert "context_recall" in results
        assert all(0 <= v <= 1 for v in results.values())

    def test_batch_evaluation(self, evaluator):
        """Test batch evaluation of multiple samples."""
        samples = [
            {
                "question": "What is the work hours policy?",
                "answer": "Standard hours are 9 AM to 5 PM.",
                "contexts": ["Work hours are 9-5 with flexible arrangements."],
                "ground_truth": "Standard work hours are 9 AM to 5 PM."
            },
            {
                "question": "Is there a dress code?",
                "answer": "Business casual attire is expected.",
                "contexts": ["Dress code is business casual."],
                "ground_truth": "Business casual dress code applies."
            }
        ]
        
        results = evaluator.evaluate_batch(samples)
        
        assert len(results) == len(samples)
        assert all("faithfulness" in r for r in results)

    def test_aggregate_scores(self, evaluator):
        """Test score aggregation."""
        scores = [
            {"faithfulness": 0.85, "relevancy": 0.90},
            {"faithfulness": 0.80, "relevancy": 0.88},
            {"faithfulness": 0.90, "relevancy": 0.92}
        ]
        
        aggregated = evaluator.aggregate_scores(scores)
        
        assert "avg_faithfulness" in aggregated
        assert "avg_relevancy" in aggregated
        assert 0 <= aggregated["avg_faithfulness"] <= 1
        assert 0 <= aggregated["avg_relevancy"] <= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
