import pytest

from app.ml.quality_checker import QualityChecker


def test_quality_checker_missing_file(tmp_path):
    checker = QualityChecker()
    is_good, tips, score = checker.check(str(tmp_path / "nonexistent.jpg"))
    assert not is_good
    assert score == 0.0
