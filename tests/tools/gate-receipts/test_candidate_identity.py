from pathlib import Path
import os
import tempfile
import unittest
from unittest.mock import patch

from sh_candidate_identity import git, observe, snapshot


class FingerprintChecks(unittest.TestCase):
    def test_includes_untracked_and_scoped_edits(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)
            git(root,'init','--quiet')
            root.joinpath('src').mkdir()
            (root/'src/main.txt').write_text('base')
            git(root,'add','src/main.txt')
            git(root,'-c','user.name=Synthetic','-c','user.email=synthetic','-c','commit.gpgsign=false',
                '-c','core.hooksPath=/dev/null','commit','--quiet','-m','Initial test fixture')
            clean=snapshot(root,['src'])
            other = snapshot(root, ['different-planned-path'])
            self.assertNotEqual(clean['candidate'], other['candidate'])
            self.assertEqual(snapshot(root, ['src', 'different-planned-path']),
                             snapshot(root, ['different-planned-path', 'src']))
            for invalid in ('../escape', 'src/*', 'src/../main.txt', '.git/config'):
                with self.assertRaisesRegex(ValueError, 'literal paths'):
                    snapshot(root, [invalid])

            def change_after_snapshot(repository, scope):
                value = observe(repository, scope)
                (repository / 'src/main.txt').write_text('edited during capture')
                return value

            with patch('sh_candidate_identity.observe', side_effect=change_after_snapshot):
                with self.assertRaisesRegex(ValueError, 'checkout changed'):
                    snapshot(root, ['src'])
            (root / 'src/main.txt').write_text('base')
            (root/'src/main.txt').write_text('unstaged')
            unstaged=snapshot(root,['src'])
            self.assertNotEqual(clean['candidate'],unstaged['candidate'])
            git(root,'add','src/main.txt')
            staged=snapshot(root,['src'])
            self.assertNotEqual(unstaged['candidate'],staged['candidate'])
            added_path = root / 'src/new.txt'
            added_path.write_text('new')
            added_path.chmod(0o644)
            added=snapshot(root,['src'])
            self.assertNotEqual(staged['candidate'],added['candidate'])
            self.assertEqual(added['new_file_count'],1)
            added_path.chmod(0o755)
            self.assertNotEqual(added['candidate'], snapshot(root, ['src'])['candidate'])
            added_path.chmod(0o644)
            self.assertEqual(added, snapshot(root, ['src']))
            original_fstat = os.fstat
            added_inode = added_path.stat().st_ino

            def change_after_stat(fd):
                info = original_fstat(fd)
                if info.st_ino == added_inode:
                    added_path.chmod(0o755)
                return info

            with patch('sh_candidate_identity.os.fstat', side_effect=change_after_stat):
                with self.assertRaisesRegex(ValueError, 'changed while fingerprinting'):
                    snapshot(root, ['src'])
            added_path.chmod(0o644)
            (root/'unrelated.txt').write_text('other')
            self.assertEqual(added,snapshot(root,['src']))
            hardlink = root / 'src/linked.txt'
            os.link(root / 'unrelated.txt', hardlink)
            with self.assertRaisesRegex(ValueError, 'unsupported file type'):
                snapshot(root, ['src'])
            hardlink.unlink()
            self.assertEqual(added, snapshot(root, ['src']))
            (root/'src/link.txt').symlink_to(root/'unrelated.txt')
            with self.assertRaisesRegex(ValueError,'unsupported'):
                snapshot(root,['src'])


if __name__=='__main__':
    unittest.main()
