import json
import unittest

from sh_run_receipts import GATES, ROLE_NAMES, bind, check, digest


def fixture(lane, source):
    identity = dict(task='DEMO-17', candidate=source['candidate'], requirements='b' * 64,
                    rules='c' * 64, tests='d' * 64, plan='f' * 64)
    gate_names = GATES[lane] + (('plan-review',) if lane == 'FULL' else ())
    approved = {
        'class': lane, 'identity': identity, 'attempt': 'attempt-002', 'implementation_actor': 'actor-001',
        'source': {key: source[key] for key in ('checkout', 'scope', 'head')},
        'gate_actors': {gate: f'actor-{number:03}' for number, gate in enumerate(gate_names, 3)},
        'approval': {'actor': 'actor-002', 'plan': identity['plan']},
    }
    pin = bind(approved, source)
    evidence = {}
    records = {}
    for gate, actor in approved['gate_actors'].items():
        outcome = 'PENDING' if gate == 'plan-review' else 'PASS'
        value = dict(schema=1, role=ROLE_NAMES[gate], actor=actor, attempt=approved['attempt'],
                     candidate=source['candidate'], approval=pin, outcome=outcome)
        evidence[gate] = json.dumps(value).encode()
        records[gate] = dict(gate=gate, outcome=outcome.lower(), actor=actor, identity=identity,
                             evidence=digest(evidence[gate]))
    state = {
        'schema_version': 3, 'identity': identity, 'phase': 'complete',
        'receipts': [records[gate] for gate in GATES[lane]], 'class': lane, 'approval': pin,
        'implementation_actor': approved['implementation_actor'], 'plan_review': records.get('plan-review'),
    }
    return approved, state, records, evidence


class RunChecks(unittest.TestCase):
    def setUp(self):
        checkout = dict(root='/fictional/fixture', git_common_dir='/fictional/fixture/.git', device=1, inode=2)
        self.source = dict(schema=2, candidate='a' * 64, scope=['src'], checkout=checkout, head='f' * 40)

    def test_round_trip_all_classes(self):
        for lane in GATES:
            approved, state, _, evidence = fixture(lane, self.source)
            self.assertEqual(check(state, approved, self.source, evidence.__getitem__)['result'], 'complete')

    def test_interruption_next_missing_gate(self):
        approved, state, _, evidence = fixture('LITE', self.source)
        state['receipts'] = state['receipts'][:1]
        with self.assertRaisesRegex(ValueError, 'still lacks'):
            check(state, approved, self.source, evidence.__getitem__)
        state['phase'] = 'active'
        self.assertEqual(check(state, approved, self.source, evidence.__getitem__)['next'], 'verify')

    def test_wrong_class_cannot_close_even_if_v2_recognized(self):
        approved, _, _, _ = fixture('FULL', self.source)
        _, downgraded, _, evidence = fixture('MICRO', self.source)
        with self.assertRaisesRegex(ValueError, 'approved class'):
            check(downgraded, approved, self.source, evidence.__getitem__)
        for old in (1, 2):
            self.assertEqual(check(dict(schema_version=old), approved, self.source)['result'], 'needs-evidence')

    def test_correct_hash_over_explicit_failure_cannot_close(self):
        approved, state, records, evidence = fixture('FULL', self.source)
        returned = json.loads(evidence['verify'])
        returned['outcome'] = 'FAIL'
        evidence['verify'] = json.dumps(returned).encode()
        records['verify']['evidence'] = digest(evidence['verify'])
        with self.assertRaisesRegex(ValueError, 'saved verdict does not match'):
            check(state, approved, self.source, evidence.__getitem__)

    def test_scope_and_checkout_changes_invalidate_resume(self):
        approved, state, _, evidence = fixture('MICRO', self.source)
        for changed in (dict(self.source, scope=['other']), dict(self.source, checkout=dict(self.source['checkout'], inode=3))):
            with self.assertRaisesRegex(ValueError, 'approved source'):
                check(state, approved, changed, evidence.__getitem__)

    def test_role_reorder_and_reused_actor_are_rejected(self):
        approved, state, records, evidence = fixture('LITE', self.source)
        state['receipts'].reverse()
        with self.assertRaisesRegex(ValueError, 'out of order'):
            check(state, approved, self.source, evidence.__getitem__)
        state['receipts'].reverse()
        records['test']['actor'] = approved['gate_actors']['verify']
        with self.assertRaisesRegex(ValueError, 'independent actor'):
            check(state, approved, self.source, evidence.__getitem__)


if __name__ == '__main__':
    unittest.main()
