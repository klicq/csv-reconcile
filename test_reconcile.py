from io import StringIO
from unittest import TestCase

from reconcile import compare, load


class Snapshots(TestCase):
    def test_diff(self):
        a = StringIO("id,v\n01,a\n02,b")
        b = StringIO("v,id\nx,03\nc,01")
        out = compare(a, b, ["id"])
        self.assertEqual(out["added"][0]["id"], "03")
        self.assertEqual(out["removed"][0]["id"], "02")
        self.assertEqual(out["changed"][0]["fields"]["v"], {"from": "a", "to": "c"})

    def test_composite_key(self):
        text = 'id,shop,v\n1,a,"2,3"\n1,b,5'
        self.assertFalse(any(compare(StringIO(text), StringIO(text), ["id", "shop"]).values()))

    def test_invalid_rows(self):
        for data in ["id\n1\n1", "id,x\n1", "id,id\n1,2", "id,v\n,2"]:
            with self.assertRaises(ValueError):
                load(StringIO(data), ["id"])
