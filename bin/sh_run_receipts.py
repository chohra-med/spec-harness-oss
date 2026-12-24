"""Reference validator for approved scope and independent role receipts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sh_gate_verdict as gate_contract  # noqa: E402
from sh_candidate_identity import file_identity, snapshot, validate_scope  # noqa: E402

GATES = {
    'MICRO': ('verify',),
    'LITE': ('test', 'verify', 'review'),
    'FULL': ('test', 'verify', 'review'),
}
ROLE_NAMES = {'test': 'tester', 'verify': 'verifier', 'review': 'reviewer', 'plan-review': 'plan-goldfish'}
IDENTITY = {'task', 'candidate', 'requirements', 'rules', 'tests', 'plan'}

RECORD = {'gate','outcome','actor','identity','evidence'}
HASH = re.compile(r'[0-9a-f]{64}\Z')
COMMIT = re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})\Z')
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}\Z')
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
READ_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
MAX_EVIDENCE = 4 * 1024 * 1024


def require(condition,text):
    if not condition:
        raise ValueError(text)


def identify(value):
    require(isinstance(value,dict) and set(value)==IDENTITY,'invalid candidate identity')
    require(isinstance(value['task'],str) and ID.fullmatch(value['task']),'invalid task identity')
    for key in IDENTITY-{'task'}:
        require(isinstance(value[key],str) and HASH.fullmatch(value[key]),f'bad {key} digest')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_regular(directory, name, maximum):
    with os.fdopen(os.open(name, READ_FLAGS, dir_fd=directory), 'rb') as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= maximum,
                'expected a bounded regular file')
        data = stream.read(maximum + 1)
        after = os.stat(name, dir_fd=directory, follow_symlinks=False)
        require(len(data) == before.st_size and file_identity(before) == file_identity(after),
                'file changed while reading')
    return data


def gate_evidence(packet, gate):
    require(gate in ROLE_NAMES, 'unsupported evidence role')
    directory = os.open('gates', DIR_FLAGS, dir_fd=packet)
    try:
        return read_regular(directory, f'{gate}.json', MAX_EVIDENCE)
    finally:
        os.close(directory)


def bind(approved, source):
    """Validate the externally pinned plan/dispatch against a current source snapshot."""
    require(isinstance(approved, dict) and set(approved) == {
        'class', 'identity', 'source', 'implementation_actor', 'attempt', 'gate_actors', 'approval',
    }, 'expected an approved class, source and dispatch')
    expected = approved['identity']
    identify(expected)
    lane = approved['class']
    require(isinstance(lane, str) and lane in GATES, 'unsupported approved class')
    require(isinstance(source, dict) and source.get('schema') == 2, 'expected a versioned source snapshot')
    scope = source.get('scope')
    checkout = source.get('checkout')
    head = source.get('head')
    require(isinstance(scope, list) and bool(scope) and all(isinstance(item, str) for item in scope)
            and scope == sorted(set(scope)) and isinstance(head, str) and COMMIT.fullmatch(head)
            and isinstance(checkout, dict) and set(checkout) == {'root', 'git_common_dir', 'device', 'inode'}
            and all(isinstance(checkout[key], str) and Path(checkout[key]).is_absolute()
                    for key in ('root', 'git_common_dir'))
            and all(type(checkout[key]) is int and checkout[key] >= 0 for key in ('device', 'inode')),
            'invalid source snapshot scope or checkout')
    for literal in scope:
        validate_scope(literal)
    require({key: source.get(key) for key in ('checkout', 'scope', 'head')} == approved['source'] and
            source.get('candidate') == expected['candidate'], 'approved source or candidate changed')
    actor = approved['implementation_actor']
    require(isinstance(actor, str) and gate_contract.ACTOR.fullmatch(actor), 'invalid implementation actor')
    require(isinstance(approved['attempt'], str) and gate_contract.ATTEMPT.fullmatch(approved['attempt']),
            'invalid dispatch attempt')
    approval = approved['approval']
    require(isinstance(approval, dict) and set(approval) == {'actor', 'plan'}
            and isinstance(approval['actor'], str) and gate_contract.ACTOR.fullmatch(approval['actor'])
            and approval['actor'] != actor and approval['plan'] == expected['plan'], 'approved task or plan required')
    actors = approved['gate_actors']
    sequence = GATES[lane]
    require(isinstance(actors, dict) and set(actors) in (set(sequence), {*sequence, 'plan-review'})
            and (lane != 'MICRO' or 'plan-review' not in actors), 'approved gate roles are missing or unexpected')
    require(all(isinstance(value, str) and gate_contract.ACTOR.fullmatch(value)
                and value not in (actor, approval['actor']) for value in actors.values())
            and len(set(actors.values())) == len(actors), 'gate actors are not independent')
    return digest(json.dumps(approved, sort_keys=True, separators=(',', ':')).encode())


def check(state, approved, source, read_evidence=None):
    """Return the next independent gate or a terminal disposition."""
    require(isinstance(state, dict), 'run state must be an object')
    schema = state.get('schema_version')
    if type(schema) is int and schema in (1, 2):
        return {'result': 'needs-evidence', 'next': None, 'reason': 'legacy state needs a fresh identity and evidence'}
    approval_digest = bind(approved, source)
    require(set(state) == {'schema_version', 'class', 'identity', 'implementation_actor',
                          'phase', 'receipts', 'approval', 'plan_review'}
            and type(schema) is int and schema == 3, 'invalid shadow state')
    lane = approved['class']
    require(state['class'] == lane and state['identity'] == approved['identity']
            and state['approval'] == approval_digest and state['implementation_actor'] == approved['implementation_actor'],
            'state differs from the approved class or source identity')
    phase = state['phase']
    require(phase in ('active', 'complete', 'abandoned', 'superseded'), 'unknown phase')
    receipts = state['receipts']
    sequence = GATES[lane]
    require(isinstance(receipts, list) and len(receipts) <= len(sequence), 'too many gate receipts')
    if phase == 'complete':
        require(len(receipts) == len(sequence), 'complete state still lacks a gate')

    def validate_evidence(record, gate, outcomes):
        expected = approved['identity']
        worker = approved['gate_actors'].get(gate)
        require(worker is not None, 'unapproved gate actor')
        require(isinstance(record, dict) and set(record) == RECORD
                and record['gate'] == gate and record['identity'] == expected,
                'gate missing, out of order or bound to a different candidate')
        require(record['actor'] == worker, 'independent actor mismatch')
        require(isinstance(record['evidence'], str) and HASH.fullmatch(record['evidence']), 'invalid evidence digest')
        require(read_evidence is not None, f'receipt needs its saved {gate} evidence')
        try:
            data = read_evidence(gate)
        except OSError as error:
            raise ValueError(f'cannot read saved {gate} evidence') from error
        require(data and digest(data) == record['evidence'], f'{gate} evidence drift')
        role = ROLE_NAMES[gate]
        actual = gate_contract.structured_verdict(data, dict(role=role, actor=worker, attempt=approved['attempt'],
                                                             candidate=expected['candidate'], approval=approval_digest))
        require(actual in outcomes and actual.lower() == record['outcome'], f'{gate} saved verdict does not match')

    if state['plan_review'] is not None:
        validate_evidence(state['plan_review'], 'plan-review', ('READY', 'NOT-READY', 'PENDING'))
    for gate, receipt in zip(sequence, receipts):
        validate_evidence(receipt, gate, ('PASS',))
    if phase in ('abandoned', 'superseded', 'complete'):
        return {'result': phase, 'next': None}
    if len(receipts) == len(sequence):
        return {'result': 'needs-close', 'next': None}
    return {'result': 'awaiting-gate', 'next': sequence[len(receipts)]}


def unique(items):
    data = {}
    for key, value in items:
        require(key not in data, 'duplicate JSON field')
        data[key] = value
    return data


def read(path):
    directory = os.open(path.parent, DIR_FLAGS)
    try:
        return json.loads(read_regular(directory, path.name, 1_000_000), object_pairs_hook=unique)
    finally:
        os.close(directory)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('state',type=Path)
    parser.add_argument('approved', type=Path)
    parser.add_argument('approval_sha256')
    parser.add_argument('checkout', type=Path)
    args=parser.parse_args()
    try:
        approved_dir = os.open(args.approved.parent, DIR_FLAGS)
        try:
            data = read_regular(approved_dir, args.approved.name, 1_000_000)
        finally:
            os.close(approved_dir)
        require(digest(data) == args.approval_sha256, 'approved packet digest mismatch')
        approved = json.loads(data, object_pairs_hook=unique)
        source = snapshot(args.checkout, approved['source']['scope'])
        directory = os.open(args.state.parent, DIR_FLAGS)
        try:
            state = json.loads(read_regular(directory, args.state.name, 1_000_000), object_pairs_hook=unique)
            result = check(state, approved, source, lambda role: gate_evidence(directory, role))
        finally:
            os.close(directory)
        print(json.dumps(result))
        return 3 if result['result']=='needs-evidence' else 0
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(str(error),file=sys.stderr)
        return 1


if __name__=='__main__':
    raise SystemExit(main())
