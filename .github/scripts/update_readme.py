import os
import re
import urllib.request
import json

REPO_URL = "https://github.com/Sashank07331/DSA-leetcode/tree/main"
GRAPHQL_URL = "https://leetcode.com/graphql"

def fetch_problem_meta(slug):
    query = """
    query questionData($titleSlug: String!) {
      question(titleSlug: $titleSlug) {
        questionFrontendId
        title
        difficulty
        topicTags {
          name
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"titleSlug": slug}}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            q = data.get("data", {}).get("question")
            if q:
                tags = [t["name"] for t in q.get("topicTags", [])] or ["Uncategorized"]
                return q["questionFrontendId"], q["title"], q["difficulty"], tags
    except Exception:
        pass
    return None, slug.replace("-", " ").title(), "Unknown", ["Uncategorized"]

def main():
    folders = [
        d for d in os.listdir(".")
        if os.path.isdir(d) and not d.startswith(".") and re.match(r"^\d+-", d)
    ]
    folders.sort(key=lambda x: int(x.split("-")[0]))

    topics_map = {}
    total_solved = len(folders)

    for folder in folders:
        parts = folder.split("-", 1)
        num_str, slug = parts[0], parts[1]
        qid, title, difficulty, tags = fetch_problem_meta(slug)
        display_id = qid or num_str

        # Detect language file inside folder
        files = os.listdir(folder)
        code_file = next((f for f in files if f.lower() != "readme.md"), "")
        lang = os.path.splitext(code_file)[1].lstrip(".").upper() if code_file else "CODE"

        entry = {
            "id": int(display_id) if display_id.isdigit() else 999999,
            "display_id": display_id,
            "title": title,
            "difficulty": difficulty,
            "lang": lang,
            "link": f"{REPO_URL}/{folder}"
        }

        for tag in tags:
            topics_map.setdefault(tag, []).append(entry)

    lines = [
        "# 🧠 DSA & LeetCode Solutions",
        "",
        f"Automated repository of my accepted LeetCode solutions ([**@sashank99**](https://leetcode.com/u/sashank99)), automatically categorized by Data Structure & Algorithm topic.",
        "",
        f"**Total Problems Solved:** `{total_solved}`",
        "",
        "---",
        "",
        "## 📑 Table of Contents",
        ""
    ]

    sorted_topics = sorted(topics_map.keys())
    for topic in sorted_topics:
        anchor = re.sub(r"[^a-z0-9 -]", "", topic.lower()).replace(" ", "-")
        lines.append(f"- [{topic}](#{anchor}) (`{len(topics_map[topic])}`)")

    lines.append("")
    lines.append("---")

    for topic in sorted_topics:
        lines.append("")
        lines.append(f"## {topic}")
        lines.append("")
        lines.append("| # | Problem | Difficulty | Language | Solution |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for item in sorted(topics_map[topic], key=lambda x: x["id"]):
            diff_badge = {
                "Easy": "🟢 Easy",
                "Medium": "🟡 Medium",
                "Hard": "🔴 Hard"
            }.get(item["difficulty"], item["difficulty"])
            lines.append(
                f"| {item['display_id']} | {item['title']} | {diff_badge} | `{item['lang']}` | [Code]({item['link']}) |"
            )

    with open("README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
