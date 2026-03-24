"""
宠物管理系统 FastAPI 测试服务
"""

import asyncio
import time
import uuid
from typing import Dict, Optional
from pydantic import BaseModel, Field, validator
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse

from pet_wash import generate_wash_plan, get_wash_steps, get_random_duration, get_random_tips

app = FastAPI(
    title="宠物管理系统测试服务",
    description="宠物清洗和倒计时功能的 API 测试服务",
    version="1.0.0"
)

# 存储倒计时任务状态
countdown_tasks: Dict[str, dict] = {}


# ============ 请求/响应模型 ============

class WashPlanRequest(BaseModel):
    """宠物清洗方案请求模型"""
    pet_type: str = Field(..., description="宠物类型：猫咪|狗狗|小型宠物")
    
    @validator('pet_type')
    def validate_pet_type(cls, v):
        allowed_types = ["猫咪", "狗狗", "小型宠物"]
        if v not in allowed_types:
            raise ValueError(f"不支持的宠物类型，支持的类型：{', '.join(allowed_types)}")
        return v


class WashPlanResponse(BaseModel):
    """宠物清洗方案响应模型"""
    type: str
    steps: list
    duration: int
    tip: str


class CountdownRequest(BaseModel):
    """倒计时请求模型"""
    seconds: int = Field(..., ge=1, description="倒计时秒数（正整数）")


class CountdownResponse(BaseModel):
    """倒计时响应模型"""
    task_id: str
    status: str
    message: str
    total_seconds: int


class CountdownStatusResponse(BaseModel):
    """倒计时状态响应模型"""
    task_id: str
    status: str
    remaining: Optional[int] = None
    message: str


class HealthResponse(BaseModel):
    """健康检查响应模型"""
    status: str
    service: str
    version: str


# ============ API 路由 ============

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """
    健康检查接口
    返回服务运行状态
    """
    return HealthResponse(
        status="healthy",
        service="pet-management-system",
        version="1.0.0"
    )


@app.post("/api/wash-plan", response_model=WashPlanResponse)
async def create_wash_plan(request: WashPlanRequest):
    """
    生成宠物清洗方案
    
    - **pet_type**: 宠物类型（猫咪/狗狗/小型宠物）
    - 返回：清洗步骤、预计时长、温馨提示
    """
    try:
        plan = generate_wash_plan(request.pet_type)
        
        # 验证返回数据
        if not plan.get("steps"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="生成清洗步骤失败"
            )
        
        return WashPlanResponse(
            type=plan["type"],
            steps=plan["steps"],
            duration=plan["duration"],
            tip=plan["tip"]
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"服务器内部错误: {str(e)}"
        )


@app.post("/api/countdown", response_model=CountdownResponse)
async def start_countdown(request: CountdownRequest):
    """
    启动倒计时（异步执行）
    
    - **seconds**: 倒计时秒数（正整数）
    - 返回：任务ID和状态
    """
    task_id = str(uuid.uuid4())
    
    # 初始化任务状态
    countdown_tasks[task_id] = {
        "total_seconds": request.seconds,
        "remaining": request.seconds,
        "status": "running",
        "start_time": time.time()
    }
    
    # 启动异步倒计时任务
    asyncio.create_task(run_countdown(task_id, request.seconds))
    
    return CountdownResponse(
        task_id=task_id,
        status="started",
        message=f"倒计时已启动，共 {request.seconds} 秒",
        total_seconds=request.seconds
    )


@app.get("/api/countdown/{task_id}", response_model=CountdownStatusResponse)
async def get_countdown_status(task_id: str):
    """
    获取倒计时任务状态
    
    - **task_id**: 倒计时任务ID
    """
    if task_id not in countdown_tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="倒计时任务不存在"
        )
    
    task = countdown_tasks[task_id]
    
    return CountdownStatusResponse(
        task_id=task_id,
        status=task["status"],
        remaining=task.get("remaining"),
        message=get_status_message(task)
    )


# ============ 辅助函数 ============

async def run_countdown(task_id: str, seconds: int):
    """
    异步执行倒计时
    """
    try:
        for remaining in range(seconds, 0, -1):
            if task_id in countdown_tasks:
                countdown_tasks[task_id]["remaining"] = remaining
                await asyncio.sleep(1)
        
        # 倒计时完成
        if task_id in countdown_tasks:
            countdown_tasks[task_id]["status"] = "completed"
            countdown_tasks[task_id]["remaining"] = 0
            
    except asyncio.CancelledError:
        if task_id in countdown_tasks:
            countdown_tasks[task_id]["status"] = "cancelled"
    except Exception as e:
        if task_id in countdown_tasks:
            countdown_tasks[task_id]["status"] = "error"
            countdown_tasks[task_id]["error"] = str(e)


def get_status_message(task: dict) -> str:
    """
    根据任务状态生成状态消息
    """
    status = task.get("status")
    if status == "running":
        return f"倒计时进行中，剩余 {task.get('remaining', 0)} 秒"
    elif status == "completed":
        return "倒计时已完成"
    elif status == "cancelled":
        return "倒计时已取消"
    elif status == "error":
        return f"倒计时出错: {task.get('error', '未知错误')}"
    return "未知状态"


# ============ 错误处理 ============

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "status_code": exc.status_code,
            "detail": exc.detail
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
