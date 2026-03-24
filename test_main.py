import pytest
from httpx import AsyncClient
import asyncio
from main import app
import json

# 宠物清洗模块测试
class TestPetWash:
    @pytest.mark.asyncio
    async def test_cat_wash_plan(self):
        """测试猫咪清洗方案"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/wash-plan", json={"pet_type": "猫咪"})
            assert response.status_code == 200
            data = response.json()
            assert "steps" in data
            assert "duration" in data
            assert "tip" in data
            assert len(data["steps"]) > 0  # 步骤列表非空
            assert 25 <= data["duration"] <= 45  # 时长在合理范围内

    @pytest.mark.asyncio
    async def test_dog_wash_plan(self):
        """测试狗狗清洗方案"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/wash-plan", json={"pet_type": "狗狗"})
            assert response.status_code == 200
            data = response.json()
            assert "steps" in data
            assert "duration" in data
            assert "tip" in data
            assert len(data["steps"]) > 0  # 步骤列表非空
            assert 30 <= data["duration"] <= 60  # 时长在合理范围内

    @pytest.mark.asyncio
    async def test_small_pet_wash_plan(self):
        """测试小型宠物清洗方案"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/wash-plan", json={"pet_type": "小型宠物"})
            assert response.status_code == 200
            data = response.json()
            assert "steps" in data
            assert "duration" in data
            assert "tip" in data
            assert len(data["steps"]) > 0  # 步骤列表非空
            assert 15 <= data["duration"] <= 25  # 时长在合理范围内

    @pytest.mark.asyncio
    async def test_invalid_pet_type(self):
        """测试无效宠物类型的错误处理"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/wash-plan", json={"pet_type": "无效类型"})
            assert response.status_code == 400  # 应该返回错误状态码


# 倒计时模块测试
class TestCountdown:
    @pytest.mark.asyncio
    async def test_normal_countdown(self):
        """测试正常倒计时功能"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/countdown", json={"seconds": 3})
            assert response.status_code == 200
            data = response.json()
            assert "task_id" in data
            assert data["status"] == "started"
            assert data["seconds"] == 3

    @pytest.mark.asyncio
    async def test_boundary_value_1_second(self):
        """测试边界值（最小值1秒）"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/countdown", json={"seconds": 1})
            assert response.status_code == 200
            data = response.json()
            assert "task_id" in data
            assert data["status"] == "started"
            assert data["seconds"] == 1

    @pytest.mark.asyncio
    async def test_negative_seconds(self):
        """测试无效输入（负数）"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/countdown", json={"seconds": -5})
            assert response.status_code == 422  # FastAPI 验证错误状态码

    @pytest.mark.asyncio
    async def test_zero_seconds(self):
        """测试无效输入（0秒）"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/countdown", json={"seconds": 0})
            assert response.status_code == 422  # FastAPI 验证错误状态码

    @pytest.mark.asyncio
    async def test_countdown_completion(self):
        """测试倒计时完成状态"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # 启动倒计时
            response = await client.post("/api/countdown", json={"seconds": 2})
            assert response.status_code == 200
            task_id = response.json()["task_id"]
            
            # 等待倒计时完成
            await asyncio.sleep(3)
            
            # 检查状态
            status_response = await client.get(f"/api/countdown/{task_id}")
            assert status_response.status_code == 200
            status_data = status_response.json()
            assert status_data["status"] == "completed"
            assert status_data["remaining"] == 0


# 健康检查测试
class TestHealthCheck:
    @pytest.mark.asyncio
    async def test_health_check(self):
        """测试健康检查接口"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"


# 测试报告生成
def run_tests_and_generate_report():
    """运行测试并生成JSON报告"""
    import pytest
    import sys
    from io import StringIO
    
    # 捕获pytest输出
    old_stdout = sys.stdout
    sys.stdout = captured_output = StringIO()
    
    # 运行测试
    result = pytest.main([
        "-v",
        "--asyncio-mode=auto",
        "-q",
        __file__
    ])
    
    sys.stdout = old_stdout
    output = captured_output.getvalue()
    
    # 解析测试结果
    test_results = []
    passed = 0
    failed = 0
    
    # 从输出中提取测试结果（简化版）
    lines = output.strip().split('\n')
    for line in lines:
        if 'PASSED' in line:
            passed += 1
            test_name = line.split('PASSED')[0].strip()
            test_results.append({
                "test_name": test_name,
                "status": "passed",
                "details": "测试通过"
            })
        elif 'FAILED' in line:
            failed += 1
            test_name = line.split('FAILED')[0].strip()
            test_results.append({
                "test_name": test_name,
                "status": "failed",
                "details": "测试失败"
            })
    
    report = {
        "test_summary": {
            "total": passed + failed,
            "passed": passed,
            "failed": failed
        },
        "test_results": test_results
    }
    
    return report


if __name__ == "__main__":
    report = run_tests_and_generate_report()
    print(json.dumps(report, indent=2, ensure_ascii=False))
