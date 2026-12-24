import json
from pathlib import Path

from app.rag.store import client, search

questions = json.loads(Path("eval/questions.json").read_text(encoding="utf-8"))
hits = 0

for item in questions:
    results = search(item["question"])
    pages = [r["page"] for r in results if r["file"] == "lekl101.pdf"]
    found = item["page"] in pages
    hits += found
    print("PASS" if found else "FAIL", item["question"], "->", pages)

print(f"Hit rate @4: {hits}/{len(questions)} = {hits / len(questions):.0%}")

client.close()