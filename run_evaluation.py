import os
import sys
import json
import requests
import pandas as pd

# Safe stdout on Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from agent import GAIAAgent

DEFAULT_API_URL = "https://agents-course-unit4-scoring.hf.space"
DEFAULT_USERNAME = "vlivlk18"
DEFAULT_AGENT_CODE = "https://huggingface.co/spaces/vlivlk18/unit4-final-assignment/tree/main"

def evaluate_and_submit(dry_run: bool = False, username: str = DEFAULT_USERNAME, agent_code: str = DEFAULT_AGENT_CODE):
    print("=" * 60)
    print("HUGGING FACE AGENTS COURSE - UNIT 4 EVALUATION & SUBMISSION")
    print(f"Username:   {username}")
    print(f"Agent Code: {agent_code}")
    print(f"Dry Run:    {dry_run}")
    print("=" * 60)

    # 1. Instantiate agent
    agent = GAIAAgent()

    # 2. Fetch live questions from official scoring API
    questions_url = f"{DEFAULT_API_URL}/questions"
    print(f"\n1. Fetching questions from {questions_url}...")
    resp = requests.get(questions_url, timeout=20)
    resp.raise_for_status()
    questions = resp.json()
    print(f"   Successfully fetched {len(questions)} evaluation questions.")

    # 3. Run agent on each question
    print(f"\n2. Processing questions with GAIAAgent...")
    answers_payload = []
    log_rows = []

    for idx, item in enumerate(questions, 1):
        task_id = item["task_id"]
        q_text = item["question"]
        ans = agent(q_text, task_id=task_id)
        answers_payload.append({
            "task_id": task_id,
            "submitted_answer": ans
        })
        safe_ans = str(ans).encode("ascii", errors="replace").decode("ascii")
        safe_q = q_text[:60].encode("ascii", errors="replace").decode("ascii")
        print(f"   [{idx:02d}/20] Task: {task_id[:8]}... | Ans: {safe_ans:<15} | Q: {safe_q}...")
        log_rows.append({"Index": idx, "Task ID": task_id, "Answer": ans, "Question": q_text})

    print(f"\n3. Agent finished all {len(answers_payload)} questions.")

    if dry_run:
        print("\n[DRY RUN MODE] Skipping POST /submit. Inspection successful.")
        return None

    # 4. Submit to official scoring API
    submit_url = f"{DEFAULT_API_URL}/submit"
    submission_data = {
        "username": username.strip(),
        "agent_code": agent_code.strip(),
        "answers": answers_payload
    }

    print(f"\n4. Submitting payload to {submit_url}...")
    submit_resp = requests.post(submit_url, json=submission_data, timeout=60)
    submit_resp.raise_for_status()
    result = submit_resp.json()

    print("\n" + "=" * 60)
    print("OFFICIAL SUBMISSION RESPONSE:")
    print(json.dumps(result, indent=2))
    print("=" * 60)

    score = result.get("score")
    correct_count = result.get("correct_count")
    total = result.get("total_attempted")
    print(f"\nOFFICIAL SCORE: {score}% ({correct_count}/{total} correct)")
    print(f"Message: {result.get('message')}")
    print(f"Timestamp: {result.get('timestamp')}")

    if score is not None and score >= 30.0:
        print("\nQUALIFIES FOR UNIT 4 CERTIFICATE (>= 30%)!")
    else:
        print("\nDid not meet 30% passing score.")

    return result

if __name__ == "__main__":
    is_dry = "--dry-run" in sys.argv
    evaluate_and_submit(dry_run=is_dry)
