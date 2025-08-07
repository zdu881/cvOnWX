#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的微信自动发送消息脚本
直接在代码中配置参数，快速使用
"""

import pyautogui
import time

# 配置参数
MESSAGES = [
    "你好！",
    "这是一条自动发送的消息",
    "祝你工作顺利！"
]

# 发送间隔（秒）
SEND_INTERVAL = 2

# 重复发送次数
REPEAT_COUNT = 1

# 微信输入框和发送按钮的坐标（需要根据实际情况修改）
INPUT_BOX_POS = None  # 格式: (x, y)，例如 (800, 600)
SEND_BUTTON_POS = None  # 格式: (x, y)，例如 (1000, 600)

def get_mouse_position():
    """获取当前鼠标位置"""
    print("将在3秒后获取鼠标位置...")
    time.sleep(3)
    pos = pyautogui.position()
    print(f"当前鼠标位置: ({pos.x}, {pos.y})")
    return pos

def send_message(message, input_pos, send_pos):
    """发送单条消息"""
    try:
        # 点击输入框
        pyautogui.click(input_pos[0], input_pos[1])
        time.sleep(0.5)
        
        # 清空输入框
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.1)
        pyautogui.press('delete')
        time.sleep(0.1)
        
        # 输入消息
        pyautogui.typewrite(message)
        time.sleep(0.5)
        
        # 点击发送按钮
        pyautogui.click(send_pos[0], send_pos[1])
        time.sleep(0.5)
        
        print(f"已发送消息: {message}")
        return True
        
    except Exception as e:
        print(f"发送消息失败: {e}")
        return False

def main():
    """主函数"""
    global INPUT_BOX_POS, SEND_BUTTON_POS
    
    print("=== 微信自动发送消息脚本 ===")
    print()
    
    # 设置安全机制
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.5
    
    # 获取坐标
    if INPUT_BOX_POS is None:
        print("请将鼠标移动到微信输入框位置...")
        INPUT_BOX_POS = get_mouse_position()
        print()
    
    if SEND_BUTTON_POS is None:
        print("请将鼠标移动到微信发送按钮位置...")
        SEND_BUTTON_POS = get_mouse_position()
        print()
    
    print(f"输入框坐标: {INPUT_BOX_POS}")
    print(f"发送按钮坐标: {SEND_BUTTON_POS}")
    print(f"将发送 {len(MESSAGES)} 条消息，重复 {REPEAT_COUNT} 次")
    print()
    
    # 倒计时
    print("请切换到微信窗口，5秒后开始发送...")
    for i in range(5, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    print("开始发送消息！")
    print()
    
    # 发送消息
    total_sent = 0
    for repeat in range(REPEAT_COUNT):
        print(f"第 {repeat + 1} 轮发送:")
        
        for i, message in enumerate(MESSAGES):
            if send_message(message, INPUT_BOX_POS, SEND_BUTTON_POS):
                total_sent += 1
            
            # 等待间隔（最后一条消息不等待）
            if i < len(MESSAGES) - 1:
                time.sleep(SEND_INTERVAL)
        
        # 轮次间隔
        if repeat < REPEAT_COUNT - 1:
            time.sleep(SEND_INTERVAL)
    
    print()
    print(f"发送完成！共发送了 {total_sent} 条消息")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n程序已被用户中断")
    except Exception as e:
        print(f"\n程序运行出错: {e}")
