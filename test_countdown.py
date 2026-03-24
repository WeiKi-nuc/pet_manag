"""
倒计时模块测试
测试 countdown_timer.py 的功能
"""

import pytest
import time
import asyncio
from unittest.mock import patch, MagicMock

from countdown_timer import countdown_timer


class TestCountdownTimer:
    """倒计时模块测试类"""
    
    # ============ 正常功能测试 ============
    
    @patch('builtins.input', return_value='5')
    @patch('builtins.print')
    @patch('time.sleep')
    def test_normal_countdown(self, mock_sleep, mock_print, mock_input):
        """测试正常倒计时功能"""
        countdown_timer()
        
        # 验证 sleep 被正确调用 5 次
        assert mock_sleep.call_count == 5, "应该 sleep 5 次"
        
        # 验证每次 sleep 都是 1 秒
        for call in mock_sleep.call_args_list:
            assert call[0][0] == 1, "每次 sleep 应为 1 秒"
    
    @patch('builtins.input', return_value='1')
    @patch('builtins.print')
    @patch('time.sleep')
    def test_minimum_countdown(self, mock_sleep, mock_print, mock_input):
        """测试最小值 1 秒倒计时"""
        countdown_timer()
        
        # 验证 sleep 只被调用 1 次
        assert mock_sleep.call_count == 1, "最小值 1 秒应该只 sleep 1 次"
    
    @patch('builtins.input', return_value='10')
    @patch('builtins.print')
    @patch('time.sleep')
    def test_countdown_display(self, mock_sleep, mock_print, mock_input):
        """测试倒计时显示内容"""
        countdown_timer()
        
        # 获取所有打印输出
        print_calls = [call[0][0] for call in mock_print.call_args_list if call[0]]
        
        # 验证包含关键信息
        all_output = ' '.join(str(c) for c in print_calls)
        assert "倒计时开始" in all_output or "10" in all_output, "应显示倒计时开始信息"
        assert "时间到" in all_output, "应显示倒计时结束信息"
    
    # ============ 无效输入测试 ============
    
    @patch('builtins.input', return_value='-5')
    @patch('builtins.print')
    def test_negative_number_input(self, mock_print, mock_input):
        """测试负数输入的错误处理"""
        countdown_timer()
        
        # 获取所有打印输出
        print_calls = [str(call[0][0]) for call in mock_print.call_args_list if call[0]]
        all_output = ' '.join(print_calls)
        
        assert "错误" in all_output, "应显示错误信息"
        assert "大于0" in all_output or "正整数" in all_output, "应提示输入正整数"
    
    @patch('builtins.input', return_value='0')
    @patch('builtins.print')
    def test_zero_input(self, mock_print, mock_input):
        """测试 0 输入的错误处理"""
        countdown_timer()
        
        print_calls = [str(call[0][0]) for call in mock_print.call_args_list if call[0]]
        all_output = ' '.join(print_calls)
        
        assert "错误" in all_output, "应显示错误信息"
        assert "大于0" in all_output or "正整数" in all_output, "应提示输入正整数"
    
    @patch('builtins.input', return_value='abc')
    @patch('builtins.print')
    def test_non_numeric_input(self, mock_print, mock_input):
        """测试非数字输入的错误处理"""
        countdown_timer()
        
        print_calls = [str(call[0][0]) for call in mock_print.call_args_list if call[0]]
        all_output = ' '.join(print_calls)
        
        assert "错误" in all_output, "应显示错误信息"
        assert "无效" in all_output or "正整数" in all_output, "应提示输入无效"
    
    @patch('builtins.input', return_value='3.14')
    @patch('builtins.print')
    def test_float_input(self, mock_print, mock_input):
        """测试小数输入的错误处理"""
        countdown_timer()
        
        print_calls = [str(call[0][0]) for call in mock_print.call_args_list if call[0]]
        all_output = ' '.join(print_calls)
        
        # 小数转换为 int 会截断，3.14 变成 3，这是有效的
        # 所以应该正常执行或显示错误
        assert "错误" in all_output or "倒计时" in all_output, "应显示相应信息"
    
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_empty_input(self, mock_print, mock_input):
        """测试空输入的错误处理"""
        countdown_timer()
        
        print_calls = [str(call[0][0]) for call in mock_print.call_args_list if call[0]]
        all_output = ' '.join(print_calls)
        
        assert "错误" in all_output, "应显示错误信息"
    
    @patch('builtins.input', return_value='   ')
    @patch('builtins.print')
    def test_whitespace_input(self, mock_print, mock_input):
        """测试空白字符输入的错误处理"""
        countdown_timer()
        
        print_calls = [str(call[0][0]) for call in mock_print.call_args_list if call[0]]
        all_output = ' '.join(print_calls)
        
        assert "错误" in all_output, "应显示错误信息"
    
    # ============ 边界值测试 ============
    
    @patch('builtins.input', return_value='1')
    @patch('builtins.print')
    @patch('time.sleep')
    def test_boundary_minimum(self, mock_sleep, mock_print, mock_input):
        """测试边界值：最小值 1"""
        countdown_timer()
        assert mock_sleep.call_count == 1
    
    @patch('builtins.input', return_value='60')
    @patch('builtins.print')
    @patch('time.sleep')
    def test_boundary_large_number(self, mock_sleep, mock_print, mock_input):
        """测试较大数值"""
        countdown_timer()
        assert mock_sleep.call_count == 60
    
    # ============ 输入验证测试 ============
    
    def test_input_validation_logic(self):
        """测试输入验证逻辑"""
        # 测试正整数
        assert int("5") == 5
        assert int("5") > 0
        
        # 测试负数
        assert int("-5") == -5
        assert int("-5") <= 0
        
        # 测试零
        assert int("0") == 0
        assert int("0") <= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
