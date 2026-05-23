import os
import json
from datetime import datetime
from pathlib import Path
from anthropic import Anthropic

client = Anthropic()

DIGEST_PROMPT = """You are a development metrics monitor creating daily digests.

Analyze the provided metrics and create a helpful, actionable daily digest for the developer.

Include:
1. PR queue status (how many waiting, oldest wait time)
2. Average review times
3. Problematic PRs (rejected multiple times)
4. Spec backlog (drafts, needs-revision)
5. Action items (what needs attention)

Be concise but informative. Use emojis for clarity (🔍, ⚠️, ✅).

Return JSON:
{
  "date": "YYYY-MM-DD",
  "summary": "human-readable digest",
  "metrics": {
    "prs_in_queue": integer,
    "avg_review_time_minutes": float,
    "rejected_prs_over_2_times": ["PR ids"],
    "spec_drafts_pending": integer
  }
}"""


def generate_daily_digest(
    prs_data: dict = None,
    specs_data: dict = None
) -> dict:
    """Generate a daily development digest."""
    
    if prs_data is None:
        prs_data = {}
    if specs_data is None:
        specs_data = {}
    
    prompt = f"""Generate a daily development digest with this data:

Pull Requests:
{json.dumps(prs_data, indent=2)}

Specs:
{json.dumps(specs_data, indent=2)}

Create a summary of:
1. Current PR queue status
2. Which PRs are stuck or problematic
3. Spec status and backlog
4. Key metrics for the developer

Be actionable and highlight what needs attention."""

    full_prompt = DIGEST_PROMPT + "\n\n" + prompt
    
    message = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": full_prompt}
        ]
    )
    
    response_text = message.content[0].text
    
    try:
        json_start = response_text.find('{')
        json_end = response_text.rfind('}') + 1
        if json_start >= 0 and json_end > json_start:
            json_str = response_text[json_start:json_end]
            return json.loads(json_str)
    except json.JSONDecodeError:
        pass
    
    return {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "summary": "Failed to generate digest",
        "metrics": {
            "prs_in_queue": 0,
            "avg_review_time_minutes": 0,
            "rejected_prs_over_2_times": [],
            "spec_drafts_pending": 0
        }
    }


def write_obsidian_note(digest: dict, vault_path: str) -> bool:
    """Write digest to Obsidian vault daily-digests folder."""
    
    date = digest.get("date", datetime.now().strftime("%Y-%m-%d"))
    summary = digest.get("summary", "")
    metrics = digest.get("metrics", {})
    
    note_dir = Path(vault_path) / "sharon" / "daily-digests"
    note_dir.mkdir(parents=True, exist_ok=True)
    
    note_path = note_dir / f"{date}.md"
    
    content = f"""# Daily Digest - {date}

## Summary
{summary}

## Metrics
- PRs in queue: {metrics.get('prs_in_queue', 0)}
- Avg review time: {metrics.get('avg_review_time_minutes', 0):.1f} minutes
- Rejected PRs (2+ times): {len(metrics.get('rejected_prs_over_2_times', []))}
- Spec drafts pending: {metrics.get('spec_drafts_pending', 0)}

---
Generated: {datetime.now().isoformat()}
"""
    
    try:
        note_path.write_text(content)
        return True
    except Exception as e:
        print(f"Error writing Obsidian note: {e}")
        return False


if __name__ == "__main__":
    sample_prs = {
        "total": 5,
        "pending": 3,
        "approved": 2,
        "avg_wait_minutes": 120
    }
    sample_specs = {
        "total": 10,
        "approved": 7,
        "draft": 2,
        "needs_revision": 1
    }
    
    digest = generate_daily_digest(sample_prs, sample_specs)
    print(json.dumps(digest, indent=2))
