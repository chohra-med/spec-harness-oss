"""Show the mandatory route and the small set of role sources for one stage."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from sh_run_receipts import DIR_FLAGS, digest, read_regular, unique  # noqa: E402

STAGES={
    'plan': ('commands/plan.md','agents/sdd-planner.md'),
    'build': ('commands/build.md','agents/sdd-implementer.md'),
    'test': ('commands/tester.md','agents/sdd-tester.md'),
    'verify': ('commands/verify.md','agents/sdd-verifier.md'),
    'review': ('agents/sdd-reviewer.md',),
    'learn': ('commands/learn.md','agents/sdd-learner.md'),
}


def sources(root,stage):
    result = []
    directory = os.open(root, DIR_FLAGS)
    try:
        for relative in ('commands/sdd.md', *STAGES[stage]):
            parent, name = relative.split('/')
            try:
                section = os.open(parent, DIR_FLAGS, dir_fd=directory)
                try:
                    content = read_regular(section, name, 1_000_000)
                finally:
                    os.close(section)
            except (OSError, ValueError) as error:
                raise ValueError('missing or unsafe stage source ' + relative) from error
            result.append(dict(path=relative, bytes=len(content), sha256=hashlib.sha256(content).hexdigest(),
                               role='mandatory-route' if relative == 'commands/sdd.md' else 'selected-stage'))
        return result
    finally:
        os.close(directory)


INDEPENDENT = {'test', 'verify', 'review', 'learn'}


def reconcile_sources(root, stage, planned, observed, dispatch):
    """Compare intended and observed reads for one explicitly dispatched role."""
    def named(value):
        return isinstance(value, str) and bool(value) and value == value.strip()

    if (not isinstance(dispatch, dict) or not {'stage', 'decision', 'actor', 'model', 'effort', 'implementer'} <= dispatch.keys()
            or not all(named(dispatch[key]) for key in ('decision', 'actor', 'model', 'implementer'))
            or dispatch['effort'] is not None and not named(dispatch['effort'])):
        raise ValueError('invalid stage dispatch')
    required = sources(root, stage)
    if planned != required:
        raise ValueError('stage source plan is stale or incomplete')
    if not isinstance(observed, dict) or set(observed) != {
        'stage', 'decision', 'actor', 'model', 'effort', 'fresh_context', 'sources',
    }:
        raise ValueError('missing observed role receipt')
    if stage != observed['stage'] or stage != dispatch['stage']:
        raise ValueError('receipt belongs to a different stage')
    if any(observed[key] != dispatch[key] for key in ('decision', 'actor', 'model', 'effort')):
        raise ValueError('observed role differs from the requested dispatch')
    if stage in INDEPENDENT and (observed['fresh_context'] is not True or observed['actor'] == dispatch['implementer']):
        raise ValueError('independent source receipt requires a fresh role')
    reads = observed['sources']
    if not isinstance(reads, list) or not all(isinstance(item, dict) and set(item) == {'path', 'sha256'} for item in reads):
        raise ValueError('observed source list is missing or malformed')
    if not all(isinstance(row['path'], str) and isinstance(row['sha256'], str) for row in reads):
        raise ValueError('observed source paths and digests must be text')
    by_path = {row['path']: row['sha256'] for row in reads}
    if len(by_path) != len(reads) or by_path != {row['path']: row['sha256'] for row in required}:
        raise ValueError('observed source reads differ from the selected stage')
    return {'status': 'matches_stage_contract', 'stage': stage, 'files': len(reads)}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('stage', choices=STAGES)
    parser.add_argument('--compare', type=Path, help='JSON containing planned, observed and dispatch')
    parser.add_argument('--dispatch-sha256', help='external SHA-256 of the canonical dispatch object')
    args=parser.parse_args()
    if (args.compare is None) != (args.dispatch_sha256 is None):
        parser.error('--compare and its external --dispatch-sha256 are required together')
    try:
        root = args.source.resolve()
        if args.compare is None:
            output = sources(root, args.stage)
        else:
            directory = os.open(args.compare.parent, DIR_FLAGS)
            try:
                data = json.loads(read_regular(directory, args.compare.name, 1_000_000), object_pairs_hook=unique)
            finally:
                os.close(directory)
            encoded = json.dumps(data['dispatch'], sort_keys=True, separators=(',', ':')).encode()
            if digest(encoded) != args.dispatch_sha256:
                raise ValueError('stage dispatch does not match the external pin')
            output = reconcile_sources(root, args.stage, data['planned'], data['observed'], data['dispatch'])
        print(json.dumps(output, indent=2))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(str(error),file=sys.stderr)
        raise SystemExit(2)
