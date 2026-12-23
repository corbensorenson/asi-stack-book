"""Compile the standalone booking investigation from the pinned passage records."""
import json
from pathlib import Path
from html import escape
import front

VOLUME = 'procedural-memory-and-cognitive-loop-closure'
PRACTICE = '/experiments/intelligence_development/practice.zip'
SCOPE = 'Invented flexible tickets. This tests a shortcut, not its frequency in real travel.'


def install(out, book, ui):
    records = json.loads((out/'citations'/(VOLUME+'.json')).read_bytes())['records']
    source = records['booking-key']
    if source['edition'] != book or source['release'] != ui:
        raise ValueError('The booking passage belongs to another edition')
    cite = {k:source[k] for k in ('id','edition','title','packet','section','packet_sha256','follow')}
    cite['url'] = '/'+source['page']+'#'+source['heading']
    data = dict(schema='booking/1', citation=cite, scope=SCOPE,
                method=['train and day','lowest number on the day'],
                replay='python3 -ISB train_replay.py ticket.json')
    packet = json.dumps(data, sort_keys=True, ensure_ascii=False).replace('<',r'\u003c')
    page = front.shell('The train puzzle · The ASI Stack','explore/train/',f'''
    <div class="trip" id="train-puzzle">
    <p class="u-kicker">First investigation · Two minutes</p>
    <h1>Would you rebook this passenger?</h1>
    <p id="premise">Two clerks agree that a passenger on train 17 needs a new ticket. What happens if we change the number of a <em>different</em> train?</p>
    <div class="ticket"><div><span>Flexible ticket</span><strong id="ticket-day">Thursday · Train 17</strong>Printed platform B</div>
    <div><span>Ticket rule</span>Rebook a canceled train. Keep a running one. A platform change alone does not cancel a ticket.</div></div>
    <table class="board"><caption>Station notices</caption>
    <thead><tr><th>Day</th><th>Train</th><th>Platform</th><th>Status</th></tr></thead>
    <tbody><tr><td>Wednesday</td><td>17</td><td>B</td><td>Running</td></tr>
    <tr><td class="today">Thursday</td><td id="other">42</td><td>B</td><td id="other-status">Running</td></tr>
    <tr class="booked"><td class="today">Thursday</td><td>17</td><td>C</td><td id="booked-status">Canceled</td></tr></tbody></table>
    <form id="predict" hidden>
    <div class="trip-input"><label for="label">Rename train 42 to</label>
    <input type="number" name="label" required min="1" max="999" step="1" id="label" value="8" inputmode="numeric" aria-describedby="hint">
    <small id="hint">Choose 1–999, except 17 and 42.</small></div>
    <fieldset><legend>What do you predict after the change?</legend>
    <label><input type="radio" name="guess" value="same" required> Both clerks agree</label>
    <label><input type="radio" name="guess" value="different"> The clerks disagree</label></fieldset>
    <button class="run">Run both clerks</button> <button type="reset">Reset</button></form>
    <section id="outcomes" hidden aria-labelledby="result-title">
    <h2 tabindex="-1" id="result-title"></h2><p id="verdict"></p>
    <table class="board"><caption>Decision for the passenger on train 17</caption>
    <thead><tr><th>Clerk</th><th>Before</th><th>After</th></tr></thead><tbody id="decisions"></tbody></table>
    <p id="why"></p><p>{escape(SCOPE)}</p>
    <div class="trip-controls"><button id="next-day" class="run">Try Friday’s case</button><button id="again">Change the number</button></div>
    <h2>Keep your result</h2>
    <p>The shared link includes only the timetable. Your download also includes your prediction, the computed decisions and the book citation.</p>
    <div class="trip-controls"><button id="save-ticket">Save to notebook</button><button id="copy-run">Copy puzzle link</button>
    <button id="export-run">Download result</button></div>
    <p><a download href="/explore/train_replay.py">Download the offline checker</a>. In the folder containing both files, use Python 3.12 to run <code>{data['replay']}</code>.</p>
    </section>
    <p role="status" id="trip-message"></p><textarea id="manual-copy" aria-label="Copy this text" readonly hidden></textarea>
    <details id="worked"><summary>Worked answer and evidence</summary>
    <p>The passenger still holds Thursday’s 17. Clerk A matches the train and day. Clerk B always reads the lowest number that day.</p>
    <table class="board"><caption>Only the other number changes</caption><thead><tr><th>Other train</th><th>Clerk A</th><th>Clerk B</th></tr></thead>
    <tbody><tr><td>42</td><td>Rebook</td><td>Rebook</td></tr><tr><td>8</td><td>Rebook</td><td>Keep</td></tr></tbody></table>
    <p>The new 8 ran. Clerk B now leaves the passenger with a canceled ticket. On Friday reverse the statuses. Clerk B would rebook a passenger whose train ran.</p>
    <p>In a <a href="/chapters/{VOLUME}.html#booking-practice">separate retrospective check</a>, both programs got all 48 invented bookings right. Reflecting every train number left the shortcut with 40 correct.
    <a href="{PRACTICE}">Download that practice kit</a> and run <code>python3 -ISB booking_probe.py</code> after extraction.</p></details>
    <h2>Trace the rule</h2>
    <p><a href="{cite['url']}">Read “Which train was canceled?”</a> · <a href="/{cite['packet']}">Section JSON</a> · Edition <code>{book[:9]}</code></p>
    <button hidden id="cite-ticket">Copy citation</button><p role="status" id="cite-status"></p>
    <h2>What if a ticket looks right?</h2>
    <p>In a <a href="/inference/guide.html#ticket-bridge">different station exercise</a>, a trained model at seed 13 produced 27 valid tickets but reached only five correct destinations. The <a href="/inference/experimental-inference.html#journey-capstone">new inference comparison</a> used another fit and split. Limiting its output to tickets left the score at 8 of 27.</p>
    <p>The <a href="/inference/attention-and-state.html#does-order-matter">135 training journeys</a> ask a different question. Start and move counts can identify every final stop but at most 64 complete itineraries. These are limits on a training list. They cannot stand in for the 27 test tickets.</p>
    <p><a href="/reader/first-lesson.html#first-sitting">Continue the first lesson</a> · <a href="/explore/paths/#newcomer">Change who holds the ticket</a></p>
    </div>
    <script id="trip-source" type="application/json">{packet}</script>
    <script defer src="/explore/citations.js"></script><script defer src="/explore/store.js"></script><script defer src="/explore/train.js"></script>
    ''', book, ui)
    dest=out/'train'
    dest.mkdir(exist_ok=True)
    (dest/'index.html').write_text(page)
    script = (front.WEB/'train_replay.py').read_text()
    (out/'train_replay.py').write_text(script.replace('TEMPLATE = None', 'TEMPLATE = '+repr(data)))
