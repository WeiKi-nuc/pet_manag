from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, validator
from typing import Optional
import asyncio
import uuid
import time
from pet_wash import generate_wash_plan, get_pet_type

app = FastAPI(title="宠物管理系统 API", version="1.0.0")

countdown_tasks = {}


class WashPlanRequest(BaseModel):
    pet_type: str

    @validator('pet_type')
    def validate_pet_type(cls, v):
        valid_types = ["猫咪", "狗狗", "小型宠物"]
        if v not in valid_types:
            raise ValueError(f'无效的宠物类型，支持的类型: {valid_types}')
        return v


class CountdownRequest(BaseModel):
    seconds: int

    @validator('seconds')
    def validate_seconds(cls, v):
        if v <= 0:
            raise ValueError('秒数必须为正整数')
        return v


class CountdownTask:
    def __init__(self, task_id: str, seconds: int):
        self.task_id = task_id
        self.seconds = seconds
        self.remaining = seconds
        self.status = "pending"
        self.start_time = None
        self.end_time = None

    async def run(self):
        self.status = "running"
        self.start_time = time.time()
        for i in range(self.seconds, 0, -1):
            self.remaining = i
            await asyncio.sleep(1)
        self.status = "completed"
        self.end_time = time.time()
        self.remaining = 0


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "宠物管理系统 API", "version": "1.0.0"}


@app.post("/api/wash-plan")
async def create_wash_plan(request: WashPlanRequest):
    try:
        plan = generate_wash_plan(request.pet_type)
        if not plan["steps"]:
            raise HTTPException(status_code=400, detail="无法生成清洗方案")
        return JSONResponse(content=plan)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


@app.post("/api/countdown")
async def start_countdown(request: CountdownRequest):
    task_id = str(uuid.uuid4())
    task = CountdownTask(task_id, request.seconds)
    countdown_tasks[task_id] = task
    asyncio.create_task(task.run())
    return {
        "task_id": task_id,
        "seconds": request.seconds,
        "status": "started",
        "message": f"倒计时任务已启动，共 {request.seconds} 秒"
    }


@app.get("/api/countdown/{task_id}")
async def get_countdown_status(task_id: str):
    if task_id not in countdown_tasks:
        raise HTTPException(status_code=404, detail="任务不存在")
    task = countdown_tasks[task_id]
    return {
        "task_id": task.task_id,
        "total_seconds": task.seconds,
        "remaining": task.remaining,
        "status": task.status,
        "start_time": task.start_time,
        "end_time": task.end_time
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
