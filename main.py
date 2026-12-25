"""Exact set cover benchmark solver (bitmask branch and bound)."""
import sys
sys.setrecursionlimit(10000)


def minimum_cover(U, masks):
    full = (1 << U) - 1
    masks = sorted({m for m in masks if m}, key=lambda m: -bin(m).count("1"))
    keep = []
    for m in masks:
        if not any(m | k == k for k in keep):
            keep.append(m)
    masks = keep
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # greedy solution seeds the bound
    covered, greedy = 0, 0
    while covered != full:
        covered |= max(masks, key=lambda m: bin(m & ~covered).count("1"))
        greedy += 1
    best = [greedy]
    by_elem = [[] for _ in range(U)]
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            by_elem[b.bit_length() - 1].append(m)
            mm ^= b
    max_size = max(bin(m).count("1") for m in masks)

    def search(covered, chosen):
        if covered == full:
            best[0] = min(best[0], chosen)
            return
        unc = full & ~covered
        if chosen + (-(-bin(unc).count("1") // max_size)) >= best[0]:
            return
        pick_opts = None
        mm = unc
        while mm:
            b = mm & -mm
            opts = by_elem[b.bit_length() - 1]
            if pick_opts is None or len(opts) < len(pick_opts):
                pick_opts = opts
                if len(opts) <= 1:
                    break
            mm ^= b
        for m in sorted(pick_opts, key=lambda m: -bin(m & unc).count("1")):
            search(covered | m, chosen + 1)

    search(0, 0)
    return best[0]


def main():
    data = list(map(int, sys.stdin.read().split()))
    if not data:
        return
    pos = 1
    out = []
    for _ in range(data[0]):
        U, M = data[pos], data[pos + 1]
        pos += 2
        masks = []
        for _ in range(M):
            k = data[pos]; pos += 1
            mask = 0
            for e in data[pos:pos + k]:
                mask |= 1 << e
            pos += k
            masks.append(mask)
        out.append(str(minimum_cover(U, masks)))
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main()
