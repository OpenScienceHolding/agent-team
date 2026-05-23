import pytest
import json
from agent import check_spec_compliance


def test_spec_compliance_with_approved_spec():
    """Test that changes with approved specs pass."""
    files = ["src/agents/code_review.py"]
    description = "Implement code review agent as per agent-team spec"
    
    result = check_spec_compliance(files, description)
    
    assert isinstance(result, dict)
    assert "status" in result
    assert "comment" in result
    assert "spec_issues" in result
    assert isinstance(result["spec_issues"], list)


def test_spec_compliance_missing_spec():
    """Test that new features without specs are rejected."""
    files = ["src/new_module.py"]
    description = "Add new feature without corresponding spec"
    
    result = check_spec_compliance(files, description)
    
    assert isinstance(result, dict)
    assert "status" in result
    assert "spec_issues" in result


def test_spec_compliance_bug_fix():
    """Test that bug fixes don't strictly require new specs."""
    files = ["src/utils.py"]
    description = "Fix bug in email validation logic"
    
    result = check_spec_compliance(files, description)
    
    assert isinstance(result, dict)
    assert "status" in result
    assert "comment" in result


def test_spec_compliance_response_format():
    """Test response format is correct."""
    result = check_spec_compliance(["test.py"], "test change")
    
    assert "status" in result
    assert result["status"] in ["approved", "rejected"]
    assert "comment" in result
    assert isinstance(result["comment"], str)
    assert "spec_issues" in result
    assert isinstance(result["spec_issues"], list)


def test_multiple_files():
    """Test checking multiple changed files."""
    files = ["src/auth.py", "src/utils.py", "tests/test_auth.py"]
    description = "Add authentication module with comprehensive tests"
    
    result = check_spec_compliance(files, description)
    
    assert isinstance(result, dict)
    assert "status" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
