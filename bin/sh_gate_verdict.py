"""Read explicit gate outcomes consistently in the review board and packet checker."""
from pathlib import Path
import json
import re
import os
import stat

ROLES = {
    'MICRO': ('verifier',),
    'LITE': ('tester','verifier','reviewer'),
    'FULL': ('plan-goldfish','tester','verifier','reviewer'),
}
POSITIVE = {'PASS'}
REVIEW_POSITIVE = {'PASS','APPROVE','APPROVED','CLEAR'}
NEGATIVE = {'FAIL','FAILED','REJECT','REJECTED','REQUEST-CHANGES','CHANGES-REQUESTED'}
HOLD = {'BLOCKED','PENDING','UNKNOWN','INCONCLUSIVE','OPEN','SKIPPED','WAIVED','RECORDED'}
LABEL = re.compile(r'^(?:(TESTER|VERIFIER|REVIEW(?:ER)?|PLAN GOLDFISH)\s+)?(?:RESULT|VERDICT)(?:\s*:|\s{1,})\s*(.+)$',re.I)
HEADING = re.compile(r'^#{1,6}\s+Verdict\s*$',re.I)


def classify(text,role):
    """Return canonical state and the original outcome word, without guessing at prose."""
    value = text.strip().replace('*','').replace(chr(96),'').strip()
    if re.search(r'\b(PROVISIONAL|CONDITIONAL|PENDING|NOT FINAL)\b',value,re.I):
        return 'HOLD','PROVISIONAL'
    match = re.match(r'^([A-Z]+(?:[-_ ][A-Z]+)*)(?:[.!]|\s|$)',value)
    if not match:
        return 'HOLD','UNKNOWN'
    candidate = match[1].replace('_','-').replace(' ','-')
    if candidate in NEGATIVE:
        return 'FAIL',candidate
    if candidate in HOLD or role == 'plan-goldfish' and candidate == 'NOT-READY':
        return 'HOLD',candidate
    positives = {'READY', *REVIEW_POSITIVE} if role == 'plan-goldfish' else (
        REVIEW_POSITIVE if role == 'reviewer' else POSITIVE
    )
    if candidate in positives:
        if value[len(match[1]):].strip() not in ('','.','!'):
            return 'HOLD','UNKNOWN'
        return 'PASS',candidate
    first=value.partition(' ')[0].strip('!.').replace('_','-')
    return ('FAIL',first) if first in NEGATIVE else ('HOLD','UNKNOWN')


def verdict(content,role):
    if content is None:
        return 'MISSING','MISSING',''
    outcomes = []
    heading = False
    fence = None
    for raw in content.splitlines():
        line=raw.strip()
        opened=re.match(r'^(\x60{3,}|~{3,})',line)
        if opened:
            marker=opened[1]
            if fence and marker[0]==fence[0] and len(marker)>=len(fence) and not line[len(marker):].strip():
                fence=None
            elif not fence:
                fence=marker
                heading=False
            continue
        if fence or not line or line.startswith('>'):
            continue
        if HEADING.fullmatch(line):
            heading=True
            continue
        line=line.lstrip('-+ ').replace('**','')
        match=LABEL.match(line)
        if match:
            label = (match[1] or '').lower().replace(' ', '-')
            if label == 'review':
                label = 'reviewer'
            if label and label != role:
                state, word = 'HOLD', 'WRONG_ROLE'
            else:
                state, word = classify(match[2], role)
        elif heading and not line.startswith('#'):
            state,word=classify(line,role)
        else:
            heading=False
            continue
        heading=False
        outcomes.append((state, word, raw.strip()))
    if not outcomes:
        return 'HOLD', 'NONE', ''
    if len(outcomes) != 1:
        failure = next((outcome for outcome in outcomes if outcome[0] == 'FAIL'), None)
        return failure or ('HOLD', 'CONFLICT', '')
    state, word, line = outcomes[0]
    if state == 'PASS':
        return 'HOLD', 'LEGACY_' + word, line
    return state, word, line



BINDING_FIELDS = ('role', 'actor', 'attempt', 'candidate', 'approval')
ACTOR = re.compile(r'actor-[0-9]{3,8}\Z')
ATTEMPT = re.compile(r'attempt-[0-9]{3,8}\Z')
DIGEST = re.compile(r'[a-f0-9]{64}\Z')


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('duplicate evidence field')
        result[key] = value
    return result


def structured_verdict(data, binding):
    """Read one final decision against the binding supplied by the caller."""
    if data is None:
        return 'MISSING'
    try:
        record = json.loads(data, object_pairs_hook=unique_object)
    except (UnicodeError, ValueError, RecursionError):
        return 'INVALID'
    if (not isinstance(record, dict) or set(record) != {*BINDING_FIELDS, 'schema', 'outcome'}
            or type(record['schema']) is not int or record['schema'] != 1):
        return 'INVALID'
    if set(binding) != set(BINDING_FIELDS) or any(record[key] != binding[key] for key in BINDING_FIELDS):
        return 'BINDING_MISMATCH'
    role = record['role']
    if (role not in set().union(*ROLES.values()) or not ACTOR.fullmatch(record['actor'])
            or not ATTEMPT.fullmatch(record['attempt'])
            or any(not DIGEST.fullmatch(record[key]) for key in ('candidate', 'approval'))):
        return 'INVALID'
    outcome = record['outcome']
    if outcome == ('READY' if role == 'plan-goldfish' else 'PASS'):
        return outcome
    if outcome in ('FAIL', 'PENDING') or (role == 'plan-goldfish' and outcome == 'NOT-READY'):
        return outcome
    return 'INVALID'


def meets_gate(role, outcome):
    return outcome == ('READY' if role == 'plan-goldfish' else 'PASS')


def read_gate(path):
    fd=os.open(path,os.O_NOFOLLOW|os.O_NONBLOCK|os.O_RDONLY)
    with os.fdopen(fd,"rb") as stream:
        limit=1_000_000
        info=os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size>limit:
            raise OSError("gate record must be a bounded regular file")
        data=stream.read(limit+1)
    if len(data)>limit:
        raise OSError("gate record exceeded its limit")
    return data.decode("utf-8")


def file_verdict(path,role):
    try:
        text=read_gate(path)
    except FileNotFoundError:
        return 'MISSING','MISSING',''
    except (OSError,UnicodeError):
        return 'HOLD','UNREADABLE',''
    return verdict(text,role)


_CLASS = re.compile(r'^\s*(?:[-*] ?)?class:\s*`?(MICRO|LITE|FULL)\b',re.I|re.M)
_MICRO = re.compile(r'^(#{1,6})\s+.*(?:independent|micro).*verif',re.I)
_HEADER = re.compile(r'^(#{1,6})\s')


def packet_class(packet):
    if not packet:
        return None
    classes=set()
    for leaf in ('input.md','ticket.md','goal.md','spec.md'):
        try:
            content=read_gate(Path(packet)/leaf)
        except FileNotFoundError:
            continue
        except (OSError,UnicodeError):
            return None
        classes.update(word.upper() for word in _CLASS.findall(content))
    return next(iter(classes)) if len(classes)==1 else None


def micro_verdict(packet):
    try:
        text=read_gate(Path(packet)/'ticket.md')
    except FileNotFoundError:
        return verdict(None,'verifier')
    except (OSError,UnicodeError):
        return 'HOLD','UNREADABLE',''
    out=[]
    inside=None
    for line in text.splitlines():
        if heading:=_MICRO.match(line):
            inside=len(heading[1])
            continue
        if inside and (heading:=_HEADER.match(line)) and len(heading[1])<=inside:
            inside=None
        if inside:
            out.append(line)
    return verdict('\n'.join(out) if out else None,'verifier')
