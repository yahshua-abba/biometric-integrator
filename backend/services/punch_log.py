"""
One readable log line per punch, so the system log can be checked by eye or by search.

Example lines:
    PULLED             | 25060380 | Juan Dela Cruz | 2026-12-01 12:48:00 | IN  | Break In (3) | device: K40 Main
    SENT OK            | 25060380 | Juan Dela Cruz | 2026-12-01 12:48:00 | IN  | Break In (3) | sent: {...}
    REJECTED           | 25060380 | Juan Dela Cruz | 2026-12-01 12:48:00 | OUT | Break Out (2) | payroll said: "..." (code 2) | sent: {...}

Search the log for an employee code to see every pull and push of that employee's punches.

These lines go to the normal system log AND to their own daily file, YYYYMMDD-punches.log,
in the same folder, which holds nothing else (see setup_punch_log_file).
"""
import json
import logging
import os
from datetime import datetime

PUNCH_LOGGER_NAME = 'punches'
punch_logger = logging.getLogger(PUNCH_LOGGER_NAME)


def log_punch(text, level=logging.INFO):
    """Write one punch line (to the system log and the punches-only file)."""
    punch_logger.log(level, text)


def setup_punch_log_file(log_dir, day=None):
    """Also write punch lines to <log_dir>/YYYYMMDD-punches.log. Returns the file path."""
    path = os.path.join(log_dir, (day or datetime.now()).strftime('%Y%m%d') + '-punches.log')
    for h in punch_logger.handlers:
        if isinstance(h, logging.FileHandler) and os.path.abspath(h.baseFilename) == os.path.abspath(path):
            return path
    handler = logging.FileHandler(path, encoding='utf-8')
    handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    punch_logger.addHandler(handler)
    punch_logger.setLevel(logging.INFO)
    return path

# ZKTeco punch states
PUNCH_STATE_LABELS = {
    0: 'Time In',
    1: 'Time Out',
    2: 'Break Out',
    3: 'Break In',
    4: 'OT In',
    5: 'OT Out',
}


def punch_label(punch_state):
    """'Break In (3)', 'Unknown (255)', or 'type not recorded' for older punches."""
    if punch_state is None:
        return 'type not recorded'
    return f"{PUNCH_STATE_LABELS.get(punch_state, 'Unknown')} ({punch_state})"


def describe_punch(employee_code, employee_name, date, time, log_type, punch_state):
    """'25060380 | Juan Dela Cruz | 2026-12-01 12:48:00 | IN  | Break In (3)'"""
    return " | ".join([
        str(employee_code or '?'),
        str(employee_name or 'Unknown'),
        f"{date} {time}",
        f"{(log_type or '?').upper():<3}",
        punch_label(punch_state),
    ])


def describe_timesheet(row):
    """describe_punch for a timesheet row (dict with employee_code, employee_name, date, time, ...)."""
    return describe_punch(row.get('employee_code'), row.get('employee_name'), row.get('date'),
                          row.get('time'), row.get('log_type'), row.get('punch_state'))


def line(action, punch_text, *details):
    """'ACTION             | <punch> | detail | detail'"""
    return " | ".join([f"{action:<18}", punch_text, *[d for d in details if d]])


def sent_json(log_entry):
    """The record exactly as sent to payroll, on one line."""
    return "sent: " + json.dumps(log_entry, separators=(', ', ': '), default=str)


def _pulled_fields(raw_line):
    """Split a punches-file line into fields if it is a PULLED line, else None.

    '2026-12-11 15:36:31,068 - INFO - PULLED             | 3 | test employee | 2026-12-11 15:41:50 | IN  | ...'
    """
    marker = ' - PULLED '
    i = raw_line.find(marker)
    if i < 0:
        return None
    fields = [f.strip() for f in raw_line[i + 3:].split(' | ')]
    if len(fields) < 4 or len(fields[3]) < 19:
        return None
    return fields


def read_pulled_lines(log_dir, date_from, date_to):
    """PULLED lines (device -> system) from all *-punches.log files in log_dir, whose
    PUNCH date is within date_from..date_to (YYYY-MM-DD, inclusive). Sorted by punch time;
    a punch logged more than once (same employee, time and device) is listed once."""
    if not log_dir or not os.path.isdir(log_dir):
        return []
    found = {}
    for name in sorted(os.listdir(log_dir)):
        if not name.endswith('-punches.log'):
            continue
        with open(os.path.join(log_dir, name), encoding='utf-8', errors='replace') as f:
            for raw in f:
                raw = raw.rstrip('\n')
                fields = _pulled_fields(raw)
                if not fields:
                    continue
                punch_date = fields[3][:10]
                if date_from <= punch_date <= date_to:
                    key = (fields[1], fields[3], fields[-1])
                    found.setdefault(key, (fields[3], raw))
    return [raw for _, raw in sorted(found.values())]
