import json
import unittest

from sh_gate_verdict import ROLES, structured_verdict, verdict

BINDING = dict(role='tester', actor='actor-003', attempt='attempt-001', candidate='a' * 64, approval='b' * 64)


def saved(**change):
    return json.dumps(dict(BINDING, schema=1, outcome='PASS') | change).encode()


class RoleVerdicts(unittest.TestCase):
    def test_a_pass_of_one_role_is_never_the_pass_of_another(self):
        roles = sorted(set().union(*ROLES.values()))
        for writer in roles:
            for reader in roles:
                word = 'READY' if writer == 'plan-goldfish' else 'PASS'
                record = saved(role=writer, outcome=word)
                actual = structured_verdict(record, dict(BINDING, role=reader))
                with self.subTest(writer=writer, reader=reader):
                    self.assertEqual(actual, word if writer == reader else 'BINDING_MISMATCH')
        self.assertEqual(verdict('REVIEWER RESULT: PASS', 'tester')[:2], ('HOLD', 'WRONG_ROLE'))
        self.assertEqual(verdict('VERIFIER RESULT: PASS', 'tester')[:2], ('HOLD', 'WRONG_ROLE'))

    def test_every_binding_field_must_match(self):
        self.assertEqual(structured_verdict(saved(), BINDING), 'PASS')
        for change in (dict(actor='actor-004'), dict(attempt='attempt-002'), dict(candidate='c' * 64),
                       dict(approval='c' * 64)):
            with self.subTest(change=change):
                self.assertEqual(structured_verdict(saved(**change), BINDING), 'BINDING_MISMATCH')

    def test_unclear_records_are_never_a_pass(self):
        for data in (b'', b'not json', b'[]', b'{"schema":1}', saved(schema=True), saved(outcome='APPROVED'),
                     saved(outcome='READY'), saved(extra='x'), saved()[:-1] + b',"outcome":"PASS"}'):
            with self.subTest(data=data):
                self.assertEqual(structured_verdict(data, BINDING), 'INVALID')
        self.assertEqual(structured_verdict(None, BINDING), 'MISSING')

    def test_free_text_can_fail_or_hold_but_not_pass(self):
        for text in ('FAIL\nRESULT: PASS', 'PASS\nRESULT: FAIL'):
            self.assertEqual(verdict('RESULT: ' + text, 'verifier')[0], 'FAIL')
        for text in ('RESULT: PASS', 'VERIFIER RESULT: PASS', '> RESULT: PASS', '~~~\nRESULT: PASS\n~~~',
                     'RESULT: WAIVED', 'RESULT: PASS\nRESULT: PASS', ''):
            with self.subTest(text=text):
                self.assertEqual(verdict(text, 'verifier')[0], 'HOLD')

    def test_the_plan_reader_has_its_own_word(self):
        plan = dict(BINDING, role='plan-goldfish')
        self.assertEqual(structured_verdict(saved(role='plan-goldfish', outcome='READY'), plan), 'READY')
        self.assertEqual(structured_verdict(saved(role='plan-goldfish', outcome='NOT-READY'), plan), 'NOT-READY')
        self.assertEqual(structured_verdict(saved(role='plan-goldfish'), plan), 'INVALID')
        self.assertEqual(verdict('RESULT: NOT-READY', 'plan-goldfish')[0], 'HOLD')


if __name__ == '__main__':
    unittest.main()
