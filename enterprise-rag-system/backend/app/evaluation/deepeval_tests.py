"""DeepEval unit tests for RAG system validation."""
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class DeepEvalTests:
    """Run DeepEval tests for RAG quality assurance."""
    
    def __init__(self):
        self.deepeval_initialized = False
        self._initialize_deepeval()
    
    def _initialize_deepeval(self):
        """Initialize DeepEval components."""
        try:
            from deepeval import assert_test
            from deepeval.test_case import LLMTestCase
            from deepeval.metrics import FaithfulnessMetric, AnswerRelevancyMetric
            
            self.assert_test = assert_test
            self.LLMTestCase = LLMTestCase
            self.FaithfulnessMetric = FaithfulnessMetric
            self.AnswerRelevancyMetric = AnswerRelevancyMetric
            
            self.deepeval_initialized = True
            logger.info("DeepEval initialized successfully")
        except ImportError:
            logger.warning("DeepEval not installed. Install with: pip install deepeval")
            self.deepeval_initialized = False
    
    def run_test(
        self,
        question: str,
        answer: str,
        contexts: List[str],
        expected_answer: Optional[str] = None,
        threshold: float = 0.7,
    ) -> Dict[str, Any]:
        """
        Run a single DeepEval test case.
        
        Args:
            question: User query
            answer: Generated answer
            contexts: Retrieved contexts
            expected_answer: Optional ground truth answer
            threshold: Minimum acceptable score
        
        Returns:
            Test results with pass/fail status and scores
        """
        if not self.deepeval_initialized:
            return {"error": "DeepEval not available"}
        
        try:
            # Create test case
            test_case = self.LLMTestCase(
                input=question,
                actual_output=answer,
                expected_output=expected_answer,
                context=contexts,
            )
            
            # Run faithfulness test
            faithfulness_metric = self.FaithfulnessMetric(threshold=threshold)
            faithfulness_pass = False
            faithfulness_score = 0.0
            
            try:
                faithfulness_metric.measure(test_case)
                faithfulness_score = faithfulness_metric.score
                faithfulness_pass = faithfulness_metric.is_successful()
            except Exception as e:
                logger.warning(f"Faithfulness test failed: {str(e)}")
            
            # Run answer relevancy test
            relevancy_metric = self.AnswerRelevancyMetric(threshold=threshold)
            relevancy_pass = False
            relevancy_score = 0.0
            
            try:
                relevancy_metric.measure(test_case)
                relevancy_score = relevancy_metric.score
                relevancy_pass = relevancy_metric.is_successful()
            except Exception as e:
                logger.warning(f"Relevancy test failed: {str(e)}")
            
            result = {
                "passed": faithfulness_pass and relevancy_pass,
                "faithfulness": {
                    "score": faithfulness_score,
                    "passed": faithfulness_pass,
                    "threshold": threshold,
                },
                "answer_relevancy": {
                    "score": relevancy_score,
                    "passed": relevancy_pass,
                    "threshold": threshold,
                },
            }
            
            logger.info(f"DeepEval test result: {result}")
            return result
            
        except Exception as e:
            logger.error(f"DeepEval test failed: {str(e)}")
            return {"error": str(e), "passed": False}
    
    def run_batch_tests(
        self,
        test_cases: List[Dict[str, Any]],
        threshold: float = 0.7,
    ) -> Dict[str, Any]:
        """
        Run batch of DeepEval tests.
        
        Args:
            test_cases: List of test case dicts
            threshold: Minimum acceptable score
        
        Returns:
            Aggregated test results
        """
        results = []
        passed_count = 0
        
        for i, case in enumerate(test_cases):
            result = self.run_test(
                question=case.get("question", ""),
                answer=case.get("answer", ""),
                contexts=case.get("contexts", []),
                expected_answer=case.get("expected_answer"),
                threshold=threshold,
            )
            
            results.append(result)
            if result.get("passed", False):
                passed_count += 1
        
        total = len(results)
        error_count = sum(1 for r in results if "error" in r)
        
        return {
            "total_tests": total,
            "passed": passed_count,
            "failed": total - passed_count - error_count,
            "errors": error_count,
            "pass_rate": passed_count / total if total > 0 else 0,
            "detailed_results": results,
        }
    
    def create_golden_dataset_test(
        self,
        golden_dataset: List[Dict[str, Any]],
        rag_function,
        threshold: float = 0.7,
    ) -> Dict[str, Any]:
        """
        Test RAG function against golden dataset.
        
        Args:
            golden_dataset: List of {question, expected_answer} pairs
            rag_function: Function to generate answers
            threshold: Minimum acceptable score
        
        Returns:
            Test results
        """
        test_cases = []
        
        for item in golden_dataset:
            question = item["question"]
            expected = item["expected_answer"]
            
            # Generate answer using RAG
            try:
                answer = rag_function(question)
                
                test_cases.append({
                    "question": question,
                    "answer": answer,
                    "expected_answer": expected,
                    "contexts": [],  # Would need to extract from RAG pipeline
                })
            except Exception as e:
                logger.error(f"Failed to generate answer for '{question}': {str(e)}")
        
        return self.run_batch_tests(test_cases, threshold)
