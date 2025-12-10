import os, json, time
from openai import OpenAI
from src.retriever import Retriever
from src.reasoner import Reasoner
from src.actor import CSVActor
from src.utils import make_log_entry, append_jsonl, time_ms, now_iso
from dotenv import load_dotenv

load_dotenv()

LOG_PATH = "trace_log.jsonl"

class Controller:
    def __init__(self, openai_api_key=None):
        client = OpenAI(api_key=openai_api_key or os.getenv("OPENAI_API_KEY"))
        self.retriever = Retriever(openai_client=client)
        self.reasoner = Reasoner(client=client, model="gpt-4o-mini", prompt_path="prompts/reasoner_v1.txt")
        self.actor = CSVActor(csv_path="data/prices.csv")

    def setup(self):
        self.retriever.build_index_from_folder("kb")

    def handle_query(self, query):
        overall_start = time.time()

        # -----------------------------
        # Step 1: RETRIEVE
        # -----------------------------
        s1 = time.time()
        ret = self.retriever.query(query, top_k=3)
        s1e = time.time()

        append_jsonl(LOG_PATH, make_log_entry(
            "Retriever", "search",
            {"query": query}, ret, s1, s1e
        ))

        # -----------------------------
        # Step 2: REASON (STRUCTURED OUTPUT)
        # -----------------------------
        s2 = time.time()
        reason_out = self.reasoner.decide(query, ret["results"], [])
        s2e = time.time()

        append_jsonl(LOG_PATH, make_log_entry(
            "Reasoner", "decide",
            {"query": query, "retrieved": ret["results"]},
            reason_out, s2, s2e
        ))

        # Parse JSON from Reasoner v1
        try:
            decision = json.loads(reason_out["decision"])
        except Exception:
            final_answer = "The agent failed to produce valid JSON. Raw output:\n" + reason_out["decision"]
            return {
        "query": query,
        "final_answer": final_answer,
        "retrieval": ret,
        "reasoner": reason_out,
        "tool_result": None,
        "total_time_s": time.time() - overall_start,
        "timestamp": now_iso()
    }


        final_answer = None
        tool_result = None

        # -----------------------------
        # Step 3: DECIDE ACTION
        # -----------------------------
        if decision["action"] == "tool":
            product = decision["product"]

            # TOOL CALL
            s3 = time.time()
            tool_result = self.actor.lookup_price(product)
            s3e = time.time()

            append_jsonl(LOG_PATH, make_log_entry(
                "Actor", "csv_lookup",
                {"product": product}, tool_result, s3, s3e
            ))

            # -----------------------------
            # Step 4: FINAL REASONING (v2)
            # -----------------------------
            s4 = time.time()
            followup_prompt = open("prompts/reasoner_v2.txt", "r", encoding="utf-8").read()

            filled = (
                followup_prompt
                .replace("<<USER_QUERY>>", query)
                .replace("<<TOOL_RESULT>>", json.dumps(tool_result))
                .replace("<<RETRIEVED_CONTEXT>>", "\n".join([r["snippet"] for r in ret["results"]]))
            )

            resp = self.reasoner.client.chat.completions.create(
                model=self.reasoner.model,
                messages=[
                    {"role": "system", "content": "You output ONLY JSON following the schema."},
                    {"role": "user", "content": filled}
                ],
                temperature=0.0,
                max_tokens=500
            )

            s4e = time.time()

            # Parse JSON final answer
            final_json = json.loads(resp.choices[0].message.content)
            final_answer = final_json["final_answer"]

            append_jsonl(LOG_PATH, make_log_entry(
                "Reasoner", "final_answer",
                {"query": query, "tool_result": tool_result},
                final_json, s4, s4e
            ))

        else:
            # Direct KB answer (no tool call)
            final_answer = decision["answer"]

        # -----------------------------
        # FINAL TRACE
        # -----------------------------
        overall_end = time.time()

        trace = {
            "query": query,
            "final_answer": final_answer,
            "retrieval": ret,
            "reasoner": reason_out,
            "tool_result": tool_result,
            "total_time_s": overall_end - overall_start,
            "timestamp": now_iso()
        }

        append_jsonl(LOG_PATH, {
            "component": "Controller",
            "action": "final_trace",
            "input": {"query": query},
            "output": trace,
            "ts": now_iso()
        })

        return trace
