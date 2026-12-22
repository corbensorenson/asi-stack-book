"""The edition identifier must change when only the discovery data changes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import assemble

def check():
    paths=sorted(p.name for p in assemble.HERE.iterdir() if p.suffix in ('.json','.psv'))
    assert {'tasks.psv','selection.json','related.json','meanings.psv'}<=set(paths)
    with TemporaryDirectory() as name, patch.object(assemble,'HERE',Path(name)):
        root=Path(name)
        initial=assemble.source_id()
        missing=[]
        for path in paths:
            f=root/path
            f.write_bytes(b'A')
            first=assemble.source_id()
            f.write_bytes(b'B')
            if len({initial,first,assemble.source_id()})!=3:missing.append(path)
            f.unlink()
        assert not missing,missing
        (root/'.DS_Store').touch()
        assert assemble.source_id()==initial
    print(len(paths),'discovery and edition input files covered by frontend identity')

if __name__=='__main__':
    check()
