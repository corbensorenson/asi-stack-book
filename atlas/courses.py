"""Keep the course order and all teaching text in the published syllabi."""
from functools import lru_cache
from html import escape
import re


@lru_cache(None)
def lessons(src, course):
    guide=(src/course/'guide.html').read_text().split('<main',1)[1]
    urls=re.findall(fr'<td><a href="\.\./({course}/[a-z0-9-]+\.html)">',guide)
    if set(urls)!={f.relative_to(src).as_posix() for f in (src/course).glob('*.html') if f.name!='guide.html'}:
        raise ValueError('Check the lesson sequence '+course)
    return list(dict.fromkeys(urls))


def insert(src,path,doc):
    course=path.split('/')[0]
    if course not in ('training','inference'):return doc
    items=lessons(src,course)
    guide=path.endswith('/guide.html')
    i=0 if guide else items.index(path)+1
    train=course=='training'
    help_link='/training/how-neural-networks-learn.html#why-a-correct-step-can-still-fail' if train else '/inference/guide.html#inference-troubleshooting'
    final='ticket-choice' if train else 'journey-capstone'
    header=f'''<nav class="u-course" aria-label="{course.title()} course" data-course="{course}" data-page="/{path}" data-lessons="{escape(' '.join('/'+k for k in items))}">
<a href="/{course}/guide.html">{course.title()} syllabus</a> · {'Start here' if guide else f'Lesson {i} of {len(items)}'} · <a href="/{items[-1]}#{final}">Capstone</a>
<p>Read and predict here. Replaying the <a href="/experiments/course_lab/course-lab-v1.zip">offline lab</a> requires a terminal and Python 3.12. Extract it and run <code>python3 -ISB check.py</code> beside the README.</p>
<p class="course-state" role="status"></p></nav>'''
    end=f'''<nav class="u-course" aria-label="Lesson actions">
<a href="{help_link}">Where I went wrong</a> · <a href="/explore/train/">Return to the puzzle</a> · <a href="/#contents">Book contents</a>
<p><button hidden id="course-done">Mark lesson complete</button> '''
    if i<len(items):
        end+=f'<a href="/{items[i]}">{"Start" if guide else "Next lesson"}</a>'
    else:
        end+='<a href="/explore/paths/">Try an independent calculation</a>'
    end+='</p></nav><script src="/explore/course.js" defer></script>'
    doc,n=re.subn(r'(<header id="title-block-header".*?</header>)',lambda m:m[1]+header,doc,count=1,flags=re.S)
    if not n:raise ValueError(path)
    return doc.replace('</main>',end+'</main>',1)
