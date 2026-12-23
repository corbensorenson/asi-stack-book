"""Local cost review for an owner-only release. Never changes a provider setting.

Rate source reviewed 23 December 2026
https://learn.chatgpt.com/docs/sites/usage-and-cost
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path

# Stop preparing native deployments before the announced end of free hosting.
# No provider spending control has been verified. A successful local build does
# not entitle a user to change the hosted audience.
REVIEW_BY = datetime.date(2027, 1, 30)


def check_staging(config, date=None):
    today = date or datetime.datetime.now(datetime.timezone.utc).date()
    if today >= REVIEW_BY:
        raise ValueError('Hosting review required. Use the local reader until zero overage is guaranteed.')
    if set(config) - {'project_id','r2','capabilities'} or config.get('r2') != 'BUCKET' or config.get('capabilities') != ['mcp']:
        raise ValueError('Unexpected hosted resources. Review storage and capabilities before staging.')


def plan(stores, requests):
    if type(requests) is not int or requests < 0:
        raise ValueError('Enter a nonnegative request count')
    sizes = {}
    for store in stores:
        edition = json.loads((store/'edition.json').read_bytes())
        for key in edition['blocks']:
            if len(key) != 64 or set(key)-set('0123456789abcdef'):
                raise ValueError('Unexpected block address')
            data = (store/key).read_bytes()
            if hashlib.sha256(data).hexdigest() != key:
                raise ValueError('Damaged release')
            sizes[key] = len(data)
    if not sizes:
        raise ValueError('Missing release')
    size = sum(sizes.values())
    # Planning arithmetic only. Stored files not in these manifests, past
    # deployments and other Sites are outside the estimate.
    return dict(known_bytes=size, distinct_blocks=len(sizes), requests=requests,
                estimated_monthly_credits=round(25 + 3.75*size/2**30 + 15*requests/100000, 3),
                additional_spending_allowed=0, provider_cutoff_verified=False,
                public_release='HOLD', local_reading='offline',
                scope='One storage-enabled Site and the supplied packs. Excludes unknown account usage.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stores', nargs='+', type=Path)
    parser.add_argument('--requests', type=int, required=True)
    opts = parser.parse_args()
    print(json.dumps(plan(opts.stores, opts.requests), indent=2))
