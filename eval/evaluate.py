import json, statistics

def evaluate():
    r = json.load(open("tests/test_results.json"))
    times = [x["time_s"] for x in r]
    print("Queries:", len(r))
    print("Mean latency (s):", statistics.mean(times))
    print("Median latency (s):", statistics.median(times))
    print("Min:", min(times), "Max:", max(times))

if __name__ == "__main__":
    evaluate()
