import os
import json
from anthropic import Anthropic
from typing import Optional

client = Anthropic()

REVIEW_PROMPT = """You are an expert code reviewer focused on code quality and best practices.

Your task is to review the provided code diff and identify issues in these categories:
1. Syntax errors and obvious bugs
2. Style consistency and best practices
3. Error handling (missing try-catch, unhandled promises, etc.)
4. Security issues (injection, auth bypass, XSS, etc.)
5. Performance concerns
6. Resource management (unclosed connections, memory leaks)

IMPORTANT: Only flag CLEAR issues that would cause problems. Don't flag stylistic preferences.

The approval rules:
- Missing error handling in async/try-catch contexts
- Null pointer / undefined reference risks
- Security issues (injection, auth bypass, XSS patterns)
- Obvious logic errors (unreachable code, infinite loops)
- Resource leaks (unclosed connections, memory)

Return JSON response with this structure:
{
  "status": "approved" or "rejected",
  "comment": "human-readable summary",
  "issues": ["issue1", "issue2"]  # empty if approved
}

Be constructive and specific in your feedback."""


def review_code(diff: str, language: str = "python") -> dict:
    """Review a code diff and return approval status with issues."""
    
    prompt = f"""Review this {language} code diff:

```diff
{diff}
```

Provide your review as JSON."""

    full_prompt = REVIEW_PROMPT + "\n\n" + prompt
    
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
        "comment": "Failed to parse review response",
        "issues": ["Internal error: response parsing failed"]
    }


if __name__ == "__main__":
    sample_diff = """--- a/src/auth.py
+++ b/src/auth.py
@@ -10,6 +10,10 @@ def authenticate(username, password):
     user = db.find_user(username)
+    if user is None:
+        return None
     return user.verify_password(password)
"""
    
    result = review_code(sample_diff, "python")
    print(json.dumps(result, indent=2))
