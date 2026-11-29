"""Price a perfectly overlapping, stable one-wave workload using the same body accounting."""
import csv
import sys

from run import current, response


def main():
    fallback_bytes = len(b"unavailable")
    success_bytes = len(response(current(0, None, 2)))
    columns = ("callers", "direct_cache_groups", "direct_requests", "gateway_requests",
               "direct_body_bytes", "gateway_body_bytes", "gateway_lower_work")
    writer = csv.DictWriter(sys.stdout, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for callers in (1, 2, 4, 8, 16, 32):
        for groups in sorted({1, 2} & set(range(1, callers + 1)) | {callers}):
            direct_requests, gateway_requests = 2 * groups, callers + 2
            direct_bytes = groups * (fallback_bytes + success_bytes)
            gateway_bytes = fallback_bytes + (callers + 1) * success_bytes
            writer.writerow(dict(callers=callers, direct_cache_groups=groups,
                                 direct_requests=direct_requests, gateway_requests=gateway_requests,
                                 direct_body_bytes=direct_bytes, gateway_body_bytes=gateway_bytes,
                                 gateway_lower_work=int(gateway_requests <= direct_requests
                                                        and gateway_bytes <= direct_bytes
                                                        and (gateway_requests < direct_requests
                                                             or gateway_bytes < direct_bytes))))


if __name__ == "__main__":
    main()
