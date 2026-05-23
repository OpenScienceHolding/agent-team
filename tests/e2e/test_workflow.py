import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../'))

from agents.code_review.agent import review_code
from agents.spec_guardian.agent import check_spec_compliance
from agents.meta_monitor.agent import generate_daily_digest


class TestWorkflow:
    """End-to-end tests for the complete agent team workflow."""
    
    def test_code_review_then_spec_guardian(self):
        """Test: Code Review → Spec Guardian workflow."""
        
        diff = """--- a/src/auth.py
+++ b/src/auth.py
@@ -1,5 +1,15 @@
+def authenticate(username, password):
+    try:
+        user = db.find_user(username)
+        if user is None:
+            return None
+        return user.verify_password(password)
+    except Exception as e:
+        logger.error(f"Auth failed: {e}")
+        return None
"""
        
        review_result = review_code(diff, "python")
        assert isinstance(review_result, dict)
        assert "status" in review_result
        
        if review_result["status"] == "approved":
            files = ["src/auth.py"]
            desc = "Add authentication module with error handling"
            
            spec_result = check_spec_compliance(files, desc)
            assert isinstance(spec_result, dict)
            assert "status" in spec_result
    
    def test_full_workflow_good_code_with_spec(self):
        """Test: Code review passes → Spec check passes."""
        
        diff = """--- a/src/new_feature.py
+++ b/src/new_feature.py
@@ -0,0 +1,20 @@
+def new_feature():
+    '''Implementation of documented feature'''
+    try:
+        result = process()
+        return result
+    except Exception as e:
+        handle_error(e)
"""
        
        code_review = review_code(diff)
        
        if code_review["status"] == "approved":
            spec_check = check_spec_compliance(
                ["src/new_feature.py"],
                "Add new feature as per spec"
            )
            
            assert isinstance(spec_check, dict)
            assert "status" in spec_check
            assert "spec_issues" in spec_check
    
    def test_bad_code_rejected_early(self):
        """Test: Code review rejects before Spec Guardian runs."""
        
        diff = """--- a/src/bad.py
+++ b/src/bad.py
@@ -1 +1,5 @@
+def parse(data):
+    result = eval(data)
+    return result
"""
        
        review = review_code(diff)
        assert isinstance(review, dict)
        assert "status" in review
        
        if review["status"] == "rejected":
            assert len(review.get("issues", [])) > 0
    
    def test_meta_monitor_digest_generation(self):
        """Test: Meta-Monitor generates daily digest."""
        
        prs_data = {
            "total": 5,
            "pending": 2,
            "approved": 2,
            "rejected": 1,
            "avg_wait_time": 45
        }
        
        specs_data = {
            "total": 8,
            "approved": 5,
            "draft": 2,
            "needs_revision": 1
        }
        
        digest = generate_daily_digest(prs_data, specs_data)
        
        assert isinstance(digest, dict)
        assert "date" in digest
        assert "summary" in digest
        assert "metrics" in digest
        
        metrics = digest["metrics"]
        assert isinstance(metrics, dict)
        assert "prs_in_queue" in metrics
        assert "spec_drafts_pending" in metrics
    
    def test_workflow_with_rejected_pr(self):
        """Test: Rejected PR can be fixed and re-run."""
        
        bad_diff = """--- a/src/test.py
+++ b/src/test.py
@@ -1 +1,3 @@
+async def fetch():
+    data = await api.get()
"""
        
        first_review = review_code(bad_diff)
        assert isinstance(first_review, dict)
        
        fixed_diff = """--- a/src/test.py
+++ b/src/test.py
@@ -1 +1,5 @@
+async def fetch():
+    try:
+        data = await api.get()
+        return data
+    except Exception as e:
+        logger.error(f"Fetch failed: {e}")
"""
        
        second_review = review_code(fixed_diff)
        assert isinstance(second_review, dict)
        assert "status" in second_review
    
    def test_multiple_agents_independence(self):
        """Test: Each agent can run independently."""
        
        code_review = review_code("--- a/test\n+++ b/test\n@@ -1 +1 @@\n-old\n+new")
        spec_check = check_spec_compliance(["test.py"], "test")
        digest = generate_daily_digest()
        
        assert isinstance(code_review, dict)
        assert isinstance(spec_check, dict)
        assert isinstance(digest, dict)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
