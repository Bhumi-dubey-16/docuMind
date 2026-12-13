import copy
import re
import sys
import time
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

BASE = "https://handbook.gitlab.com/handbook/"

# Pages of the GitLab handbook, grouped by topic (path after BASE).
PAGES = [
    # remote work
    "company/culture/all-remote/meetings/",
    "company/culture/all-remote/non-linear-workday/",
    "company/culture/all-remote/handbook-first/",
    "company/culture/all-remote/informal-communication/",
    "company/culture/all-remote/live-doc-meetings/",
    # hiring
    "engineering/workflow/hiring/",
    "engineering/workflow/hiring/generalist-hiring/",
    "engineering/workflow/development-processes/talent-assessment/",
    # engineering
    "engineering/workflow/code-review/",
    "engineering/workflow/reviewer-values/",
    "engineering/workflow/root-cause-analysis/",
    "engineering/infrastructure-platforms/incident-management/on-call/",
    "engineering/devops/oncall/understanding-the-basics/",
    # security
    "engineering/infrastructure-platforms/network-security/",
    "security/security-operations/sirt/",
    "security/product-security/data-security/",
    "security/corporate/support",
    # people and leave
    "total-rewards/benefits/modern-health/",
    "total-rewards/stock-options/",
    "people-group/time-off-and-absence/time-off-types/",
    "total-rewards/benefits/parental-leave-toolkit/",
    "people-group/anti-harassment/",
    # finance
    "finance/expenses/",
    "finance/accounts-payable/",
    "finance/procurement/",
    # product
    "product/product-principles/",
    "company/working-groups/issue-prioritization-framework/",
    "company/working-groups/cross-functional-prioritization/",
    "company/working-groups/product-development-flow/",
    # culture
    "company/operating-principles/",
    "company/operating-principles/ownership-mindset/",
    "company/mission/",
    "company/culture/inclusion/unconscious-bias/",
]

OUT = Path("docs")
HEADINGS = {f"h{n}": "#" * n for n in range(1, 7)}


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def to_markdown(main):
    for tag in main.find_all(["script", "style", "nav", "button", "svg"]):
        tag.decompose()
    lines = []
    for el in main.find_all(list(HEADINGS) + ["p", "li", "pre", "tr"]):
        if el.name == "p" and el.find_parent(["li", "td", "th"]):
            continue
        if el.name in HEADINGS:
            text = clean(el.get_text(" "))
            if text:
                lines += ["", f"{HEADINGS[el.name]} {text}", ""]
        elif el.name == "li":
            own = copy.copy(el)
            for nested in own.find_all(["ul", "ol"]):
                nested.decompose()
            text = clean(own.get_text(" "))
            if text:
                lines.append(f"- {text}")
        elif el.name == "pre":
            lines += ["", el.get_text().strip(), ""]
        elif el.name == "tr":
            cells = [clean(c.get_text(" ")) for c in el.find_all(["th", "td"])]
            if any(cells):
                lines.append(" | ".join(cells))
        else:
            text = clean(el.get_text(" "))
            if text:
                lines += ["", text, ""]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "documind-fetch/0.1"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for path in PAGES:
        url = BASE + path
        name = path.strip("/").replace("/", "__") + ".md"
        try:
            soup = BeautifulSoup(fetch(url), "html.parser")
            main = soup.select_one("div.td-content") or soup.find("main")
            body = to_markdown(main)
        except Exception as error:
            print("FAILED", url, error)
            continue
        header = f"Source: {url}\nLicense: CC BY-SA 4.0, GitLab handbook\n\n"
        (OUT / name).write_text(header + body + "\n", encoding="utf-8")
        print(f"{len(body):>7} chars  {name}")
        time.sleep(1)
