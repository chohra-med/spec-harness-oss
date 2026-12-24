import concurrent.futures
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest

from sh_candidate_identity import git, snapshot
from sh_record_gate import STATE, digest, record
from sh_run_receipts import GATES, check
from test_run_receipts import fixture


class GateWrites(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.packet = root / 'packet'
        self.checkout = root / 'checkout'
        self.checkout.mkdir()
        (self.packet / 'gates').mkdir(parents=True)
        git(self.checkout, 'init', '--quiet')
        (self.checkout / 'feature.py').write_text('pass\n')
        git(self.checkout, 'add', 'feature.py')
        git(self.checkout, '-c', 'user.name=Fixture', '-c', 'user.email=synthetic',
            '-c', 'commit.gpgsign=false', '-c', 'core.hooksPath=/dev/null', 'commit', '-qm', 'Fixture')
        self.source = snapshot(self.checkout, ['feature.py'])

    def evidence(self, gate):
        return self.packet / 'gates' / f'{gate}.json'

    def begin(self, lane):
        self.approved, state, self.receipts, evidence = fixture(lane, self.source)
        for gate, data in evidence.items():
            self.evidence(gate).write_bytes(data)
        state.update(phase='active', receipts=[])
        data = json.dumps(state).encode()
        (self.packet / STATE).write_bytes(data)
        return digest(data)

    def save(self, previous, receipt=None):
        return record(self.packet, self.approved, self.checkout, previous, receipt)

    def test_interruption_resume_and_close(self):
        for lane, gates in GATES.items():
            previous = self.begin(lane)
            for gate in gates:
                state = self.save(previous, self.receipts[gate])
                previous = state['state_sha256']
                reopened = check(json.loads((self.packet / STATE).read_bytes()), self.approved, self.source,
                                 lambda role: self.evidence(role).read_bytes())
                self.assertEqual(state['result'], reopened['result'])
            self.assertEqual(state['result'], 'needs-close')
            done = self.save(previous)
            self.assertEqual(done['result'], 'complete')
            with self.assertRaisesRegex(ValueError, 'fully checked'):
                self.save(done['state_sha256'])

    def test_link_drift_and_wrong_actor_leave_prior_state(self):
        previous = self.begin('LITE')
        with self.assertRaisesRegex(ValueError, 'next gate'):
            self.save(previous, self.receipts['review'])
        with self.assertRaisesRegex(ValueError, 'independent actor'):
            self.save(previous, dict(self.receipts['test'], actor='actor-001'))
        path = self.evidence('test')
        original = path.with_name('original.json')
        path.rename(original)
        path.symlink_to(original)
        with self.assertRaisesRegex(ValueError, 'cannot read saved test evidence'):
            self.save(previous, self.receipts['test'])
        path.unlink()
        original.rename(path)
        path.write_text('{"outcome":"FAIL"}')
        with self.assertRaisesRegex(ValueError, 'test evidence drift'):
            self.save(previous, self.receipts['test'])
        self.assertEqual(digest((self.packet / STATE).read_bytes()), previous)

    def test_drift_in_earlier_evidence_blocks_resume(self):
        previous = self.begin('LITE')
        first = self.save(previous, self.receipts['test'])
        self.evidence('test').write_text('{"outcome":"FAIL"}')
        with self.assertRaisesRegex(ValueError, 'test evidence drift'):
            self.save(first['state_sha256'], self.receipts['verify'])
        self.assertEqual(digest((self.packet / STATE).read_bytes()), first['state_sha256'])

    def test_external_hardlink_cannot_be_used_as_saved_gate_evidence(self):
        previous = self.begin('MICRO')
        path = self.evidence('verify')
        other = self.packet.parent / 'unselected-result.json'
        path.rename(other)
        os.link(other, path)
        with self.assertRaisesRegex(ValueError, 'regular file'):
            self.save(previous, self.receipts['verify'])
        self.assertEqual(digest((self.packet / STATE).read_bytes()), previous)
        path.unlink()
        other.rename(path)
        self.assertEqual(self.save(previous, self.receipts['verify'])['result'], 'needs-close')

    def test_two_writers_from_same_snapshot_only_one_wins(self):
        previous = self.begin('MICRO')
        barrier = threading.Barrier(2)

        def submit(_):
            barrier.wait(timeout=5)
            try:
                return self.save(previous, self.receipts['verify'])['result']
            except ValueError as error:
                return str(error)

        with concurrent.futures.ThreadPoolExecutor(2) as workers:
            results = list(workers.map(submit, range(2)))
        self.assertCountEqual(results, ['needs-close', 'state changed before this update'])


if __name__ == '__main__':
    unittest.main()
