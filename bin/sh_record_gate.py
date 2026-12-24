"""Write a shadow gate receipt with compare-and-save semantics."""
import fcntl
import json
import os
from pathlib import Path
import secrets
import stat

from sh_candidate_identity import snapshot
from sh_run_receipts import DIR_FLAGS, check, digest, gate_evidence, read_regular, require, unique


STATE = 'run-receipts-v3.json'
LOCK = '.run-receipts-v3.lock'
MAX_STATE = 256 * 1024


def write_state(directory, new):
    # A same-directory temporary file keeps readers on the old or the complete new state.
    data = (json.dumps(new, ensure_ascii=True, sort_keys=True, indent=2) + '\n').encode()
    require(len(data) <= MAX_STATE, 'shadow state exceeds its size limit')
    name = f'.receipt-{secrets.token_hex(12)}.tmp'
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    fd = os.open(name, flags, 0o600, dir_fd=directory)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, STATE, src_dir_fd=directory, dst_dir_fd=directory)
    finally:
        try:
            os.unlink(name, dir_fd=directory)
        except FileNotFoundError:
            pass
    return digest(data)


def lock_file(directory):
    flags = os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK
    try:
        return os.open(LOCK, flags, dir_fd=directory)
    except FileNotFoundError:
        # macOS can return ENOENT for concurrent O_CREAT and O_NOFOLLOW opens.
        # Exclusive creation separates the first writer from all reopens.
        try:
            return os.open(LOCK, flags | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory)
        except FileExistsError:
            return os.open(LOCK, flags, dir_fd=directory)


def record(packet: Path, approved, checkout: Path, seen_sha256, receipt=None):
    """Append one completed gate, or close when every completed gate is recorded."""
    directory = os.open(packet, DIR_FLAGS)
    try:
        lock = lock_file(directory)
        try:
            require(stat.S_ISREG(os.fstat(lock).st_mode), 'expected a regular lock file')
            fcntl.flock(lock, fcntl.LOCK_EX)
            data = read_regular(directory, STATE, MAX_STATE)
            require(digest(data) == seen_sha256, 'state changed before this update')
            state = json.loads(data, object_pairs_hook=unique)

            def read_evidence(role):
                return gate_evidence(directory, role)

            source = snapshot(checkout, approved['source']['scope'])
            status = check(state, approved, source, read_evidence)
            if receipt is None:
                require(status['result'] == 'needs-close', 'only a fully checked state can close')
                state['phase'] = 'complete'
            else:
                require(isinstance(receipt, dict) and status['result'] == 'awaiting-gate' and
                        receipt.get('gate') == status['next'], 'next gate required')
                state['receipts'].append(receipt)
            result = check(state, approved, snapshot(checkout, approved['source']['scope']), read_evidence)
            require(read_regular(directory, STATE, MAX_STATE) == data, 'state changed during this update')
            return {**result, 'state_sha256': write_state(directory, state)}
        finally:
            os.close(lock)
    finally:
        os.close(directory)
