"""Verify indexing approval cannot be granted by an environment override."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from site_config import resolve_indexing


class IndexingApprovalTests(unittest.TestCase):
    def test_environment_cannot_enable_unapproved_indexing(self):
        self.assertFalse(resolve_indexing(False, 'true'))

    def test_environment_can_keep_unapproved_indexing_disabled(self):
        self.assertFalse(resolve_indexing(False, 'false'))
        self.assertFalse(resolve_indexing(False, None))

    def test_approved_configuration_can_enable_indexing(self):
        self.assertTrue(resolve_indexing(True, None))
        self.assertTrue(resolve_indexing(True, 'true'))

    def test_environment_can_disable_approved_indexing(self):
        self.assertFalse(resolve_indexing(True, 'false'))

    def test_invalid_environment_value_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'ALLOW_INDEXING'):
            resolve_indexing(False, 'yes')

    def test_non_boolean_configuration_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'allow_indexing'):
            resolve_indexing('false', None)


if __name__ == '__main__':
    unittest.main()
