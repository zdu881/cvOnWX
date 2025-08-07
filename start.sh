#!/bin/bash

# 微信自动发送消息脚本启动器
echo "=== 微信自动发送消息工具 ==="
echo ""

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 Python3，请先安装 Python3"
    exit 1
fi

# 检查依赖
echo "检查依赖包..."
python3 -c "import pyautogui; import tkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "正在安装依赖包..."
    pip3 install -r requirements.txt
fi

echo "启动程序..."
python3 auto_wechat_sender.py
