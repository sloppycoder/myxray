"""
Find the AWS region with the lowest, most stable latency from your location.
Run this multiple times throughout the day for the most reliable result.
"""

import socket
import statistics
import time

# Region name -> AWS endpoint to test against
REGIONS = {
    "Tokyo": "ec2.ap-northeast-1.amazonaws.com",
    "Osaka": "ec2.ap-northeast-3.amazonaws.com",
    "Seoul": "ec2.ap-northeast-2.amazonaws.com",
    "Singapore": "ec2.ap-southeast-1.amazonaws.com",
    "Malaysia": "ec2.ap-southeast-5.amazonaws.com",
    "HongKong": "ec2.ap-east-1.amazonaws.com",
}

PORT = 443
SAMPLES = 15  # more samples = more reliable, but slower to run


def time_one_connection(host, port):
    start = time.perf_counter()
    try:
        sock = socket.create_connection((host, port), timeout=5)
        sock.close()
        return time.perf_counter() - start
    except OSError:
        return None


def test_region(host):
    results = []
    for _ in range(SAMPLES):
        t = time_one_connection(host, PORT)
        if t is not None:
            results.append(t * 1000)  # convert to ms
        time.sleep(0.2)
    return results


def main():
    print(f"Testing {SAMPLES} connections per region, please wait...\n")
    scores = []

    for city, host in REGIONS.items():
        times = test_region(host)
        if not times:
            print(f"{city:<10} FAILED - could not connect")
            continue
        avg = statistics.mean(times)
        stdev = statistics.stdev(times) if len(times) > 1 else 0
        scores.append((city, avg, stdev))
        print(f"{city:<10} avg: {avg:6.1f}ms   stability(±): {stdev:5.1f}ms")

    # Rank by average latency, lowest first
    scores.sort(key=lambda x: x[1])

    print("\n--- Ranking (best first) ---")
    for rank, (city, avg, stdev) in enumerate(scores, start=1):
        print(f"{rank}. {city:<10} {avg:.1f}ms avg  (±{stdev:.1f}ms)")

    print(f"\nBest region right now: {scores[0][0]}")


if __name__ == "__main__":
    main()
