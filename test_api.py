import pytest
import json
import time
from fastapi.testclient import TestClient
from unittest.mock import patch
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api import app
from pet_wash import (
    generate_wash_plan,
    get_wash_steps,
    get_random_duration,
    get_random_tips
)

client = TestClient(app)


class TestHealthCheck:
    def test_health_endpoint(self):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "service" in data
        assert "version" in data


class TestWashPlanAPI:
    def test_wash_plan_cat(self):
        response = client.post("/api/wash-plan", json={"pet_type": "猫咪"})
        assert response.status_code == 200
        data = response.json()
        assert data["type"] == "猫咪"
        assert "steps" in data
        assert "duration" in data
        assert "tip" in data

    def test_wash_plan_dog(self):
        response = client.post("/api/wash-plan", json={"pet_type": "狗狗"})
        assert response.status_code == 200
        data = response.json()
        assert data["type"] == "狗狗"
        assert "steps" in data
        assert "duration" in data
        assert "tip" in data

    def test_wash_plan_small_pet(self):
        response = client.post("/api/wash-plan", json={"pet_type": "小型宠物"})
        assert response.status_code == 200
        data = response.json()
        assert data["type"] == "小型宠物"
        assert "steps" in data
        assert "duration" in data
        assert "tip" in data

    def test_wash_plan_invalid_type(self):
        response = client.post("/api/wash-plan", json={"pet_type": "老虎"})
        assert response.status_code == 422

    def test_wash_plan_missing_field(self):
        response = client.post("/api/wash-plan", json={})
        assert response.status_code == 422


class TestWashPlanModule:
    def test_get_wash_steps_cat(self):
        steps = get_wash_steps("猫咪")
        assert isinstance(steps, list)
        assert len(steps) > 0
        assert all(isinstance(step, str) for step in steps)

    def test_get_wash_steps_dog(self):
        steps = get_wash_steps("狗狗")
        assert isinstance(steps, list)
        assert len(steps) > 0

    def test_get_wash_steps_small_pet(self):
        steps = get_wash_steps("小型宠物")
        assert isinstance(steps, list)
        assert len(steps) > 0

    def test_get_wash_steps_invalid(self):
        steps = get_wash_steps("未知宠物")
        assert steps == []

    def test_get_random_duration_cat(self):
        for _ in range(10):
            duration = get_random_duration("猫咪")
            assert 25 <= duration <= 45

    def test_get_random_duration_dog(self):
        for _ in range(10):
            duration = get_random_duration("狗狗")
            assert 30 <= duration <= 60

    def test_get_random_duration_small_pet(self):
        for _ in range(10):
            duration = get_random_duration("小型宠物")
            assert 15 <= duration <= 25

    def test_get_random_duration_invalid(self):
        for _ in range(10):
            duration = get_random_duration("未知宠物")
            assert 20 <= duration <= 40

    def test_get_random_tips_cat(self):
        tip = get_random_tips("猫咪")
        assert isinstance(tip, str)
        assert "提示" in tip

    def test_get_random_tips_dog(self):
        tip = get_random_tips("狗狗")
        assert isinstance(tip, str)
        assert "提示" in tip

    def test_get_random_tips_small_pet(self):
        tip = get_random_tips("小型宠物")
        assert isinstance(tip, str)
        assert "提示" in tip

    def test_generate_wash_plan_cat(self):
        plan = generate_wash_plan("猫咪")
        assert plan["type"] == "猫咪"
        assert len(plan["steps"]) > 0
        assert plan["duration"] > 0
        assert plan["tip"] != ""

    def test_generate_wash_plan_dog(self):
        plan = generate_wash_plan("狗狗")
        assert plan["type"] == "狗狗"
        assert len(plan["steps"]) > 0

    def test_generate_wash_plan_small_pet(self):
        plan = generate_wash_plan("小型宠物")
        assert plan["type"] == "小型宠物"
        assert len(plan["steps"]) > 0


class TestCountdownAPI:
    def test_countdown_start(self):
        response = client.post("/api/countdown", json={"seconds": 5})
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert data["seconds"] == 5
        assert data["status"] == "started"

    def test_countdown_min_value(self):
        response = client.post("/api/countdown", json={"seconds": 1})
        assert response.status_code == 200
        data = response.json()
        assert data["seconds"] == 1

    def test_countdown_invalid_negative(self):
        response = client.post("/api/countdown", json={"seconds": -5})
        assert response.status_code == 422

    def test_countdown_invalid_zero(self):
        response = client.post("/api/countdown", json={"seconds": 0})
        assert response.status_code == 422

    def test_countdown_invalid_type(self):
        response = client.post("/api/countdown", json={"seconds": "abc"})
        assert response.status_code == 422

    def test_countdown_status_not_found(self):
        response = client.get("/api/countdown/non-existent-id")
        assert response.status_code == 404

    def test_countdown_status_after_start(self):
        start_response = client.post("/api/countdown", json={"seconds": 10})
        task_id = start_response.json()["task_id"]
        
        import time
        time.sleep(0.5)
        
        status_response = client.get(f"/api/countdown/{task_id}")
        assert status_response.status_code == 200
        data = status_response.json()
        assert data["task_id"] == task_id
        assert data["status"] in ["pending", "running", "completed"]


class TestCountdownModule:
    def test_countdown_function_exists(self):
        from countdown_timer import countdown_timer
        assert callable(countdown_timer)

    def test_countdown_with_valid_input(self):
        with patch('builtins.input', return_value='3'):
            from countdown_timer import countdown_timer
            from io import StringIO
            import sys
            
            captured_output = StringIO()
            old_stdout = sys.stdout
            sys.stdout = captured_output
            
            with patch('time.sleep'):
                countdown_timer()
            
            sys.stdout = old_stdout
            output = captured_output.getvalue()
            assert "倒计时开始" in output or "时间到" in output

    def test_countdown_with_negative_input(self):
        with patch('builtins.input', return_value='-5'):
            from countdown_timer import countdown_timer
            from io import StringIO
            import sys
            
            captured_output = StringIO()
            old_stdout = sys.stdout
            sys.stdout = captured_output
            
            countdown_timer()
            
            sys.stdout = old_stdout
            output = captured_output.getvalue()
            assert "错误" in output

    def test_countdown_with_invalid_input(self):
        with patch('builtins.input', return_value='abc'):
            from countdown_timer import countdown_timer
            from io import StringIO
            import sys
            
            captured_output = StringIO()
            old_stdout = sys.stdout
            sys.stdout = captured_output
            
            countdown_timer()
            
            sys.stdout = old_stdout
            output = captured_output.getvalue()
            assert "错误" in output


def generate_test_report(results):
    report = {
        "test_summary": {
            "total": results.testsCollected,
            "passed": results.passed,
            "failed": results.failed
        },
        "test_results": []
    }
    return report


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
