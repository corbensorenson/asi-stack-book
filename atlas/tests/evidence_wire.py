"""Verify exact recovery in both search implementations, including edition bindings."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from addresses import pack_evidence
from lookup import decode_rules


def check(records):
    wires = []
    expected = []
    saved = 0
    for record in records:
        compact = pack_evidence(record)
        assert compact['book'] == record['book']
        if 'evidenceWire' not in compact:
            assert compact == record
            continue
        wire = compact['evidenceWire']
        assert dict(book=compact['book'], **decode_rules(wire)) == record
        wires.append(wire)
        expected.append({k: v for k, v in record.items() if k != 'book'})
        size = lambda obj: len(json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode())
        saved += size(record) - size(compact)
    script = """
    const fs=require('fs'),vm=require('vm'),scope={};
    vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),scope);
    process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(scope.decodeRules)));
    """
    result = subprocess.check_output(['node', '-e', script, str(HERE/'web/resolve.js')],
                                     input=json.dumps(wires).encode())
    assert json.loads(result) == expected and saved > 0
    return len(wires), saved


if __name__ == '__main__':
    check([dict(book='trial', entries=['@abcd 🌱 ~99 “é”\n' * 50, '@' * 99]),
           dict(book='trial', entries=['short']),
           dict(book='trial', entries=['x' * (64 ** 3)])])
    path = Path(sys.argv[1])/'explore/senses'
    cases = []
    for file in sorted(path.glob('evidence-*.json')):
        row = json.loads(file.read_bytes())
        if 'evidenceWire' in row:
            row.update(decode_rules(row.pop('evidenceWire')))
        cases.append(row)
    assert len(cases) >= 5
    print('Evidence packets compressed and bytes saved:', *check(cases))
