"""Lossless page-indexed backoff counts. Only requested rows are decoded at serve time."""
from bisect import bisect_right
from collections import OrderedDict
import mmap
from pathlib import Path
import struct

from byte_copy import copy_weight, suffix_prediction

MAGIC = b'ULPCNT01'
HEADER = struct.Struct('<8sII256I')
ENTRY = struct.Struct('<QI')


def varint(data, pos):
    value = shift = 0
    while True:
        byte = data[pos]
        pos += 1
        value |= (byte & 127) << shift
        if byte < 128:
            return value, pos
        shift += 7


class PagedPredictor:
    def __init__(self, path):
        with Path(path).open('rb') as f:
            self.data = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        magic, count, self.page_rows, *uni = HEADER.unpack_from(self.data)
        if magic != MAGIC:
            raise ValueError('Unknown count packet')
        self.unigram = [(f+.5)/(sum(uni)+128) for f in uni]
        self.starts, self.offsets = zip(*(ENTRY.unpack_from(self.data,HEADER.size+i*ENTRY.size) for i in range(count)))
        self.cache = OrderedDict()

    def row(self, key):
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        page = bisect_right(self.starts,key)-1
        result = None
        if page >= 0:
            current = self.starts[page]
            pos = self.offsets[page]
            end = self.offsets[page+1] if page+1<len(self.starts) else len(self.data)
            while pos < end:
                delta,pos = varint(self.data,pos)
                size,pos = varint(self.data,pos)
                current += delta
                if current >= key:
                    if current == key:
                        stop = pos+size
                        entries = []
                        while pos < stop:
                            label = self.data[pos]
                            freq,pos = varint(self.data,pos+1)
                            entries.append((label,freq))
                        result = entries,len(entries),sum(f for _,f in entries)
                    break
                pos += size
        self.cache[key] = result
        if len(self.cache)>64:
            self.cache.popitem(last=False)
        return result

    def rows(self, local):
        context=0
        for n,byte in enumerate(reversed(local[-5:]),1):
            context |= byte << (8*(n-1))
            record=self.row((1 << (8*n)) | context)
            if record is not None:
                yield record

    def predict(self, history, local, strength=1., copy=True):
        # Defer common scale factors and apply sparse row contributions once.
        rows=list(self.rows(local))
        scale=1.
        adjustments=[]
        for entries,fan,total in reversed(rows):
            denom=total+strength*fan
            adjustments.append((entries,scale/denom))
            scale *= strength*fan/denom
        p=[v*scale for v in self.unigram]
        for entries,weight in adjustments:
            for b,f in entries:
                p[b]+=weight*f
        if copy:
            b,n=suffix_prediction(history)
            if n:
                w=copy_weight(n)
                p=[v*(1-w) for v in p]
                p[b]+=w
        return p

    def generate(self, prompt, count):
        if not prompt:
            raise ValueError('Empty prompt')
        raw=bytearray(prompt)
        for _ in range(count):
            n=(len(raw)-1)%64+1
            p=self.predict(bytes(raw[-256:]),raw[-n:])
            raw.append(max(range(256),key=p.__getitem__))
        return bytes(raw[len(prompt):])
