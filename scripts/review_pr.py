import os
import time

import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted
from github import Github

SYSTEM_PROMPT = """You are a Senior Software Engineer performing a code review.
Review the following pull request diff for:
- Big-O time complexity bottlenecks
- Security vulnerabilities
- Style and readability issues

For each issue, cite the file and give a specific, actionable suggestion.
If the diff looks clean, say so briefly. Format the review as markdown.
"""

MAX_DIFF_CHARS = 40_000
MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
MAX_RETRIES = 5
BASE_DELAY_SECONDS = 5


def get_pr_diff(repo, pr_number):
    pr = repo.get_pull(pr_number)
    diff_parts = []
    for file in pr.get_files():
        if file.patch is None:
            continue
        diff_parts.append(f"--- {file.filename} ---\n{file.patch}")
    return pr, "\n\n".join(diff_parts)[:MAX_DIFF_CHARS]


def review_diff(diff_text):
    model = genai.GenerativeModel(MODEL_NAME)
    prompt = f"{SYSTEM_PROMPT}\n\nDiff:\n{diff_text}"

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = model.generate_content(prompt)
            return response.text
        except ResourceExhausted:
            if attempt == MAX_RETRIES:
                raise
            delay = BASE_DELAY_SECONDS * (2 ** (attempt - 1))
            print(f"Rate limited (429), retrying in {delay}s "
                  f"(attempt {attempt}/{MAX_RETRIES})...")
            time.sleep(delay)


def main():
    github_token = os.environ["GITHUB_TOKEN"]
    gemini_api_key = os.environ["GEMINI_API_KEY"]
    repo_name = os.environ["GITHUB_REPOSITORY"]
    pr_number = int(os.environ["PR_NUMBER"])

    genai.configure(api_key=gemini_api_key)

    gh = Github(github_token)
    repo = gh.get_repo(repo_name)

    pr, diff = get_pr_diff(repo, pr_number)
    if not diff.strip():
        print("No reviewable diff content found; skipping.")
        return

    review = review_diff(diff)
    pr.create_issue_comment(f"## \U0001f916 AI Code Review\n\n{review}")
    print("Posted review comment.")


if __name__ == "__main__":
    main()
