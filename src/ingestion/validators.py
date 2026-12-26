"""CSV dataset validation utilities for the Olist source files."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from ingestion.config import get_project_root


@dataclass(frozen=True)
class EntitySpec:
    """Expected metadata for one source CSV entity."""

    name: str
    filename: str
    table: str
    columns: tuple[str, ...]
    primary_key: tuple[str, ...]


@dataclass(frozen=True)
class EntityValidationResult:
    """Validation outcome for a single CSV file."""

    entity: str
    file_path: Path
    exists: bool
    row_count: int
    missing_columns: tuple[str, ...] = ()
    extra_columns: tuple[str, ...] = ()
    error: str | None = None

    @property
    def is_valid(self) -> bool:
        return self.exists and self.error is None and not self.missing_columns and self.row_count > 0


@dataclass(frozen=True)
class DatasetValidationReport:
    """Aggregated validation outcome across all configured entities."""

    data_dir: Path
    results: list[EntityValidationResult] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return bool(self.results) and all(r.is_valid for r in self.results)

    @property
    def total_rows(self) -> int:
        return sum(r.row_count for r in self.results)


def load_dataset_specs(config_path: Path | None = None) -> tuple[str, list[EntitySpec]]:
    """Parse config/dataset.yml into schema name and entity specifications."""
    path = config_path if config_path is not None else get_project_root() / "config" / "dataset.yml"
    raw: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    ds = raw["dataset"]
    schema_name = str(ds["schema_oltp"])

    specs: list[EntitySpec] = []
    for name, cfg in ds["entities"].items():
        specs.append(
            EntitySpec(
                name=name,
                filename=str(cfg["filename"]),
                table=str(cfg["table"]),
                columns=tuple(cfg["columns"]),
                primary_key=tuple(cfg.get("primary_key", [])),
            )
        )
    return schema_name, specs


def validate_entity_csv(spec: EntitySpec, data_dir: Path) -> EntityValidationResult:
    """Validate existence, header columns, and non-empty row count for one CSV."""
    file_path = data_dir / spec.filename
    if not file_path.is_file():
        return EntityValidationResult(
            entity=spec.name,
            file_path=file_path,
            exists=False,
            row_count=0,
            error=f"File not found: {file_path}",
        )

    try:
        with file_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader, None)
            if not header:
                return EntityValidationResult(
                    entity=spec.name,
                    file_path=file_path,
                    exists=True,
                    row_count=0,
                    error="CSV file has no header row.",
                )

            header_set = set(header)
            expected_set = set(spec.columns)
            missing = tuple(c for c in spec.columns if c not in header_set)
            extra = tuple(c for c in header if c not in expected_set)

            row_count = sum(1 for _ in reader)
            error = "CSV file has 0 data rows." if row_count == 0 else None
            return EntityValidationResult(
                entity=spec.name,
                file_path=file_path,
                exists=True,
                row_count=row_count,
                missing_columns=missing,
                extra_columns=extra,
                error=error,
            )
    except (OSError, UnicodeDecodeError, csv.Error) as exc:  # pragma: no cover - defensive I/O guard
        return EntityValidationResult(
            entity=spec.name,
            file_path=file_path,
            exists=True,
            row_count=0,
            error=str(exc),
        )


def validate_dataset(data_dir: Path, config_path: Path | None = None) -> DatasetValidationReport:
    """Validate all configured dataset entities inside data_dir."""
    _, specs = load_dataset_specs(config_path=config_path)
    results = [validate_entity_csv(spec, data_dir) for spec in specs]
    return DatasetValidationReport(data_dir=data_dir, results=results)
