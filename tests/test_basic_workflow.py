"""Minimal checks for the project scaffold."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_required_project_files_exist():
    """Confirm that the essential scaffold files are present before implementation."""
    required_files = [
        "README.md",
        "environment.yml",
        "docs/methodology.md",
        "scripts/01_prepare_study_area.py",
        "scripts/06_create_maps_and_figures.py",
    ]
    for relative_path in required_files:
        assert (PROJECT_ROOT / relative_path).is_file()
