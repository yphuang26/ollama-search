import time
from concurrent.futures import ThreadPoolExecutor

import trafilatura
from ddgs import DDGS

QUERY = "Python 程式語言最新版本功能"
NUM_RESULTS = 3


def fetch_content(url: str) -> str:
    try:
        downloaded = trafilatura.fetch_url(url)
        if downloaded:
            content = trafilatura.extract(downloaded)
            return content[:3000] if content else ""
    except Exception:
        pass
    return ""


def get_urls(query: str) -> list[dict]:
    with DDGS() as ddgs:
        return list(ddgs.text(query, max_results=NUM_RESULTS))


# --- 取得測試用的 URLs ---
print(f"搜尋：{QUERY}")
results = get_urls(QUERY)
urls = [(r.get("href", ""), r.get("title", "")) for r in results]
print(f"找到 {len(urls)} 個 URL：")
for title, url in [(r[1], r[0]) for r in urls]:
    print(f"  {title[:50]}")
print()

# --- 依序抓取 ---
print("[ 依序抓取 ]")
t0 = time.perf_counter()
sequential_results = []
for url, title in urls:
    t_start = time.perf_counter()
    content = fetch_content(url)
    elapsed = time.perf_counter() - t_start
    sequential_results.append(content)
    print(f"  {title[:40]:<40} {elapsed:.2f}s  ({len(content)} chars)")
sequential_total = time.perf_counter() - t0
print(f"  總計：{sequential_total:.2f}s\n")

# --- 平行抓取 ---
print("[ 平行抓取 ]")
t0 = time.perf_counter()
with ThreadPoolExecutor(max_workers=NUM_RESULTS) as executor:
    parallel_results = list(executor.map(lambda r: fetch_content(r[0]), urls))
parallel_total = time.perf_counter() - t0
print(f"  總計：{parallel_total:.2f}s\n")

# --- 比較 ---
speedup = sequential_total / parallel_total if parallel_total > 0 else 0
print("=" * 40)
print(f"依序：{sequential_total:.2f}s")
print(f"平行：{parallel_total:.2f}s")
print(f"加速：{speedup:.1f}x")
