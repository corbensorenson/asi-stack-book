"""A descriptor must bind the same source inputs before and after rendering."""
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import candidate


def reject(revision,inputs):
    try:
        candidate.confirm_inputs(revision,inputs)
    except ValueError:
        return
    raise AssertionError('Accepted a changed checkout')


with tempfile.TemporaryDirectory() as tmp, patch.object(candidate,'HERE',Path(tmp)):
    root=Path(tmp)
    src=root/'source.py'
    src.write_text('first')
    with patch.object(candidate,'git',side_effect=lambda op,*args:'pinned' if op=='rev-parse' else ''):
        start=candidate.adapter_snapshot('pinned')
        assert start=={'source.py':candidate.identity(src)}
        candidate.confirm_inputs('pinned',start)
        reject('other',start)
        extra=root/'notes.md'
        extra.write_text('appended while rendering')
        reject('pinned',start)
        extra.unlink()
        src.write_text('second')
        reject('pinned',start)
        src.unlink()
        reject('pinned',start)
    with patch.object(candidate,'git',side_effect=['pinned',' M source.py']):
        reject('pinned',{})
print('Stable source accepted. Changed revision, dirty tree, added, altered and missing inputs rejected.')
