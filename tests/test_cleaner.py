import os
import tempfile
import time
import unittest
from pathlib import Path

import cleaner


class CleanerTests(unittest.TestCase):
    def test_format_size(self):
        self.assertEqual(cleaner.format_size(0), "0.0 B")
        self.assertEqual(cleaner.format_size(1024), "1.0 KiB")

    def test_get_size_ignores_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            target = base / "target"
            target.write_text("hello", encoding="utf-8")
            (base / "link").symlink_to(target)
            self.assertEqual(cleaner.get_size(base / "link"), 0)
            self.assertEqual(cleaner.get_size(base), 5)

    def test_old_log_scan_selects_only_files_older_than_cutoff(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            old_file = root / "old.log"
            recent_file = root / "recent.log"
            old_file.write_text("old", encoding="utf-8")
            recent_file.write_text("recent", encoding="utf-8")
            now = time.time()
            os.utime(old_file, (now - 10 * 86400, now - 10 * 86400))
            os.utime(recent_file, (now, now))

            item = cleaner.scan_old_logs(days=7, log_dir=root, now=now)
            self.assertIsNotNone(item)
            self.assertEqual(item.size, 3)
            self.assertIn("7 days", item.name)

    def test_yes_requires_clean(self):
        with self.assertRaises(SystemExit) as error:
            cleaner.main(["--yes"])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
