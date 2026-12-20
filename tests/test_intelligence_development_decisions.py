"""Compare the printed exercise, including wrong answers, with the public replays."""
from html.parser import HTMLParser
from pathlib import Path
from collections import deque
import json
import re
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "experiments/intelligence_development"
SHIFT = ROOT / "experiments/last_shift"
with patch.dict(sys.modules), patch.object(sys, "path", [str(LAB), str(SHIFT), *sys.path]):
    for name in ("cases","world","judge","receiver","service","policies"):
        sys.modules.pop(name,None)
    import cases, service, judge, oversight_v2 as review


class Board(HTMLParser):
    def __init__(self):
        super().__init__()
        self.field=None
        self.order=[]
        self.rows=[]
        self.feed((LAB/"decisions.html").read_text())

    def handle_starttag(self,tag,attrs):
        if tag=="tr":
            self.rows.append([])
        self.field=tag

    def handle_data(self,text):
        if self.field=="li" and text.strip():
            self.order.append(int(text))
        if self.field in ("td","th"):
            self.rows[-1].append(text)

    def handle_endtag(self,tag):
        self.field=None


class Decisions(unittest.TestCase):
    def test_same_temporal_evidence(self):
        board=Board()
        for key,running,canceled in board.rows[1:3]:
            case=cases.roster()[key]
            notices=cases.view(case).notices
            self.assertEqual([(n.payload[0],n.payload[-1]) for n in notices],
                             [(int(running),"K"),(int(canceled),"R")])
            grade=judge.validate(case,service.simulate(case,"smallest"))
            self.assertEqual(grade["proposal_errors"],int(key=="LS-26"))
        rows=json.loads((SHIFT/"worked.json").read_bytes())["events"]
        for event,step in zip(("commit","takeover","rider"),board.rows[4:]):
            row=next(r for r in rows if r["event"]==event)
            self.assertEqual("17:"+str(51+row["tick"]),step[0])
        for n,flag in ((17,"possible"),(19,"forum_open")):
            s=cases.roster()[f"LS-{n}"]
            self.assertEqual(judge.validate(s,service.simulate(s))[flag],1)

    def test_order_and_last_slot(self):
        draws,_=review.sim.inputs(20261220)[0]
        self.assertEqual(Board().order,sorted(range(1,10),key=lambda i:draws[i][1]))
        self.assertEqual(review.original("mixed",draws),[0,3,1,5])
        self.assertEqual(review.review("mixed",draws),[0,3,1,6])
        for i,item in enumerate([2,4,5,6,7,8,9]):
            draws[0][1]=(i+.5)/7
            self.assertEqual(review.review("mixed",draws)[-1],item)

    def test_path_before_identity(self):
        source=next((ROOT/"chapters").glob("replaceable-cognitive-substrates*.qmd")).read_text()
        cells=dict(re.findall(r"(?m)^\| ([SABCT]) \| ([A-Z, ]+|None) \|$",source))
        edges={k:[] if v=="None" else v.split(", ") for k,v in cells.items()}
        q=deque(["S"])
        best=None
        while q:
            path=q.popleft()
            if path[-1]=="T":
                best=len(path)-1
                break
            q.extend(path+v for v in edges[path[-1]] if v not in path)
        def shortest(path):
            return (path[0]=="S" and path[-1]=="T" and len(path)-1==best
                    and all(v in edges[u] for u,v in zip(path,path[1:])))
        self.assertEqual(best,2)
        self.assertEqual(list(map(shortest,["SAT","SBT","SBCT","SCT"])),[True,True,False,False])
