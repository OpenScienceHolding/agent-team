import pytest
import json
import tempfile
from pathlib import Path
from agent import generate_daily_digest, write_obsidian_note


def test_generate_digest_empty():
    """Test digest generation with no data."""
    digest = generate_daily_digest()
    
    assert isinstance(digest, dict)
    assert "date" in digest
    assert "summary" in digest
    assert "metrics" in digest
    assert "prs_in_queue" in digest["metrics"]


def test_generate_digest_with_data():
    """Test digest generation with PR and spec data."""
    prs = {
        "total": 5,
        "pending": 3,
        "in_review": 2,
        "avg_wait_hours": 2
    }
    specs = {
        "total": 10,
        "approved": 6,
        "draft": 3,
        "needs_revision": 1
    }
    
    digest = generate_daily_digest(prs, specs)
    
    assert isinstance(digest, dict)
    assert "summary" in digest
    assert digest["summary"] != ""
    assert "metrics" in digest


def test_digest_metrics_structure():
    """Test that digest metrics have required fields."""
    digest = generate_daily_digest()
    metrics = digest.get("metrics", {})
    
    assert "prs_in_queue" in metrics
    assert "avg_review_time_minutes" in metrics
    assert "rejected_prs_over_2_times" in metrics
    assert "spec_drafts_pending" in metrics
    assert isinstance(metrics["rejected_prs_over_2_times"], list)


def test_write_obsidian_note():
    """Test writing digest to Obsidian vault."""
    with tempfile.TemporaryDirectory() as tmpdir:
        vault_path = tmpdir
        
        digest = {
            "date": "2026-05-23",
            "summary": "Test digest",
            "metrics": {
                "prs_in_queue": 3,
                "avg_review_time_minutes": 45,
                "rejected_prs_over_2_times": ["PR#10"],
                "spec_drafts_pending": 2
            }
        }
        
        result = write_obsidian_note(digest, vault_path)
        
        assert result is True
        
        note_path = Path(vault_path) / "sharon" / "daily-digests" / "2026-05-23.md"
        assert note_path.exists()
        
        content = note_path.read_text()
        assert "Daily Digest" in content
        assert "2026-05-23" in content
        assert "Test digest" in content


def test_obsidian_note_content():
    """Test that Obsidian note has correct content structure."""
    with tempfile.TemporaryDirectory() as tmpdir:
        digest = {
            "date": "2026-05-23",
            "summary": "Sample digest",
            "metrics": {
                "prs_in_queue": 2,
                "avg_review_time_minutes": 30,
                "rejected_prs_over_2_times": [],
                "spec_drafts_pending": 1
            }
        }
        
        write_obsidian_note(digest, tmpdir)
        
        note_path = Path(tmpdir) / "sharon" / "daily-digests" / "2026-05-23.md"
        content = note_path.read_text()
        
        assert "PRs in queue: 2" in content
        assert "Spec drafts pending: 1" in content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
