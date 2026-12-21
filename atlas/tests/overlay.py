"""Project the current resolver over the verified, unmodified v4 records."""
from pathlib import Path
import sys,shutil,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from assemble import HERE,read,save,addresses
src,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True)
for f in src.iterdir():
    if f.name!='explore' and not (out/f.name).exists():(out/f.name).symlink_to(f.resolve())
out=out/'explore'
shutil.copytree(src/'explore',out,dirs_exist_ok=True)
for asset in ['search.js','resolve.js']:shutil.copy(HERE/'web'/asset,out)
page=out/'search/index.html'
page.write_text(page.read_text().replace('<script defer src="/explore/search.js">','<script defer src="/explore/resolve.js"></script><script defer src="/explore/search.js">'))
book=read(src/'agent-index.json')['source_commit']
save(out/'calculator.json',dict(read(out/'calculator.json'),book=book))
addresses.install(out,save,book)
api='\n'.join(p.read_text() for p in [out/'calculator.js',out/'resolve.js',HERE/'edge/tools.js'])
(out/'tools.js').write_text(api)
(out/'research.cjs').write_text(api+(HERE/'edge/cli.cjs').read_text())
