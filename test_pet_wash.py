"""
宠物清洗模块测试
测试 pet_wash.py 的所有功能
"""

import pytest
from pet_wash import (
    get_wash_steps,
    get_random_duration,
    get_random_tips,
    generate_wash_plan
)


class TestPetWash:
    """宠物清洗模块测试类"""
    
    # ============ 支持的宠物类型测试 ============
    
    def test_cat_wash_steps(self):
        """测试猫咪清洗步骤"""
        steps = get_wash_steps("猫咪")
        
        assert isinstance(steps, list), "步骤应该是列表类型"
        assert len(steps) > 0, "步骤列表不应为空"
        assert all(isinstance(step, str) for step in steps), "每个步骤应该是字符串"
        assert any("猫咪" in step or "猫" in step for step in steps), "步骤应包含猫咪相关内容"
    
    def test_dog_wash_steps(self):
        """测试狗狗清洗步骤"""
        steps = get_wash_steps("狗狗")
        
        assert isinstance(steps, list), "步骤应该是列表类型"
        assert len(steps) > 0, "步骤列表不应为空"
        assert all(isinstance(step, str) for step in steps), "每个步骤应该是字符串"
        assert any("狗" in step or "犬" in step for step in steps), "步骤应包含狗狗相关内容"
    
    def test_small_pet_wash_steps(self):
        """测试小型宠物清洗步骤"""
        steps = get_wash_steps("小型宠物")
        
        assert isinstance(steps, list), "步骤应该是列表类型"
        assert len(steps) > 0, "步骤列表不应为空"
        assert all(isinstance(step, str) for step in steps), "每个步骤应该是字符串"
    
    # ============ 时长范围测试 ============
    
    def test_cat_duration_range(self):
        """测试猫咪清洗时长范围"""
        # 多次测试确保随机性覆盖
        durations = [get_random_duration("猫咪") for _ in range(50)]
        
        assert all(25 <= d <= 45 for d in durations), "猫咪清洗时长应在 25-45 分钟之间"
        assert all(isinstance(d, int) for d in durations), "时长应为整数"
    
    def test_dog_duration_range(self):
        """测试狗狗清洗时长范围"""
        durations = [get_random_duration("狗狗") for _ in range(50)]
        
        assert all(30 <= d <= 60 for d in durations), "狗狗清洗时长应在 30-60 分钟之间"
        assert all(isinstance(d, int) for d in durations), "时长应为整数"
    
    def test_small_pet_duration_range(self):
        """测试小型宠物清洗时长范围"""
        durations = [get_random_duration("小型宠物") for _ in range(50)]
        
        assert all(15 <= d <= 25 for d in durations), "小型宠物清洗时长应在 15-25 分钟之间"
        assert all(isinstance(d, int) for d in durations), "时长应为整数"
    
    # ============ 温馨提示测试 ============
    
    def test_cat_tips(self):
        """测试猫咪温馨提示"""
        tips = [get_random_tips("猫咪") for _ in range(20)]
        
        assert all(isinstance(tip, str) for tip in tips), "提示应为字符串"
        assert all("💡" in tip for tip in tips), "提示应包含提示图标"
        assert all(len(tip) > 0 for tip in tips), "提示不应为空"
    
    def test_dog_tips(self):
        """测试狗狗温馨提示"""
        tips = [get_random_tips("狗狗") for _ in range(20)]
        
        assert all(isinstance(tip, str) for tip in tips), "提示应为字符串"
        assert all("💡" in tip for tip in tips), "提示应包含提示图标"
        assert all(len(tip) > 0 for tip in tips), "提示不应为空"
    
    def test_small_pet_tips(self):
        """测试小型宠物温馨提示"""
        tips = [get_random_tips("小型宠物") for _ in range(20)]
        
        assert all(isinstance(tip, str) for tip in tips), "提示应为字符串"
        assert all("💡" in tip for tip in tips), "提示应包含提示图标"
        assert all(len(tip) > 0 for tip in tips), "提示不应为空"
    
    # ============ 完整方案生成测试 ============
    
    def test_generate_wash_plan_cat(self):
        """测试生成猫咪完整清洗方案"""
        plan = generate_wash_plan("猫咪")
        
        assert isinstance(plan, dict), "方案应为字典类型"
        assert "type" in plan, "方案应包含 type 字段"
        assert "steps" in plan, "方案应包含 steps 字段"
        assert "duration" in plan, "方案应包含 duration 字段"
        assert "tip" in plan, "方案应包含 tip 字段"
        
        assert plan["type"] == "猫咪", "类型应为猫咪"
        assert len(plan["steps"]) > 0, "步骤列表不应为空"
        assert 25 <= plan["duration"] <= 45, "时长应在合理范围内"
        assert len(plan["tip"]) > 0, "提示不应为空"
    
    def test_generate_wash_plan_dog(self):
        """测试生成狗狗完整清洗方案"""
        plan = generate_wash_plan("狗狗")
        
        assert isinstance(plan, dict), "方案应为字典类型"
        assert plan["type"] == "狗狗", "类型应为狗狗"
        assert len(plan["steps"]) > 0, "步骤列表不应为空"
        assert 30 <= plan["duration"] <= 60, "时长应在合理范围内"
        assert len(plan["tip"]) > 0, "提示不应为空"
    
    def test_generate_wash_plan_small_pet(self):
        """测试生成小型宠物完整清洗方案"""
        plan = generate_wash_plan("小型宠物")
        
        assert isinstance(plan, dict), "方案应为字典类型"
        assert plan["type"] == "小型宠物", "类型应为小型宠物"
        assert len(plan["steps"]) > 0, "步骤列表不应为空"
        assert 15 <= plan["duration"] <= 25, "时长应在合理范围内"
        assert len(plan["tip"]) > 0, "提示不应为空"
    
    # ============ 无效输入测试 ============
    
    def test_invalid_pet_type_steps(self):
        """测试无效宠物类型的步骤返回"""
        steps = get_wash_steps("无效类型")
        assert steps == [], "无效类型应返回空列表"
    
    def test_invalid_pet_type_duration(self):
        """测试无效宠物类型的时长返回"""
        duration = get_random_duration("无效类型")
        assert 20 <= duration <= 40, "无效类型应返回默认范围 20-40"
    
    def test_invalid_pet_type_tips(self):
        """测试无效宠物类型的提示返回"""
        tip = get_random_tips("无效类型")
        assert "请温柔对待" in tip, "无效类型应返回默认提示"
    
    def test_invalid_pet_type_plan(self):
        """测试无效宠物类型的完整方案"""
        plan = generate_wash_plan("无效类型")
        
        assert plan["type"] == "无效类型", "类型应保持原样"
        assert plan["steps"] == [], "步骤应为空列表"
        assert 20 <= plan["duration"] <= 40, "时长应在默认范围内"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
