"""End-to-end integration test for the single-command pipeline runner."""

from __future__ import annotations

import json
from pathlib import Path

from scripts.run_pipeline import run_pipeline


def test_end_to_end_pipeline_csv_mode(tmp_path: Path) -> None:
    duckdb_path = tmp_path / "e2e.duckdb"
    reports_dir = tmp_path / "reports"
    dash_json = tmp_path / "dashboard_data.json"

    exit_code = run_pipeline(
        source="csv",
        use_samples=True,
        duckdb_path=duckdb_path,
        reports_dir=reports_dir,
        dashboard_json=dash_json,
    )
    assert exit_code == 0
    assert duckdb_path.is_file()
    assert dash_json.is_file()

    report_json = reports_dir / "pipeline_quality_report.json"
    report_md = reports_dir / "pipeline_quality_report.md"
    assert report_json.is_file()
    assert report_md.is_file()

    data = json.loads(report_json.read_text(encoding="utf-8"))
    assert data["status"] == "PASSED"
    assert data["dbt_tests"]["passed"] == 89
    assert data["dbt_tests"]["failed"] == 0
    assert all(data["reconciliation"].values())
