import time
import random
import arxiv

# --- 全局策略：遵守 arXiv 建议的调用节奏（>= 3s），并在 429 时指数退避 ---
REQUEST_GAP_SECONDS = 3.2          # 固定间隔，略大于 3 秒
MAX_RETRIES = 6                    # 429 等错误时最多重试次数
BACKOFF_BASE = 2.0                 # 指数退避底数
BACKOFF_JITTER = (0.0, 0.8)        # 抖动，避免多个实例同步重试


def run_search_once(client: arxiv.Client, search: arxiv.Search):
    """执行一次查询；若遇到 429/网络波动，做指数退避重试。"""
    last_request_ts = 0.0

    for attempt in range(MAX_RETRIES + 1):
        try:
            # 重要：每次真正发请求前，先做固定间隔限速
            now = time.time()
            sleep_for = REQUEST_GAP_SECONDS - (now - last_request_ts)
            if sleep_for > 0:
                time.sleep(sleep_for)

            last_request_ts = time.time()

            # 真正请求：把 generator 转成 list，避免你在外层循环中途被打断导致反复重拉
            return list(client.results(search))

        except arxiv.HTTPError as e:
            # 只对 429 做“慢下来再试”，其他 HTTP 错误直接抛出更好定位问题
            if getattr(e, "status", None) == 429 or "HTTP 429" in str(e):
                if attempt == MAX_RETRIES:
                    raise

                backoff = (BACKOFF_BASE ** attempt) + random.uniform(*BACKOFF_JITTER)
                time.sleep(backoff)
                continue
            raise
    return []


if __name__ == "__main__":
    client = arxiv.Client(
        page_size=5,
        delay_seconds=3.2,
        num_retries=0
    )

    search = arxiv.Search(
        query="transformer AND submittedDate:[202601010610 TO 202601080610]",
        max_results=5,  # 你要 5 条
        sort_by=arxiv.SortCriterion.SubmittedDate
    )

    results = run_search_once(client, search)

    for r in results:
        print(f"title:{r.title}, authors:{r.authors}, entry_id:{r.entry_id}, pdf_url:{r.pdf_url}")
