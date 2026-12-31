"""Nghiên cứu mở rộng: dùng cProfile và pstats phân tích slow_ranks và fast_ranks với 3.000 tài xế."""
import cProfile
import pstats
import random
from xep_hang_tai_xe import slow_ranks, fast_ranks


def profile_function(label, func, counts):
    print(f"\n=== {label} (n={len(counts)}) ===")
    profiler = cProfile.Profile()
    profiler.enable()
    func(counts)
    profiler.disable()
    stats = pstats.Stats(profiler).sort_stats("tottime")
    stats.print_stats(10)


def main():
    rng = random.Random(24)
    counts = [rng.randint(0, 2000) for _ in range(3000)]
    profile_function("slow_ranks", slow_ranks, counts)
    profile_function("fast_ranks", fast_ranks, counts)


if __name__ == "__main__":
    main()
