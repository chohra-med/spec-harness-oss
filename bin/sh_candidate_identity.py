"""Fingerprint the selected worktree paths, including new files, for a gate receipt."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import os
import subprocess
import stat
import sys

MAX_SOURCE = 16_000_000


def validate_scope(relative):
    path = PurePosixPath(relative)
    if (path.is_absolute() or path.as_posix() != relative or not path.parts
            or any(part.casefold() in ('..', '.git') for part in path.parts)
            or any(char in '*?[]\\' or ord(char) < 32 for char in relative)):
        raise ValueError('scope must contain normalized literal paths under the target')
    return path


def git(root, *args):
    return subprocess.check_output(['git', '--no-optional-locks', '--literal-pathspecs', *args],
                                   cwd=root, timeout=20)


def file_identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_nlink)


def physical_path(root, relative):
    target = root
    for part in validate_scope(relative).parts:
        target = target / part
        try:
            if stat.S_ISLNK(target.lstat().st_mode):
                raise ValueError('unsupported symbolic link in the selected paths')
        except FileNotFoundError:
            break
    return root / relative


def observe(root, scope):
    head = git(root, 'rev-parse', 'HEAD').strip().decode('ascii')
    diff_options = ('--binary', '--no-ext-diff', '--no-textconv', '--no-renames')
    before = git(root, 'diff', '--cached', *diff_options, head, '--', *scope)
    after = git(root, 'diff', *diff_options, head, '--', *scope)
    index = git(root, 'ls-files', '--stage', '-z', '--', *scope)
    tracked = set()
    for entry in filter(None, index.split(b'\0')):
        info, name = entry.split(b'\t', 1)
        mode, _, stage = info.split()
        if mode not in (b'100644', b'100755') or stage != b'0':
            raise ValueError('unsupported or unresolved entry in the selected paths')
        tracked.add(name)
    new = set(filter(None, git(root, 'ls-files', '--others', '--exclude-standard', '-z', '--', *scope).split(b'\0')))
    files = []
    remaining = MAX_SOURCE
    for encoded in sorted(tracked | new):
        target = physical_path(root, os.fsdecode(encoded))
        try:
            descriptor = os.open(target, os.O_NOFOLLOW | os.O_NONBLOCK | os.O_RDONLY)
        except FileNotFoundError:
            if encoded in new:
                raise ValueError('new file changed while fingerprinting') from None
            files.append([encoded.hex(), None, None])
            continue
        with os.fdopen(descriptor, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError('unsupported file type')
            if info.st_size > remaining:
                raise ValueError('selected files exceed the verification budget')
            data = stream.read(remaining + 1)
            if len(data) != info.st_size or file_identity(info) != file_identity(target.lstat()):
                raise ValueError('selected file changed while fingerprinting')
        remaining -= len(data)
        files.append([encoded.hex(), stat.S_IMODE(info.st_mode), hashlib.sha256(data).hexdigest()])
    return {
        'head': head, 'scope': scope, 'files': files, 'new_file_count': len(new),
        'index_diff': hashlib.sha256(before).hexdigest(), 'worktree_diff': hashlib.sha256(after).hexdigest(),
    }


def snapshot(root, scope):
    if not scope:
        raise ValueError('provide the paths covered by this receipt')
    root = Path(root).resolve(strict=True)
    actual = Path(os.fsdecode(git(root, 'rev-parse', '--show-toplevel').strip())).resolve()
    if actual != root:
        raise ValueError('target must be the repository or worktree root')
    tree = root.stat()
    common = os.fsdecode(git(root, 'rev-parse', '--git-common-dir').strip())
    scope = sorted(set(scope))
    for relative in scope:
        physical_path(root, relative)
    observed = observe(root, scope)
    after = root.stat()
    if ((tree.st_dev, tree.st_ino) != (after.st_dev, after.st_ino)
            or observed != observe(root, scope)):
        raise ValueError('selected checkout changed while fingerprinting')
    versioned = dict(observed, schema=2)
    return {
        'schema': 2, 'candidate': hashlib.sha256(json.dumps(versioned, sort_keys=True).encode()).hexdigest(),
        'head': observed['head'], 'new_file_count': observed['new_file_count'], 'scope': scope,
        'checkout': {'root': str(root), 'git_common_dir': str((root / common).resolve()),
                     'device': tree.st_dev, 'inode': tree.st_ino},
    }


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repository',type=Path)
    parser.add_argument('scope',nargs='+')
    args=parser.parse_args()
    try:
        print(json.dumps(snapshot(args.repository,args.scope),sort_keys=True))
    except (OSError,ValueError,subprocess.SubprocessError) as error:
        print(str(error),file=sys.stderr)
        return 2
    return 0


if __name__=='__main__':
    raise SystemExit(main())
