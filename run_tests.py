import pytest
import json
import sys
from typing import List, Dict, Any


class TestResultCollector:
    def __init__(self):
        self.results: List[Dict[str, Any]] = []
        self.passed = 0
        self.failed = 0

    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            test_name = report.nodeid.split("::")[-1]
            # 提取更友好的测试名称
            if "[" in test_name:
                test_name = test_name.split("[")[0]
            
            # 从测试函数名生成描述性名称
            test_descriptions = {
                "test_cat_wash_plan": "猫咪清洗方案测试",
                "test_dog_wash_plan": "狗狗清洗方案测试",
                "test_small_pet_wash_plan": "小型宠物清洗方案测试",
                "test_invalid_pet_type": "无效宠物类型错误处理测试",
                "test_normal_countdown": "正常倒计时功能测试",
                "test_boundary_value_1_second": "倒计时边界值（1秒）测试",
                "test_negative_seconds": "倒计时负数输入测试",
                "test_zero_seconds": "倒计时零秒输入测试",
                "test_countdown_completion": "倒计时完成状态测试",
                "test_health_check": "健康检查接口测试"
            }
            
            display_name = test_descriptions.get(test_name, test_name)
            
            if report.passed:
                self.passed += 1
                self.results.append({
                    "test_name": display_name,
                    "status": "passed",
                    "details": "测试通过 - 功能正常运行"
                })
            elif report.failed:
                self.failed += 1
                # 获取错误信息
                error_msg = report.longreprtext if report.longrepr else "未知错误"
                # 简化错误信息
                if "AssertionError" in error_msg:
                    error_details = "断言失败 - 验证条件不满足"
                elif "Exception" in error_msg:
                    error_details = "发生异常 - 请检查代码逻辑"
                else:
                    error_details = "测试失败"
                self.results.append({
                    "test_name": display_name,
                    "status": "failed",
                    "details": error_details
                })


def run_tests():
    """运行测试并生成JSON报告"""
    collector = TestResultCollector()
    
    pytest.main([
        "-v",
        "--asyncio-mode=auto",
        "test_main.py",
        "-p", "no:warnings"
    ], plugins=[collector])
    
    report = {
        "test_summary": {
            "total": collector.passed + collector.failed,
            "passed": collector.passed,
            "failed": collector.failed
        },
        "test_results": collector.results
    }
    
    return report


def main():
    print("=" * 60)
    print("开始运行宠物管理系统测试...")
    print("=" * 60)
    
    report = run_tests()
    
    print("\n" + "=" * 60)
    print("测试报告")
    print("=" * 60)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print("=" * 60)
    
    # 保存报告到文件
    with open("test_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"\n测试报告已保存到 test_report.json")
    
    # 返回退出码
    return 0 if report["test_summary"]["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
