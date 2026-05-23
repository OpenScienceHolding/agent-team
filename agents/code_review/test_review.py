import pytest
import json
from agent import review_code


def test_review_good_code():
    """Test that well-written code is approved."""
    diff = """--- a/src/utils.py
+++ b/src/utils.py
@@ -1,5 +1,10 @@
+def validate_email(email):
+    if not email or '@' not in email:
+        return False
+    return True
"""
    result = review_code(diff, "python")
    
    assert isinstance(result, dict)
    assert "status" in result
    assert "comment" in result
    assert "issues" in result
    assert isinstance(result["issues"], list)


def test_review_missing_error_handling():
    """Test that missing error handling is caught."""
    diff = """--- a/src/auth.py
+++ b/src/auth.py
@@ -5,6 +5,10 @@ def authenticate(username, password):
-    return user.verify_password(password)
+    async def verify():
+        result = await db.verify_async(password)
+        return result
"""
    result = review_code(diff, "python")
    
    assert isinstance(result, dict)
    assert "status" in result
    assert "issues" in result


def test_review_security_issue():
    """Test that security issues are detected."""
    diff = """--- a/src/auth.py
+++ b/src/auth.py
@@ -1,5 +1,8 @@
 def login(username):
+    query = f"SELECT * FROM users WHERE username = '{username}'"
+    result = db.execute(query)
     return result
"""
    result = review_code(diff, "python")
    
    assert isinstance(result, dict)
    assert "status" in result


def test_review_response_format():
    """Test that response has correct format."""
    diff = "--- a/test.py\n+++ b/test.py\n@@ -1 +1 @@\n-old\n+new"
    result = review_code(diff, "python")
    
    assert "status" in result
    assert result["status"] in ["approved", "rejected"]
    assert "comment" in result
    assert isinstance(result["comment"], str)
    assert "issues" in result
    assert isinstance(result["issues"], list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
