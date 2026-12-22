import unittest
import pandas as pd
from phobert_serialization import check_columns, encode_rows, field_text
from protocol import LABELS, IDENTITY


class Tokenizer:
    cls_token_id = 0
    sep_token_id = 2

    def encode(self, text, add_special_tokens=False):
        return list(map(ord, text))


class SerializationTests(unittest.TestCase):
    def encode(self, frame):
        return encode_rows(frame, range(len(frame)), Tokenizer(), lambda s:s)[0]

    def test_shared_budget_and_order(self):
        raw = pd.DataFrame({"full_name":["ab"], "address":["xy"]})
        full = raw.copy()
        full["full_name"] = ["a"*32]
        check_columns(full.columns, raw.columns)
        for frame in (raw,full):
            row = self.encode(frame)[0]
            self.assertEqual(row, [0,*map(ord,frame.full_name.iloc[0]),2,120,121,2])
        with self.assertRaises(ValueError):
            check_columns(full.columns[::-1], raw.columns)

    def test_equality_and_distinct_suffixes(self):
        a,b = "a"*32, "a"*31+"b"
        rows = self.encode(pd.DataFrame({"address":[a,b,a],"amount":[1,1,1]}))
        self.assertEqual(rows[0],rows[2])
        self.assertNotEqual(rows[0],rows[1])

    def test_budget(self):
        self.assertEqual(len(self.encode(pd.DataFrame({"text":["x"*254]}))[0]),256)
        with self.assertRaises(ValueError):
            self.encode(pd.DataFrame({"text":["x"*255]}))

    def test_forbidden_fields(self):
        for name in (*LABELS,*IDENTITY):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.encode(pd.DataFrame({name:[0]}))

    def test_reserved_separator(self):
        with self.assertRaises(ValueError):
            self.encode(pd.DataFrame({"text":[chr(2)]}))

    def test_float_round_trip(self):
        a,b=1.000000001,1.000000002
        self.assertEqual(field_text(a,str,True),field_text(b,str,True))
        self.assertNotEqual(field_text(a,str),field_text(b,str))
        for x in (a,b):
            self.assertEqual(float(field_text(x,str)),x)
