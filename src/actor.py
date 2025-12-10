import pandas as pd
import time
import re

class CSVActor:
    def __init__(self, csv_path="data/prices.csv"):
        self.df = pd.read_csv(csv_path)

    def lookup_price(self, product_name: str):
        start = time.time()
        name = product_name.strip().lower()

        # 1. Try exact match (case-insensitive)
        exact = self.df[self.df['product'].str.lower() == name]
        if not exact.empty:
            row = exact.iloc[0].to_dict()
            return {"found": True, "row": row, "query": product_name, "latency_s": time.time() - start}

        # 2. Try partial phrase match
        partial = self.df[self.df['product'].str.lower().str.contains(name)]
        if not partial.empty:
            row = partial.iloc[0].to_dict()
            return {"found": True, "row": row, "query": product_name, "latency_s": time.time() - start}

        # 3. Try fuzzy: split words and check overlap
        words = name.split()
        regex = ".*" + ".*".join(words) + ".*"
        fuzzy = self.df[self.df["product"].str.lower().str.contains(regex, regex=True)]
        if not fuzzy.empty:
            row = fuzzy.iloc[0].to_dict()
            return {"found": True, "row": row, "query": product_name, "latency_s": time.time() - start}

        return {"found": False, "query": product_name, "latency_s": time.time() - start}
