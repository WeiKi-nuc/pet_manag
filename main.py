from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any
import asyncio
import uuid
from pet_wash import generate_wash_plan, get_wash_steps

app = FastAPI(title="宠物管理系统测试服务", version="1.0")

# 存储倒计时任务状态
countdown_tasks: Dict[str, Dict[str, Any]] = {}


class PetTypeRequest(BaseModel):
    pet_type: str = Field(..., description="宠物类型：猫咪|狗狗|小型宠物")


class CountdownRequest(BaseModel):
    seconds: int = Field(..., gt=0, description="倒计时秒数（正整数）")


async def countdown_task(task_id: str, seconds: int):
    """异步倒计时任务"""
    countdown_tasks[task_id] = {
        "status": "running",
        "seconds": seconds,
        "remaining": seconds
    }
    
    for remaining in range(seconds, 0, -1):
        countdown_tasks[task_id]["remaining"] = remaining
        await asyncio.sleep(1)
    
    countdown_tasks[task_id]["status"] = "completed"
    countdown_tasks[task_id]["remaining"] = 0


@app.post("/api/wash-plan", summary="生成宠物清洗方案")
async def create_wash_plan(request: PetTypeRequest):
    """
    根据宠物类型生成清洗方案
    - **pet_type**: 宠物类型，支持：猫咪、狗狗、小型宠物
    """
    valid_types = ["猫咪", "狗狗", "小型宠物"]
    if request.pet_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"无效的宠物类型。支持的类型：{', '.join(valid_types)}"
        )
    
    plan = generate_wash_plan(request.pet_type)
    return {
        "steps": plan["steps"],
        "duration": plan["duration"],
        "tip": plan["tip"]
    }


@app.post("/api/countdown", summary="启动倒计时")
async def start_countdown(request: CountdownRequest):
    """
    启动异步倒计时
    - **seconds**: 倒计时秒数，必须是正整数
    """
    task_id = str(uuid.uuid4())
    
    # 创建异步任务
    asyncio.create_task(countdown_task(task_id, request.seconds))
    
    return {
        "task_id": task_id,
        "status": "started",
        "seconds": request.seconds
    }


@app.get("/api/health", summary="健康检查")
async def health_check():
    """检查服务状态"""
    return {"status": "healthy", "service": "宠物管理系统测试服务"}


@app.get("/api/countdown/{task_id}", summary="获取倒计时状态")
async def get_countdown_status(task_id: str):
    """获取指定倒计时任务的状态"""
    if task_id not in countdown_tasks:
        raise HTTPException(status_code=404, detail="任务不存在")
    return countdown_tasks[task_id]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
