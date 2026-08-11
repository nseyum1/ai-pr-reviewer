# AI PR Reviewer

A GitHub Actions workflow that automatically reviews every pull request with
Gemini and posts the feedback as a PR comment.

```
[PR opened/updated] → [GitHub Actions] → [scripts/review_pr.py] → [Gemini API]
                                                                        │
                              [Comment posted on the PR] ◀──────────────┘
```

## How it works

1. `.github/workflows/review.yml` triggers on `pull_request` events.
2. `scripts/review_pr.py` uses `PyGithub` to fetch the PR's changed files
   and their diffs (`file.patch`).
3. The diff is sent to Gemini with a system prompt asking it to flag
   complexity, security, and style issues. If the free tier rate-limits
   the request (HTTP 429), it retries with exponential backoff
   (up to 5 attempts).
4. The response is posted back onto the PR as a comment via
   `pr.create_issue_comment()`.

## Setup

1. Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).
2. In the GitHub repo settings, add it as a secret named `GEMINI_API_KEY`
   (Settings → Secrets and variables → Actions → New repository secret).
   `GITHUB_TOKEN` is provided automatically by Actions — no setup needed.
3. Push this repo to GitHub. Open a PR against it and the workflow will run.

## Local testing

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export GEMINI_API_KEY=your-key
export GITHUB_TOKEN=your-github-pat
export GITHUB_REPOSITORY=your-username/your-repo
export PR_NUMBER=1

python scripts/review_pr.py
```
