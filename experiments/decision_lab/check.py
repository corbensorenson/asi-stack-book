"""Independent targets for the nine exercises. Place beside investigations.py."""
from math import isclose, log, exp
from unittest import TestCase, main
import investigations as lab


class Answers(TestCase):
    def test_correction(self):
        self.assertEqual(len(lab.DOCS),12)
        out = lab.search()
        self.assertEqual(out["literal"]["selected"], ["A","D"])
        self.assertEqual(out["clean"]["packet"], ["B","C"])
        self.assertIs(out["clean"]["citation"], True)
        for fault in ["index","rank","pack"]:
            self.assertEqual(out[fault]["answer"], "hold")
            self.assertIsNone(out[fault]["citation"])
        self.assertEqual(out["pack"]["recall"], 1)
        self.assertIs(out["answer"]["citation"], False)
        with self.assertRaises(ValueError):
            lab.retrieve("corrupt")

    def test_denominator(self):
        # Sum of squares = 16 in counts. Centering removes 8*(1/2)^2.
        for copies in (1,10,71):
            result = lab.paired(copies)
            self.assertAlmostEqual(result["clustered"]**2,(16-2)/7/8/100)
            self.assertEqual((result["n"],result["flips"],result["planned"]),(8,120,71))
        self.assertLess(lab.paired(10)["naive"],.015)
        with self.assertRaises(ValueError):
            lab.paired(0)

    def test_forecast(self):
        out = lab.reliability()
        for actual, expected in zip(out["brier"],[91/400,3/16,17/50,1/4],strict=True):
            self.assertAlmostEqual(actual,expected)
        self.assertEqual(out["sets"],[[0],[0,1],[1]])
        self.assertEqual(out["review"], ("notice",2))

    def test_rivals(self):
        out = lab.rivals()
        self.assertEqual([out[k]["cost"] for k in ("constant","logistic","tree","leak")],
                         [12,6,4,0])
        self.assertAlmostEqual(out["tree"]["brier"], (15+31**2)/(32**2*18))
        self.assertIsNone(out["constant"]["precision"])
        self.assertAlmostEqual(out["logistic"]["precision"],.5)

    def test_rail(self):
        out = lab.plans()
        self.assertEqual([r[1] for r in out["routes"]],[9,4,4,9,7,7])
        self.assertEqual(out["permitted"],2.5)
        self.assertTrue(isclose(out["td"],2.3))
        with self.assertRaises(ValueError):
            lab.track("unknown")

    def test_assignment(self):
        raw,adjusted,weights = lab.review()
        self.assertAlmostEqual(raw[0]-raw[1],-.3)
        self.assertAlmostEqual(adjusted[0]-adjusted[1],.1)
        self.assertAlmostEqual((9*weights[0]+36*weights[1])/200,.65)
        self.assertIsNone(lab.review(True)[1])

    def test_sign(self):
        _,loss,rows = lab.signs()
        self.assertAlmostEqual(loss,log(1+exp(-.5)))
        self.assertEqual([r["publish"] for r in rows],[True,False,False,False,True])
        self.assertIsNone(rows[1]["read"])

    def test_intervention(self):
        sites,lower = lab.patch()
        self.assertAlmostEqual(lower**4,.025)
        self.assertEqual(sites[1],(4,0,2))
        self.assertEqual(sites[0],(0,0,0))
        self.assertAlmostEqual(sites[3][2],-.1)
        self.assertTrue(all(other==0 for _,other,_ in sites.values()))

    def test_reverse(self):
        grid,stream = lab.generate()
        self.assertTrue(stream)
        self.assertEqual([r[2] for r in grid],[0,10,11,9,13,14,15,15,15])
        for x,y in zip(lab.draw(3,1,1),lab.draw(3,16,1),strict=True):
            self.assertAlmostEqual(x,y)
        with self.assertRaises(ValueError):
            lab.draw(0,0,1)


if __name__ == "__main__":
    main()

