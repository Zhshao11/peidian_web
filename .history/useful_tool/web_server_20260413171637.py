import os
import sys
import asyncio
import threading
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# 添加项目路径
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root)
sys.path.append('/mnt/sda/zhushihao/learning')
sys.path.insert(0, os.path.dirname(__file__))

# 复用 pipeline
from pipeline_single_scene import run_pipeline

app = FastAPI(title="配电图像去重工具 - Web界面")

# ============================================================
# Pipeline 状态管理
# ============================================================
class PipelineState:
    """管理 pipeline 运行状态的单例"""
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance.reset()
        return cls._instance

    def reset(self):
        self.running = False
        self.progress_queue = []
        self.condition = threading.Condition()

    def append_progress(self, step_name: str, message: str):
        with self.condition:
            self.progress_queue.append({
                "time": datetime.now().strftime("%H:%M:%S"),
                "step": step_name,
                "message": message
            })
            self.condition.notify_all()

    def get_all_progress(self):
        with self.condition:
            return list(self.progress_queue)

state = PipelineState()


# ============================================================
# 数据模型
# ============================================================
class StartRequest(BaseModel):
    root_folder: str
    use_loftr: bool = False


class StartResponse(BaseModel):
    message: str


class ProgressEvent(BaseModel):
    time: str
    step: str
    message: str


# ============================================================
# Pipeline Worker (后台线程)
# ============================================================
def run_pipeline_in_thread(root_folder: str, use_loftr: bool):
    """在新线程中运行 pipeline，定期推送进度到 state"""
    state.running = True

    def progress_callback(step_name: str, message: str):
        state.append_progress(step_name, message)

    try:
        success, msg, elapsed = run_pipeline(
            root_folder,
            use_loftr=use_loftr,
            progress_callback=progress_callback
        )
        state.append_progress("完成" if success else "错误", msg)
    except Exception as e:
        import traceback
        state.append_progress("错误", f"{str(e)}\n{traceback.format_exc()}")
    finally:
        state.running = False


# ============================================================
# API 端点
# ============================================================
@app.get("/", response_class=HTMLResponse)
async def index():
    """返回前端页面"""
    template_path = os.path.join(os.path.dirname(__file__), "templates", "index.html")
    with open(template_path, "r", encoding="utf-8") as f:
        return f.read()


@app.post("/pipeline/start", response_model=StartResponse)
async def start_pipeline(req: StartRequest, background_tasks: BackgroundTasks):
    """启动 pipeline 处理"""
    if state.running:
        raise HTTPException(status_code=409, detail="Pipeline 已在运行中")

    if not os.path.isdir(req.root_folder):
        raise HTTPException(status_code=400, detail=f"文件夹不存在: {req.root_folder}")

    # 重置状态
    state.reset()
    state.running = True

    # 在后台线程中运行
    background_tasks.add_task(run_pipeline_in_thread, req.root_folder, req.use_loftr)

    return StartResponse(message="Pipeline 已启动")


@app.get("/pipeline/status")
async def pipeline_status():
    """返回当前运行状态"""
    return {
        "running": state.running,
        "progress": state.get_all_progress()
    }


@app.get("/pipeline/events")
async def pipeline_events():
    """SSE 端点：实时推送进度事件"""
    async def event_generator():
        last_index = len(state.progress_queue)

        while True:
            # 等待新事件或超时
            await asyncio.sleep(0.5)

            # 检查是否还在运行
            if not state.running and len(state.progress_queue) == last_index:
                # 没有新消息且已结束，发送心跳
                yield {"event": "heartbeat", "data": "ping"}
                last_index = len(state.progress_queue)
                continue

            # 获取新消息
            current_queue = state.get_all_progress()
            while last_index < len(current_queue):
                item = current_queue[last_index]
                yield {
                    "event": "progress",
                    "data": f"{item['time']} [{item['step']}] {item['message']}"
                }
                last_index += 1

            # 如果已结束，发送完成信号
            if not state.running:
                yield {"event": "done", "data": "pipeline_finished"}
                break

    return event_generator()


@app.get("/files/{path:path}")
async def get_file(path: str):
    """下载或预览文件"""
    file_path = os.path.join(project_root, path)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")
    return FileResponse(file_path)


# ============================================================
# 启动入口
# ============================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
