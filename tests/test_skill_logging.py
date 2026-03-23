import os
import re
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills' / 'shared'))

from skill_logging import SkillLogger


class SkillLoggerTests(unittest.TestCase):
    def setUp(self):
        os.environ.pop('CODEX_TEMP_LOG_DIR', None)

    def tearDown(self):
        os.environ.pop('CODEX_TEMP_LOG_DIR', None)

    def test_writes_timestamped_lines_via_utility_script(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_log_dir = Path(tmp_dir) / 'temp-logs'
            os.environ['CODEX_TEMP_LOG_DIR'] = str(temp_log_dir)
            logger = SkillLogger('demo-skill', project_root=ROOT)
            logger.log('step_completed', step='collect_context')
            logger.close()

            log_path = temp_log_dir / 'demo-skill.log'
            lines = log_path.read_text(encoding='utf-8').splitlines()

            self.assertGreaterEqual(len(lines), 2)
            self.assertRegex(lines[-1], r'timestamp=\d{4}-\d{2}-\d{2}T')
            self.assertIn('skill=demo-skill', lines[-1])
            self.assertIn('action=step_completed', lines[-1])
            self.assertIn('collect_context', lines[-1])
            self.assertFalse((ROOT / 'logs' / 'demo-skill.log').exists())

    def test_uses_expected_file_name_without_workspace_rotation(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_log_dir = Path(tmp_dir) / 'temp-logs'
            os.environ['CODEX_TEMP_LOG_DIR'] = str(temp_log_dir)

            logger = SkillLogger('rotating', project_root=ROOT)
            logger.log('step_started', step='render_output')
            logger.log('step_completed', step='render_output')
            logger.close()

            log_path = temp_log_dir / 'rotating.log'
            self.assertTrue(log_path.exists())
            self.assertFalse((temp_log_dir / 'rotating.log.old').exists())

            new_log_lines = log_path.read_text(encoding='utf-8').splitlines()
            self.assertEqual(len(new_log_lines), 3)
            self.assertTrue(any('action=step_started' in line for line in new_log_lines))
            self.assertTrue(any('action=step_completed' in line for line in new_log_lines))
            self.assertTrue(all(re.search(r'timestamp=\d{4}-\d{2}-\d{2}T', line) for line in new_log_lines))
            self.assertFalse((ROOT / 'logs' / 'rotating.log').exists())


if __name__ == '__main__':
    unittest.main()
