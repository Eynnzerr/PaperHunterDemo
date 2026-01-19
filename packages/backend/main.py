from models import *
import os
import json
import time
import random
import asyncio
from typing import List
import arxiv
import requests
import uvicorn
import fitz
from conn_manager import manager
from fastapi import FastAPI, BackgroundTasks, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

# ================= 配置区域 =================
DIFY_API_KEY = os.getenv("DIFY_API_KEY", "dataset-0Ql1wmhLX3ZGAZmBagPOoqSB")
DIFY_BASE_URL = os.getenv("DIFY_BASE_URL", "http://192.168.120.66/v1")
DIFY_DATASET_ID = os.getenv("DIFY_DATASET_ID", "573acd57-52b4-4ff0-a158-04b16019d087")
PDF_DOWNLOAD_DIR = os.getenv("PDF_DOWNLOAD_DIR", "pdf")
TEXT_TRUNCATION_LIMIT = int(os.getenv("TEXT_TRUNCATION_LIMIT", "100000"))

app = FastAPI(title="Arxiv Middleware Demo for Dify")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= Arxiv Rate Control Strategy =================
# Follow arXiv recommended request interval (>= 3s), with exponential backoff on 429
REQUEST_GAP_SECONDS = 3.2          # Fixed interval, slightly greater than 3 seconds
MAX_RETRIES = 6                    # Max retry count for 429 errors
BACKOFF_BASE = 2.0                 # Exponential backoff base
BACKOFF_JITTER = (0.0, 0.8)        # Jitter to avoid synchronized retries

arxiv_client = arxiv.Client(
    page_size=10,
    delay_seconds=REQUEST_GAP_SECONDS,
    num_retries=0  # Disable built-in retry, use custom retry logic
)


def run_search_once(client: arxiv.Client, search: arxiv.Search):
    """Execute a search with exponential backoff retry on 429 errors."""
    last_request_ts = 0.0

    for attempt in range(MAX_RETRIES + 1):
        try:
            # Rate limiting: wait for fixed interval before each request
            now = time.time()
            sleep_for = REQUEST_GAP_SECONDS - (now - last_request_ts)
            if sleep_for > 0:
                time.sleep(sleep_for)

            last_request_ts = time.time()

            # Convert generator to list to avoid interruptions during iteration
            return list(client.results(search))

        except arxiv.HTTPError as e:
            # Only retry on 429, raise other HTTP errors immediately
            if getattr(e, "status", None) == 429 or "HTTP 429" in str(e):
                if attempt == MAX_RETRIES:
                    raise

                backoff = (BACKOFF_BASE ** attempt) + random.uniform(*BACKOFF_JITTER)
                print(f"Rate limited (429), retrying in {backoff:.2f}s (attempt {attempt + 1}/{MAX_RETRIES})")
                time.sleep(backoff)
                continue
            raise
    return []

# ================= 核心逻辑函数 =================

def _format_paper(result: arxiv.Result) -> PaperResponse:
    """将 arxiv.Result 对象转换为 Pydantic 模型，处理时间格式"""
    # 提取 Short ID (从 entry_id URL 中截取，或者直接使用 result.get_short_id() 如果可用)
    short_id = result.get_short_id()
    return PaperResponse(
        id=short_id,
        title=result.title,
        summary=result.summary.replace("\n", " "),  # 清理换行符
        published=result.published.strftime("%Y-%m-%d"),
        authors=[a.name for a in result.authors],
        pdf_url=result.pdf_url,
        primary_category=result.primary_category
    )


def _get_papers_list() -> List[PaperListItem]:
    """获取本地已下载的论文列表"""
    papers_list = []
    if os.path.exists(PDF_DOWNLOAD_DIR):
        for filename in os.listdir(PDF_DOWNLOAD_DIR):
            if filename.endswith(".pdf"):
                short_id = os.path.splitext(filename)[0]
                papers_list.append(PaperListItem(id=short_id, name=short_id))
    return papers_list


async def _process_sync_logic(paper_ids: List[str]):
    """
    实际执行下载和上传的逻辑
    1. 根据 ID 反查 Arxiv 获取对象
    2. 下载 PDF
    3. 上传 Dify
    4. 通过 WebSocket广播更新
    """
    # 根据 ID 列表重新获取论文对象，确保信息准确
    print(f"Start syncing {len(paper_ids)} papers...")
    search = arxiv.Search(id_list=paper_ids)
    results = await asyncio.to_thread(run_search_once, arxiv_client, search)

    synced_log = []

    # 确保 PDF 下载目录存在
    os.makedirs(PDF_DOWNLOAD_DIR, exist_ok=True)

    for paper in results:
        try:
            # 1. 下载 PDF (使用 asyncio.to_thread 运行同步的下载方法)
            filename = f"{paper.get_short_id()}.pdf"
            print(f"Downloading {filename}...")
            await asyncio.to_thread(paper.download_pdf, dirpath=PDF_DOWNLOAD_DIR, filename=filename)
            file_path = os.path.join(PDF_DOWNLOAD_DIR, filename)

            # 2. 广播更新
            updated_list = _get_papers_list()
            await manager.broadcast(json.dumps([item.model_dump() for item in updated_list]))

            # 3. 上传到 Dify
            upload_resp = _upload_to_dify(file_path, paper)

            synced_log.append({
                "id": paper.get_short_id(),
                "title": paper.title,
                "status": "success",
                "dify_doc_id": upload_resp.get("document", {}).get("id")
            })
            print(f"✅ [Success] {paper.title} uploaded.")

        except Exception as e:
            print(f"❌ [Error] Failed to sync {paper.get_short_id()}: {str(e)}")
            synced_log.append({
                "id": paper.get_short_id(),
                "title": paper.title,
                "status": "failed",
                "error": str(e)
            })

    return synced_log


def _upload_to_dify(file_path: str, paper_metadata: arxiv.Result):
    """调用 Dify Dataset API 上传文件"""
    url = f"{DIFY_BASE_URL}/datasets/{DIFY_DATASET_ID}/document/create_by_file"
    headers = {"Authorization": f"Bearer {DIFY_API_KEY}"}

    # 准备 Multipart/form-data
    # 根据 Dify API 文档，需要将参数打包在一个名为 'data' 的 JSON 字符串中
    with open(file_path, 'rb') as f:
        files = {'file': f}
        # 构造 data 字段的字典
        data_payload = {
            "indexing_technique": "high_quality",
            "process_rule": {"mode": "automatic"},
            "data_source_type": "upload_file"  # 补充必须的字段
        }
        # 将字典转换为 JSON 字符串
        data = {'data': json.dumps(data_payload)}

        response = requests.post(url, headers=headers, files=files, data=data)

    if response.status_code != 200:
        raise Exception(f"Dify API Error: {response.text}")

    return response.json()


# ================= 接口定义 =================

# 1. 搜索接口
@app.post("/search", response_model=List[PaperResponse], summary="搜索 Arxiv 论文")
async def search_papers(req: SearchRequest):
    """
    根据关键词和时间范围搜索论文。
    """
    # 构造查询语句
    query_str = f"{req.keyword}"
    # if req.time_range and req.time_range != "":
    #     # 拼接时间范围，例如: all:LLM AND submittedDate:[202301010000 TO 202312312359]
    #     query_str += f" AND submittedDate:{req.time_range}"

    print(f"🔍 Searching: {query_str}")

    search = arxiv.Search(
        query=query_str,
        max_results=req.limit,
        sort_by=arxiv.SortCriterion.SubmittedDate
    )
    # Use rate-controlled search function
    search_results = await asyncio.to_thread(run_search_once, arxiv_client, search)

    results = []
    for r in search_results:
        results.append(_format_paper(r))

    return results


# 2. 同步接口 (版本 A: 异步后台处理)
@app.post("/sync/background", summary="异步同步论文 (立即返回)")
async def sync_papers_background(req: SyncRequest, background_tasks: BackgroundTasks):
    """
    接收 ID 列表，立即返回 '开始处理'，在后台下载并上传。
    适合 Chatflow 避免超时。
    """
    # 将耗时任务添加到后台
    background_tasks.add_task(_process_sync_logic, req.paper_ids)

    return {
        "status": "accepted",
        "message": f"已开始后台同步 {len(req.paper_ids)} 篇论文，请稍后在知识库中查看。",
        "target_ids": req.paper_ids
    }


# 2. 同步接口 (版本 B: 同步阻塞处理)
@app.post("/sync/blocking", summary="同步阻塞下载 (等待完成后返回)")
async def sync_papers_blocking(req: SyncRequest):
    """
    接收 ID 列表，等待所有下载上传完成后返回结果。
    适合调试或文件较少时使用。
    """
    try:
        results = _process_sync_logic(req.paper_ids)
        return {
            "status": "completed",
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 3. 获取论文全文接口
@app.get("/paper/text/{short_id}", response_model=PaperTextResponse, summary="获取指定论文的纯文本")
async def get_paper_text(short_id: str):
    """
    根据 Short ID 从本地 PDF 文件中提取纯文本。
    如果文本超过预设长度，将被截断。
    """
    file_path = os.path.join(PDF_DOWNLOAD_DIR, f"{short_id}.pdf")

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"Paper with ID '{short_id}' not found in local directory.")

    try:
        doc = fitz.open(file_path)
        full_text = "".join(page.get_text() for page in doc)
        doc.close()

        truncated = False
        if len(full_text) > TEXT_TRUNCATION_LIMIT:
            full_text = full_text[:TEXT_TRUNCATION_LIMIT]
            truncated = True

        return PaperTextResponse(
            id=short_id,
            text=full_text,
            truncated=truncated
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF for paper '{short_id}': {str(e)}")


# 4. 获取已下载论文列表
@app.get("/papers/list", response_model=List[PaperListItem], summary="获取所有已下载的PDF论文列表")
async def list_downloaded_papers():
    """
    列出所有已下载到本地 PDF_DOWNLOAD_DIR 目录的论文。
    返回 {id: '文件名', name: '文件名'} 格式的列表。
    """
    return _get_papers_list()


# 5. 预览指定 PDF
@app.get("/paper/view/{short_id}", summary="预览指定ID的PDF文件")
async def view_paper_pdf(short_id: str):
    """
    为前端 Iframe 提供指定 PDF 的文件流。
    """
    file_path = os.path.join(PDF_DOWNLOAD_DIR, f"{short_id}.pdf")

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"Paper with ID '{short_id}' not found.")

    return FileResponse(file_path, media_type='application/pdf')


# 6. WebSocket 实时更新端点
@app.websocket("/ws/connect")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # 客户端初次连接时，发送一次当前列表
        initial_list = _get_papers_list()
        await websocket.send_text(json.dumps([item.model_dump() for item in initial_list]))

        # 保持连接
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=28080)
