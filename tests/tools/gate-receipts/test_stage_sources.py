from pathlib import Path
from hashlib import sha256
import json
import os
import subprocess
import sys
import tempfile
import unittest

import sh_stage_sources
from sh_stage_sources import STAGES, reconcile_sources, sources


class StageSourceChecks(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        paths = {path for role_paths in STAGES.values() for path in role_paths} | {'commands/sdd.md'}
        for name in paths:
            file = self.root / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text('fixture role ' + name)

    def inputs(self, stage):
        plan = sources(self.root, stage)
        dispatch = dict(stage=stage, decision='attempt-1', actor='reviewer', implementer='builder',
                        model='selected-model', effort='high')
        observed = {key: value for key, value in dispatch.items() if key != 'implementer'}
        observed.update(fresh_context=True, sources=[{key: entry[key] for key in ('path', 'sha256')} for entry in plan])
        return plan, dispatch, observed

    def test_six_roles_require_the_mandatory_route(self):
        for stage in STAGES:
            plan, dispatch, observed = self.inputs(stage)
            self.assertEqual(reconcile_sources(self.root, stage, plan, observed, dispatch)['files'], len(plan))
            observed['sources'].pop(0)
            with self.assertRaisesRegex(ValueError, 'reads differ'):
                reconcile_sources(self.root, stage, plan, observed, dispatch)

    def test_missing_role_and_changed_rule_force_full_route(self):
        plan, dispatch, observed = self.inputs('verify')
        (self.root / 'commands/sdd.md').write_text('new rule')
        with self.assertRaisesRegex(ValueError, 'stale'):
            reconcile_sources(self.root, 'verify', plan, observed, dispatch)
        (self.root / 'agents/sdd-verifier.md').unlink()
        with self.assertRaisesRegex(ValueError, 'missing'):
            reconcile_sources(self.root, 'verify', plan, observed, dispatch)

    def test_no_wrong_stage_reused_context_or_extra_implementation_notes(self):
        plan, dispatch, observed = self.inputs('review')
        for change in (dict(stage='learn'), dict(fresh_context=False), dict(model='another'),
                       dict(sources=observed['sources'] + [dict(path='implementer-notes', sha256='a'*64)])):
            with self.assertRaises(ValueError):
                reconcile_sources(self.root, 'review', plan, dict(observed, **change), dispatch)

    def test_matching_editable_receipts_still_need_named_dispatch(self):
        plan, dispatch, observed = self.inputs('verify')
        for key, invalid in [('actor', None), ('model', ''), ('decision', ' '), ('effort', 0)]:
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, 'invalid stage dispatch'):
                    reconcile_sources(self.root, 'verify', plan, dict(observed, **{key: invalid}),
                                      dict(dispatch, **{key: invalid}))
        self.assertEqual(reconcile_sources(self.root, 'verify', plan, observed, dispatch)['files'], len(plan))

    def test_linked_source_cannot_supply_required_stage_policy(self):
        source = self.root / 'agents/sdd-verifier.md'
        other = self.root / 'unselected-rules'
        source.rename(other)
        os.link(other, source)
        with self.assertRaisesRegex(ValueError, 'unsafe stage source'):
            sources(self.root, 'verify')
        source.unlink()
        other.rename(source)
        self.assertEqual(len(sources(self.root, 'verify')), 3)

    def test_compare_cli_requires_external_dispatch_pin(self):
        plan, dispatch, observed = self.inputs('verify')
        pin = sha256(json.dumps(dispatch, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        comparison = self.root / 'comparison.json'
        command = [sys.executable, '-B', sh_stage_sources.__file__,
                   str(self.root), 'verify', '--compare', str(comparison)]

        def save(dispatch, observed):
            comparison.write_text(json.dumps(dict(planned=plan, observed=observed, dispatch=dispatch)))

        def compare(*args):
            return subprocess.run(command + list(args), capture_output=True, timeout=5)

        save(dispatch, observed)
        self.assertEqual(compare().returncode, 2)
        valid = compare('--dispatch-sha256', pin)
        self.assertEqual(valid.returncode, 0, valid.stderr.decode())
        save(dict(dispatch, model='unlisted'), dict(observed, model='unlisted'))
        contradictory = compare('--dispatch-sha256', pin)
        self.assertEqual(contradictory.returncode, 2)
        self.assertIn(b'dispatch does not match the external pin', contradictory.stderr)


if __name__ == '__main__':
    unittest.main()
