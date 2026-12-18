# logbook.py  (version 2.0.0)
# Project run logbook for all QDP pipeline scripts.
# Convention: when a script using the project directory for its
# configuration completes correctly, it appends one entry to
# <project_dir>/logbook/run_logbook.csv with the columns
# script_name, date_time_stamp, specific_config_file_name, run_id.
# The logbook is created with a header on first use; entries are only
# appended on successful completion (failed runs are not logged).
#
# v2.0.0 (2026-11-25, D-2026-11-25-05, Gideon Kruseman GO):
#   - New column run_id, appended after specific_config_file_name.
#     run_id resolution order: explicit run_id argument > environment
#     variable QDP_RUN_ID (the channel used by the pipeline
#     orchestrator and arm runners) > empty string (legacy rows,
#     e.g. manual runs and rows written before v2).
#   - One-time schema migration: on the first v2 write into a project
#     with an existing v1 (3-column) logbook, the original file is
#     archived byte-identical as run_logbook_pre_v2_<timestamp>.csv
#     next to it, and run_logbook.csv is rewritten with the same rows
#     padded with an empty run_id. Recorded values are never altered;
#     the archive keeps the migration tamper-evident.
#   - Tolerant appends: some legacy scripts write logbook rows with
#     their own inline 3-column code. Before each append, rows shorter
#     than the v2 schema are padded with an empty run_id so the file
#     stays rectangular; values are never altered.
#   - Fail-loud guard: an unrecognised header raises ValueError
#     rather than corrupting an unknown schema.
# Pre-v2 original preserved as Backup/logbook_v1_0_0_original.py.
import csv
import os
from datetime import datetime
from pathlib import Path

LOGBOOK_SUBDIR = 'logbook'
LOGBOOK_FILE_NAME = 'run_logbook.csv'
LOGBOOK_FIELDS_V1 = ['script_name', 'date_time_stamp', 'specific_config_file_name']
LOGBOOK_FIELDS = LOGBOOK_FIELDS_V1 + ['run_id']

_RUN_ID_ENV_VAR = 'QDP_RUN_ID'


def _read_rows(logbook_path):
    """Read all rows of the logbook as a list of lists."""
    with open(logbook_path, newline='', encoding='utf-8-sig') as logfile:
        return [row for row in csv.reader(logfile) if row]


def _write_rows(logbook_path, rows):
    """Write rows to the logbook (newline-safe, overwrites the file)."""
    with open(logbook_path, 'w', newline='', encoding='utf-8') as logfile:
        writer = csv.writer(logfile)
        writer.writerows(rows)


def _migrate_v1_schema(logbook_path, rows):
    """
    One-time migration of a v1 (3-column) logbook to the v2 schema.
    Archives the original file byte-identical and rewrites the logbook
    with the same rows padded with an empty run_id. Returns the archive
    path so callers can log it.
    """
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    archive_path = logbook_path.with_name(
        logbook_path.stem + '_pre_v2_' + stamp + '.csv')
    logbook_path.replace(archive_path)
    migrated = [LOGBOOK_FIELDS]
    for row in rows[1:]:
        migrated.append(list(row) + [''] * (len(LOGBOOK_FIELDS) - len(row)))
    _write_rows(logbook_path, migrated)
    return archive_path


def _pad_short_rows(rows):
    """
    Return rows padded (never truncated) to the v2 schema width, so rows
    appended by legacy inline 3-column writers keep the file rectangular.
    Returns (padded_rows, changed_flag).
    """
    padded = []
    changed = False
    for row in rows:
        if len(row) < len(LOGBOOK_FIELDS):
            padded.append(list(row) + [''] * (len(LOGBOOK_FIELDS) - len(row)))
            changed = True
        else:
            padded.append(row)
    return padded, changed


def log_run_completion(project_dir, script_name, specific_config_file,
                       run_id=None):
    """
    Append a run entry to the project logbook upon successful completion.
    Args:
        project_dir (str/Path): project directory.
        script_name (str): script file name, e.g. 'my_script.py'.
        specific_config_file (str/Path): specific config file used for the
            run; only the file name is stored.
        run_id (str, optional): run identifier, e.g. the pipeline run id
            or experiment id. When None, falls back to the QDP_RUN_ID
            environment variable (set by the orchestrator / arm runners);
            when that is unset too, an empty string is recorded (legacy
            behaviour, backward compatible).
    """
    if run_id is None:
        run_id = os.environ.get(_RUN_ID_ENV_VAR, '')
    logbook_dir = Path(project_dir) / LOGBOOK_SUBDIR
    logbook_dir.mkdir(parents=True, exist_ok=True)
    logbook_path = logbook_dir / LOGBOOK_FILE_NAME
    if logbook_path.is_file():
        rows = _read_rows(logbook_path)
        header = [field.strip() for field in rows[0]] if rows else []
        if header == LOGBOOK_FIELDS_V1:
            archive_path = _migrate_v1_schema(logbook_path, rows)
            print(f"logbook: migrated v1 schema to v2 (archive: "
                  f"{archive_path.name})")
        elif header != LOGBOOK_FIELDS:
            raise ValueError(
                f"logbook: unrecognised header in {logbook_path}: "
                f"{header}. Expected {LOGBOOK_FIELDS_V1} (v1) or "
                f"{LOGBOOK_FIELDS} (v2). Refusing to corrupt an "
                f"unknown schema.")
        else:
            rows, changed = _pad_short_rows(rows)
            if changed:
                _write_rows(logbook_path, rows)
    else:
        _write_rows(logbook_path, [LOGBOOK_FIELDS])
    with open(logbook_path, 'a', newline='', encoding='utf-8') as logfile:
        writer = csv.writer(logfile)
        writer.writerow([
            script_name,
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            Path(specific_config_file).name,
            run_id,
        ])
