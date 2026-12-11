"""The punches-only log file holds punch lines and nothing else."""
import logging
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.punch_log import PUNCH_LOGGER_NAME, describe_punch, line, log_punch, setup_punch_log_file


def test_punch_file_has_only_punch_lines(tmp_path):
    path = setup_punch_log_file(str(tmp_path), day=datetime(2026, 12, 11))
    try:
        assert os.path.basename(path) == '20261211-punches.log'
        logging.getLogger('services.pull_service').info('Connecting to ZKTeco device')
        log_punch(line('PULLED', describe_punch('3', 'test employee', '2026-12-11', '15:41:50', 'in', 3),
                       'device: test device'))
        for h in logging.getLogger(PUNCH_LOGGER_NAME).handlers:
            h.flush()
        text = open(path, encoding='utf-8').read()
        assert 'PULLED             | 3 | test employee | 2026-12-11 15:41:50 | IN  | Break In (3)' in text
        assert 'Connecting' not in text
        assert len(text.strip().splitlines()) == 1
    finally:
        punch_logger = logging.getLogger(PUNCH_LOGGER_NAME)
        for h in list(punch_logger.handlers):
            h.close()
            punch_logger.removeHandler(h)


def test_setup_twice_adds_one_handler(tmp_path):
    punch_logger = logging.getLogger(PUNCH_LOGGER_NAME)
    try:
        setup_punch_log_file(str(tmp_path))
        setup_punch_log_file(str(tmp_path))
        assert len(punch_logger.handlers) == 1
    finally:
        for h in list(punch_logger.handlers):
            h.close()
            punch_logger.removeHandler(h)


def _write(path, lines):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


def test_read_pulled_lines_filters_by_punch_date_and_type(tmp_path):
    from services.punch_log import read_pulled_lines
    _write(tmp_path / '20261211-punches.log', [
        '2026-12-11 15:36:31,068 - INFO - PULLED             | 3 | test employee | 2026-12-11 15:41:50 | IN  | Break In (3) | device: test device',
        '2026-12-11 15:36:31,069 - INFO - PULLED             | 3 | test employee | 2026-12-01 12:48:00 | OUT | Break Out (2) | device: test device',
        '2026-12-11 15:40:00,000 - INFO - SENT OK            | 3 | test employee | 2026-12-11 15:41:50 | IN  | Break In (3) | sent: {}',
    ])
    _write(tmp_path / '20261212-punches.log', [  # same punch logged again after re-pull
        '2026-12-12 08:00:00,000 - INFO - PULLED             | 3 | test employee | 2026-12-11 15:41:50 | IN  | Break In (3) | device: test device',
    ])
    _write(tmp_path / '20261211.log', [  # system log is not read
        '2026-12-11 15:36:31,068 - services.pull_service - INFO - PULLED | 9 | x | 2026-12-11 09:00:00 | IN | Time In (0) | device: d',
    ])
    lines = read_pulled_lines(str(tmp_path), '2026-12-11', '2026-12-11')
    assert len(lines) == 1
    assert '2026-12-11 15:41:50' in lines[0] and 'PULLED' in lines[0]

    lines = read_pulled_lines(str(tmp_path), '2026-12-01', '2026-12-31')
    assert [l.split(' | ')[3] for l in lines] == ['2026-12-01 12:48:00', '2026-12-11 15:41:50']


def test_read_pulled_lines_missing_dir(tmp_path):
    from services.punch_log import read_pulled_lines
    assert read_pulled_lines(str(tmp_path / 'nope'), '2026-12-01', '2026-12-31') == []
