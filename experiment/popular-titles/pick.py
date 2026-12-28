"""Titles to requests, then the 50. python3 pick.py titles | python3 pick.py choose"""
import html, json, re, sys
Q = [q for p in range(1, 6) for q in json.load(open(f"page{p}.json"))["items"]]
def request(title):
    """Only fixed patterns come off: the question's opening, "in/using/with JavaScript", the question mark."""
    t = html.unescape(title).strip()
    t = re.sub(r"^how (?:do i|do you|can i|can you|to)\s+", "", t, flags=re.I)
    t = re.sub(r"[\s,]*\(?\b(?:in|using|with) (?:plain |pure |vanilla )?javascript\b\)?", "", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip(" ?").strip()
if __name__ == "__main__":
    rows, seen = [], set()
    for q in Q:
        r = request(q["title"])
        if r.lower() in seen: continue
        seen.add(r.lower()); o = q.get("owner", {})
        rows.append({"id": q["question_id"], "request": r, "title": html.unescape(q["title"]), "votes": q["score"], "link": q["link"], "author": html.unescape(o.get("display_name", "")), "author_link": o.get("link"), "license": q.get("content_license")})
    if sys.argv[1] == "titles":
        assert request("How can I validate an email address in JavaScript?") == "validate an email address" and request("How do I remove a property from a JavaScript object?") == "remove a property from a JavaScript object"
        json.dump(rows, open("titles.json", "w"), indent=1, ensure_ascii=False); open("titles.txt", "w").write("".join(f"{r['id']}\t{r['request']}\n" for r in rows)); print(len(rows), "titles;", sum(not r["license"] for r in rows), "without a licence field")
    else:
        yes = [set(json.load(open(f))) for f in ("marks-a.json", "marks-b.json")]; both = yes[0] & yes[1]; ids = {r["id"] for r in rows}
        assert yes[0] <= ids and yes[1] <= ids, "a mark for a title that isn't in the list"
        T = [r for r in rows if r["id"] in both][:50]; json.dump(T, open("requests.json", "w"), indent=1, ensure_ascii=False)
        print("yes from a, b, both:", len(yes[0]), len(yes[1]), len(both), "| taken:", len(T), "| agree on", sum((r["id"] in yes[0]) == (r["id"] in yes[1]) for r in rows), "of", len(rows), "| last one has", T[-1]["votes"], "votes")
