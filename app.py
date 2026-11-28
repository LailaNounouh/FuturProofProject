import os
import sys
import gradio as gr
import requests
import inspect
import pandas as pd
from agent import GAIAAgent

# Ensure stdout and stderr handle unicode safely
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# --- Constants ---
DEFAULT_API_URL = "https://agents-course-unit4-scoring.hf.space"
DEFAULT_USERNAME = "vlivlk18"
DEFAULT_AGENT_CODE = "https://huggingface.co/spaces/vlivlk18/unit4-final-assignment/tree/main"

def run_and_submit_all(
    custom_username: str,
    custom_agent_code: str,
    profile: gr.OAuthProfile | None = None
):
    """
    Fetches all questions, runs the GAIAAgent on them, submits all answers,
    and displays the results. Supports both local execution and HF Spaces OAuth.
    """
    # 1. Determine Username
    if profile and profile.username:
        username = f"{profile.username}"
        print(f"User logged in via HF OAuth: {username}")
    elif custom_username and custom_username.strip():
        username = custom_username.strip()
        print(f"Using configured username: {username}")
    else:
        username = os.getenv("HF_USERNAME", DEFAULT_USERNAME).strip()
        print(f"Defaulting to username: {username}")

    # 2. Determine Agent Code URL
    space_id = os.getenv("SPACE_ID")
    if space_id:
        agent_code = f"https://huggingface.co/spaces/{space_id}/tree/main"
    elif custom_agent_code and custom_agent_code.strip():
        agent_code = custom_agent_code.strip()
    else:
        agent_code = DEFAULT_AGENT_CODE
    print(f"Agent code URL: {agent_code}")

    api_url = DEFAULT_API_URL
    questions_url = f"{api_url}/questions"
    submit_url = f"{api_url}/submit"

    # 3. Instantiate Agent
    try:
        agent = GAIAAgent()
    except Exception as e:
        print(f"Error instantiating agent: {e}")
        return f"Error initializing agent: {e}", None

    # 4. Fetch Questions
    print(f"Fetching questions from: {questions_url}")
    try:
        response = requests.get(questions_url, timeout=20)
        response.raise_for_status()
        questions_data = response.json()
        if not questions_data:
            print("Fetched questions list is empty.")
            return "Fetched questions list is empty or invalid format.", None
        print(f"Fetched {len(questions_data)} questions.")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching questions: {e}")
        return f"Error fetching questions: {e}", None
    except requests.exceptions.JSONDecodeError as e:
        print(f"Error decoding JSON response from questions endpoint: {e}")
        return f"Error decoding server response for questions: {e}", None
    except Exception as e:
        print(f"An unexpected error occurred fetching questions: {e}")
        return f"An unexpected error occurred fetching questions: {e}", None

    # 5. Run Agent on all Questions
    results_log = []
    answers_payload = []
    print(f"Running agent on {len(questions_data)} questions...")
    for item in questions_data:
        task_id = item.get("task_id")
        question_text = item.get("question")
        if not task_id or question_text is None:
            print(f"Skipping item with missing task_id or question: {item}")
            continue
        try:
            submitted_answer = agent(question_text, task_id=task_id)
            answers_payload.append({"task_id": task_id, "submitted_answer": submitted_answer})
            results_log.append({"Task ID": task_id, "Question": question_text, "Submitted Answer": submitted_answer})
        except Exception as e:
            print(f"Error running agent on task {task_id}: {e}")
            results_log.append({"Task ID": task_id, "Question": question_text, "Submitted Answer": f"AGENT ERROR: {e}"})

    if not answers_payload:
        print("Agent did not produce any answers to submit.")
        return "Agent did not produce any answers to submit.", pd.DataFrame(results_log)

    # 6. Prepare Submission
    submission_data = {
        "username": username.strip(),
        "agent_code": agent_code.strip(),
        "answers": answers_payload
    }
    status_update = f"Agent finished. Submitting {len(answers_payload)} answers for user '{username}'..."
    print(status_update)

    # 7. Submit to Scoring API
    print(f"Submitting {len(answers_payload)} answers to: {submit_url}")
    try:
        response = requests.post(submit_url, json=submission_data, timeout=60)
        response.raise_for_status()
        result_data = response.json()
        final_status = (
            f"Submission Successful!\n"
            f"User: {result_data.get('username')}\n"
            f"Overall Score: {result_data.get('score', 'N/A')}%\n"
            f"Score Summary: {result_data.get('correct_count', '?')}/{result_data.get('total_attempted', '?')} correct\n"
            f"Timestamp: {result_data.get('timestamp', 'N/A')}\n"
            f"Message: {result_data.get('message', 'No message received.')}"
        )
        print("Submission successful.")
        print(final_status)
        results_df = pd.DataFrame(results_log)
        return final_status, results_df
    except requests.exceptions.HTTPError as e:
        error_detail = f"Server responded with status {e.response.status_code}."
        try:
            error_json = e.response.json()
            error_detail += f" Detail: {error_json.get('detail', e.response.text)}"
        except requests.exceptions.JSONDecodeError:
            error_detail += f" Response: {e.response.text[:500]}"
        status_message = f"Submission Failed: {error_detail}"
        print(status_message)
        results_df = pd.DataFrame(results_log)
        return status_message, results_df
    except requests.exceptions.Timeout:
        status_message = "Submission Failed: The request timed out."
        print(status_message)
        results_df = pd.DataFrame(results_log)
        return status_message, results_df
    except requests.exceptions.RequestException as e:
        status_message = f"Submission Failed: Network error - {e}"
        print(status_message)
        results_df = pd.DataFrame(results_log)
        return status_message, results_df
    except Exception as e:
        status_message = f"An unexpected error occurred during submission: {e}"
        print(status_message)
        results_df = pd.DataFrame(results_log)
        return status_message, results_df

# Check environment for OAuth availability
is_in_space = bool(os.getenv("SPACE_ID") or os.getenv("SPACE_HOST"))
token_file = os.path.expanduser("~/.cache/huggingface/token")
has_hf_token = bool(os.getenv("HF_TOKEN") or (os.path.exists(token_file) and os.path.getsize(token_file) > 0))

# --- Build Gradio Interface ---
with gr.Blocks(title="GAIA Agent Evaluation Runner") as demo:
    gr.Markdown("# 🕵🏻‍♂️ GAIA Agent Evaluation & Submission Runner")
    gr.Markdown(
        """
        **Hugging Face Agents Course – Unit 4 Final Assignment**
        
        This application runs the **GAIAAgent** on the 20 filtered Level 1 GAIA validation questions 
        and submits the formatted answers directly to the official scoring API.
        """
    )

    with gr.Row():
        username_input = gr.Textbox(
            label="Hugging Face Username",
            value=DEFAULT_USERNAME,
            placeholder="Enter your Hugging Face username (e.g. vlivlk18)"
        )
        agent_code_input = gr.Textbox(
            label="Agent Code Repository URL (ending in /tree/main)",
            value=DEFAULT_AGENT_CODE,
            placeholder="https://huggingface.co/spaces/vlivlk18/unit4-final-assignment/tree/main"
        )

    with gr.Row():
        if is_in_space or has_hf_token:
            gr.LoginButton()
        run_button = gr.Button("🚀 Run Evaluation & Submit All Answers", variant="primary")

    status_output = gr.Textbox(label="Run Status / Official Submission Result", lines=6, interactive=False)
    results_table = gr.DataFrame(label="Questions and Agent Answers", wrap=True)

    run_button.click(
        fn=run_and_submit_all,
        inputs=[username_input, agent_code_input],
        outputs=[status_output, results_table]
    )

if __name__ == "__main__":
    print("\n" + "-"*30 + " App Starting " + "-"*30)
    space_host_startup = os.getenv("SPACE_HOST")
    space_id_startup = os.getenv("SPACE_ID")

    if space_host_startup:
        print(f"✅ SPACE_HOST found: {space_host_startup}")
        print(f"   Runtime URL should be: https://{space_host_startup}.hf.space")
    else:
        print("ℹ️  SPACE_HOST environment variable not found (running locally).")

    if space_id_startup:
        print(f"✅ SPACE_ID found: {space_id_startup}")
        print(f"   Repo Tree URL: https://huggingface.co/spaces/{space_id_startup}/tree/main")
    else:
        print(f"ℹ️  Default Agent Code URL: {DEFAULT_AGENT_CODE}")

    print("-"*(60 + len(" App Starting ")) + "\n")
    print("Launching Gradio Interface for GAIA Agent Evaluation...")
    demo.launch(debug=True, share=False)
