import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.controller import Controller
import json, time


def main():
    ctrl = Controller()
    ctrl.setup()
    with open("tests/test_queries.json") as f: queries = json.load(f)
    results = []
    for q in queries:
        t0 = time.time()
        trace = ctrl.handle_query(q)
        t1 = time.time()
        print("Q:", q)
        print("Answer:", trace["final_answer"])
        print("Total time (s):", round(trace["total_time_s"],3))
        print("-"*40)
        results.append({"query":q, "time_s":trace["total_time_s"], "final_answer": trace["final_answer"]})
    with open("tests/test_results.json","w",encoding="utf-8") as f:
        json.dump(results,f,indent=2)
if __name__ == "__main__":
    main()
