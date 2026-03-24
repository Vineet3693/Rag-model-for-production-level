#!/usr/bin/env python3
"""Run full evaluation suite for the RAG system."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.evaluation.ragas_evaluator import RagasEvaluator
from app.evaluation.trulens_evaluator import TruLensEvaluator
from app.evaluation.deepeval_tests import DeepEvalTests
from app.evaluation.score_aggregator import ScoreAggregator


def run_evaluation(dataset_path: str = None):
    """Run complete evaluation suite.
    
    Args:
        dataset_path: Path to evaluation dataset
    """
    print("🚀 Starting full evaluation suite...\n")
    
    results = {}
    
    # Run RAGAS evaluation
    print("📊 Running RAGAS evaluation...")
    ragas_eval = RagasEvaluator()
    results["ragas"] = ragas_eval.evaluate(dataset_path=dataset_path)
    print(f"   Faithfulness: {results['ragas']['faithfulness']:.3f}")
    print(f"   Relevancy: {results['ragas']['relevancy']:.3f}")
    print(f"   Answer Correctness: {results['ragas']['answer_correctness']:.3f}\n")
    
    # Run TruLens evaluation
    print("🔍 Running TruLens evaluation...")
    trulens_eval = TruLensEvaluator()
    results["trulens"] = trulens_eval.evaluate(dataset_path=dataset_path)
    print(f"   Groundedness: {results['trulens']['groundedness']:.3f}")
    print(f"   Coherence: {results['trulens']['coherence']:.3f}\n")
    
    # Run DeepEval tests
    print("🧪 Running DeepEval tests...")
    deepeval = DeepEvalTests()
    results["deepeval"] = deepeval.run_tests(dataset_path=dataset_path)
    print(f"   Tests Passed: {results['deepeval']['passed']}/{results['deepeval']['total']}\n")
    
    # Aggregate scores
    print("📈 Aggregating scores...")
    aggregator = ScoreAggregator()
    summary = aggregator.aggregate(results)
    
    print("\n" + "="*50)
    print("📋 EVALUATION SUMMARY")
    print("="*50)
    print(f"Overall Score: {summary['overall_score']:.3f}")
    print(f"RAGAS Average: {summary['ragas_avg']:.3f}")
    print(f"TruLens Average: {summary['trulens_avg']:.3f}")
    print(f"DeepEval Pass Rate: {summary['deepeval_pass_rate']:.1%}")
    print("="*50)
    
    return summary


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Run full RAG evaluation")
    parser.add_argument(
        "--dataset",
        help="Path to evaluation dataset JSON file"
    )
    parser.add_argument(
        "--output",
        help="Output file for results (default: stdout)"
    )
    
    args = parser.parse_args()
    
    try:
        summary = run_evaluation(dataset_path=args.dataset)
        
        if args.output:
            import json
            with open(args.output, 'w') as f:
                json.dump(summary, f, indent=2)
            print(f"\n💾 Results saved to {args.output}")
            
    except Exception as e:
        print(f"❌ Error during evaluation: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
