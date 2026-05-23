import os
import json
import subprocess
from anthropic import Anthropic
from typing import Optional, List
from pathlib import Path

client = Anthropic()

SPEC_CHECK_PROMPT = """You are a Spec Guardian ensuring Spec-Driven Development (SDD) compliance.

Your task is to verify that code changes have corresponding approved specifications.

Rules:
1. If code creates NEW files (not bug fixes) → must have an approved spec in specs/
2. If code modifies existing files → check if it's a bug fix or new feature
3. Spec status must be "approved" (not draft or needs-revision)
4. Spec should describe what was implemented

Return JSON response:
{
  "status": "approved" or "rejected",
  "comment": "human-readable feedback",
  "spec_issues": ["issue1", "issue2"]  # empty if approved
}"""


def get_specs_from_repo(specs_repo_path: str = None) -> dict:
    """Get all specs and their statuses from specs-pipeline repo."""
    if specs_repo_path is None:
        specs_repo_path = os.path.expanduser(
            "~/Agentic Consulting/specs"
        )
    
    specs = {}
    
    if not os.path.exists(specs_repo_path):
        return specs
    
    for spec_dir in Path(specs_repo_path).iterdir():
        if spec_dir.is_dir() and not spec_dir.name.startswith('.'):
            readme_path = spec_dir / "README.md"
            if readme_path.exists():
                content = readme_path.read_text()
                status = extract_status_from_spec(content)
                specs[spec_dir.name] = {
                    "path": str(spec_dir),
                    "status": status,
                    "content_preview": content[:500]
                }
    
    return specs


def extract_status_from_spec(content: str) -> str:
    """Extract status from spec README."""
    lines = content.split('\n')
    for line in lines[:20]:
        if 'Status:' in line:
            return line.split('Status:')[1].strip()
    return "unknown"


def check_spec_compliance(
    changed_files: List[str],
    pr_description: str = "",
    specs_repo_path: str = None
) -> dict:
    """Check if code changes are covered by approved specs."""
    
    specs = get_specs_from_repo(specs_repo_path)
    
    prompt = f"""Review these code changes for SDD compliance:

Changed files:
{json.dumps(changed_files, indent=2)}

PR Description:
{pr_description if pr_description else "(no description)"}

Available specs:
{json.dumps(specs, indent=2)}

Determine if these changes:
1. Are new features (need approved spec) or bug fixes (may not need spec)
2. Have matching specs
3. Specs are in approved status

Return JSON with status and issues."""

    full_prompt = SPEC_CHECK_PROMPT + "\n\n" + prompt
    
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
        "status": "rejected",
        "comment": "Failed to parse spec check response",
        "spec_issues": ["Internal error: response parsing failed"]
    }


if __name__ == "__main__":
    sample_files = ["src/auth.py", "src/utils.py"]
    sample_description = "Add authentication module with password verification"
    
    result = check_spec_compliance(
        sample_files,
        sample_description
    )
    print(json.dumps(result, indent=2))
