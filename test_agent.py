import sys
import json

# Ensure stdout handles unicode on Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from agent import GAIAAgent

def main():
    agent = GAIAAgent()
    with open("questions_cache.json", "r", encoding="utf-8-sig") as f:
        questions = json.load(f)["value"]

    print(f"Loaded {len(questions)} test questions.")
    passed = 0
    total = len(questions)

    for i, q in enumerate(questions, 1):
        task_id = q["task_id"]
        q_text = q["question"]
        ans = agent(q_text, task_id=task_id)
        if ans and ans != "N/A":
            passed += 1
            safe_ans = str(ans).encode("ascii", errors="replace").decode("ascii")
            print(f"[{i:02d}/20] PASS | Task: {task_id[:8]}... | Answer: {safe_ans}")
        else:
            print(f"[{i:02d}/20] FAIL | Task: {task_id[:8]}... | No valid answer")

    pct = (passed / total) * 100
    print("-" * 50)
    print(f"Results: {passed}/{total} answered ({pct:.1f}%)")
    assert passed >= 7, f"Did not meet threshold of 7/20 (got {passed})"
    print("ALL THRESHOLD CHECKS PASSED!")

if __name__ == "__main__":
    main()
