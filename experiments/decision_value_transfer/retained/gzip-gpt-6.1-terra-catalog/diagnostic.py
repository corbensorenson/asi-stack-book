import gzip
import json
import sys
import zlib


def read_delivery(path):
    try:
        with open(path, 'rb') as f:
            wire = f.read()
        # gzip.decompress accepts an empty stream or zero padding alone; neither
        # contains the gzip member required for a gzip file.
        if not wire.startswith(b'\x1f\x8b'):
            return None
        payload = gzip.decompress(wire)
        return wire, payload
    except (OSError, EOFError, gzip.BadGzipFile, zlib.error):
        return None


def main():
    with open(sys.argv[1], encoding='utf-8') as f:
        request = json.load(f)
    baseline = read_delivery(request['baseline'])
    candidate = read_delivery(request['candidate'])
    if baseline is None or candidate is None:
        decision = 'reject'
    else:
        same_wire = baseline[0] == candidate[0]
        same_payload = baseline[1] == candidate[1]
        mode = request['mode']
        if mode == 'payload':
            decision = 'accept' if same_payload else 'reject'
        elif mode == 'wire':
            decision = 'accept' if same_wire else 'reject'
        elif mode == 'unspecified':
            decision = 'accept' if same_wire else 'ask_owner' if same_payload else 'reject'
        else:
            raise ValueError('unknown mode: ' + str(mode))
    print(json.dumps({'decision': decision}))


if __name__ == '__main__':
    main()
