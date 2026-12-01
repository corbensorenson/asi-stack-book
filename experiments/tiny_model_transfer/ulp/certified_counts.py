"""Exact top-byte selection using the maximum probability mass left in backoff."""
from byte_copy import copy_weight, suffix_prediction
from random_access_counts import PagedPredictor


class CertifiedPredictor(PagedPredictor):
    def best_byte(self,history,local):
        copied,length=suffix_prediction(history)
        w=copy_weight(length)
        if w>.5:
            return copied
        for n in range(min(5,len(local)),0,-1):
            key=(1 << (8*n)) | int.from_bytes(local[-n:],'big')
            record=self.row(key)
            if record is None:
                continue
            entries,fan,total=record
            bonus=w*(total+fan)/(1-w)
            best=-1.;second=0.;winner=0;seen=False
            for b,f in entries:
                if b==copied:
                    f+=bonus;seen=True
                if f>best:
                    best,second,winner=f,best,b
                elif f>second:
                    second=f
            if not seen:
                if bonus>best:
                    best,second,winner=bonus,best,copied
                else:
                    second=max(second,bonus)
            if best-max(0.,second)>fan+1e-10:
                return winner
            break
        p=self.predict(history,local)
        return max(range(256),key=p.__getitem__)

    def generate(self,prompt,count):
        if not prompt:
            raise ValueError('Empty prompt')
        raw=bytearray(prompt)
        for _ in range(count):
            n=(len(raw)-1)%64+1
            raw.append(self.best_byte(bytes(raw[-256:]),raw[-n:]))
        return bytes(raw[len(prompt):])
