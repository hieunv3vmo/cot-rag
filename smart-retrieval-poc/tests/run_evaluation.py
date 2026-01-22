import json
import time
import sys
import os

# Add parent dir to path to import services
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.orchestrator import SearchOrchestrator
from utils.logger import RealTimeLogger

class TestLogger(RealTimeLogger):
    """Silent logger for testing"""
    def log(self, message: str, step: str = "INFO"):
        # print(f"[{step}] {message}") # Uncomment to see logs during test
        pass

def run_evaluation():
    print("🚀 Starting Evaluation Run...")
    
    # Load dataset
    with open('smart-retrieval-poc/tests/evaluation_dataset.json', 'r') as f:
        queries = json.load(f)

    results = []
    orchestrator = SearchOrchestrator(TestLogger())

    for item in queries:
        print(f"\nProcessing: {item['query']} ({item['type']})")
        start_time = time.time()
        
        try:
            response = orchestrator.process_query(item['query'])
            duration = time.time() - start_time
            
            result_item = {
                "id": item["id"],
                "query": item["query"],
                "type": item["type"],
                "duration": round(duration, 2),
                "answer": response.get("answer", "No answer"),
                "source_count": len(response.get("sources", [])),
                "needs_clarification": "clarification_options" in response
            }
        except Exception as e:
            print(f"Error: {e}")
            result_item = {
                "id": item["id"],
                "query": item["query"],
                "error": str(e),
                "status": "FAILED"
            }

        results.append(result_item)
        print(f"✅ Done in {result_item.get('duration')}s")

    # Save Report
    with open('smart-retrieval-poc/tests/evaluation_report.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    # Generate Markdown Summary
    markdown_report = "# 📊 Evaluation Report\n\n"
    markdown_report += "| Query | Type | Time (s) | Sources | Clarification? |\n"
    markdown_report += "|-------|------|----------|---------|----------------|\n"
    
    for r in results:
        clarification = "Yes" if r.get("needs_clarification") else "No"
        markdown_report += f"| {r['query']} | {r['type']} | {r.get('duration', 'N/A')} | {r.get('source_count', 0)} | {clarification} |\n"
    
    with open('smart-retrieval-poc/tests/evaluation_summary.md', 'w') as f:
        f.write(markdown_report)

    print("\n🎉 Evaluation Complete! Report saved to smart-retrieval-poc/tests/evaluation_summary.md")

if __name__ == "__main__":
    run_evaluation()
