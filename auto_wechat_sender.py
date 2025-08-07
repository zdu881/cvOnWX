#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信自动发送消息脚本
使用pyautogui库实现自动化操作
"""

import pyautogui
import time
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
from typing import List, Tuple
import json
import os

class WeChatAutoSender:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("微信自动发送消息工具")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # 设置pyautogui安全机制
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.5
        
        # 状态变量
        self.is_running = False
        self.stop_flag = False
        
        # 坐标存储
        self.input_box_pos = None
        self.send_button_pos = None
        
        # 配置文件路径
        self.config_file = "wechat_sender_config.json"
        
        self.setup_ui()
        self.load_config()
        
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="微信自动发送消息工具", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # 坐标设置区域
        coord_frame = ttk.LabelFrame(main_frame, text="坐标设置", padding="10")
        coord_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        coord_frame.columnconfigure(1, weight=1)
        
        # 输入框坐标
        ttk.Label(coord_frame, text="输入框坐标:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.input_coord_var = tk.StringVar(value="未设置")
        ttk.Label(coord_frame, textvariable=self.input_coord_var).grid(row=0, column=1, sticky=tk.W)
        ttk.Button(coord_frame, text="获取", command=self.get_input_position).grid(row=0, column=2, padx=(10, 0))
        
        # 发送按钮坐标
        ttk.Label(coord_frame, text="发送按钮坐标:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(5, 0))
        self.send_coord_var = tk.StringVar(value="未设置")
        ttk.Label(coord_frame, textvariable=self.send_coord_var).grid(row=1, column=1, sticky=tk.W, pady=(5, 0))
        ttk.Button(coord_frame, text="获取", command=self.get_send_position).grid(row=1, column=2, padx=(10, 0), pady=(5, 0))
        
        # 消息设置区域
        message_frame = ttk.LabelFrame(main_frame, text="消息设置", padding="10")
        message_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        message_frame.columnconfigure(0, weight=1)
        message_frame.rowconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # 消息内容
        ttk.Label(message_frame, text="消息内容 (每行一条消息):").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.message_text = scrolledtext.ScrolledText(message_frame, height=8, width=50)
        self.message_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 发送设置
        settings_frame = ttk.Frame(message_frame)
        settings_frame.grid(row=2, column=0, sticky=(tk.W, tk.E))
        
        ttk.Label(settings_frame, text="发送间隔(秒):").grid(row=0, column=0, sticky=tk.W)
        self.interval_var = tk.StringVar(value="2")
        interval_spinbox = ttk.Spinbox(settings_frame, from_=0.5, to=60, increment=0.5, width=10, textvariable=self.interval_var)
        interval_spinbox.grid(row=0, column=1, padx=(5, 20))
        
        ttk.Label(settings_frame, text="重复次数:").grid(row=0, column=2, sticky=tk.W)
        self.repeat_var = tk.StringVar(value="1")
        repeat_spinbox = ttk.Spinbox(settings_frame, from_=1, to=1000, increment=1, width=10, textvariable=self.repeat_var)
        repeat_spinbox.grid(row=0, column=3, padx=(5, 0))
        
        # 控制按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=(10, 0))
        
        self.start_button = ttk.Button(button_frame, text="开始发送", command=self.start_sending)
        self.start_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_button = ttk.Button(button_frame, text="停止发送", command=self.stop_sending, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="测试坐标", command=self.test_coordinates).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="保存配置", command=self.save_config).pack(side=tk.LEFT)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_label.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # 示例消息
        example_messages = [
            "你好！这是一条自动发送的消息",
            "今天天气真不错呢",
            "有时间一起聊天吗？",
            "祝你工作顺利！"
        ]
        self.message_text.insert(tk.END, "\n".join(example_messages))
        
    def get_input_position(self):
        """获取输入框位置"""
        self.root.withdraw()  # 隐藏主窗口
        messagebox.showinfo("提示", "3秒后将获取鼠标位置，请将鼠标移动到微信输入框位置")
        time.sleep(3)
        
        pos = pyautogui.position()
        self.input_box_pos = pos
        self.input_coord_var.set(f"({pos.x}, {pos.y})")
        self.status_var.set(f"输入框坐标已设置: {pos}")
        
        self.root.deiconify()  # 显示主窗口
        
    def get_send_position(self):
        """获取发送按钮位置"""
        self.root.withdraw()
        messagebox.showinfo("提示", "3秒后将获取鼠标位置，请将鼠标移动到微信发送按钮位置")
        time.sleep(3)
        
        pos = pyautogui.position()
        self.send_button_pos = pos
        self.send_coord_var.set(f"({pos.x}, {pos.y})")
        self.status_var.set(f"发送按钮坐标已设置: {pos}")
        
        self.root.deiconify()
        
    def test_coordinates(self):
        """测试坐标是否正确"""
        if not self.input_box_pos or not self.send_button_pos:
            messagebox.showerror("错误", "请先设置输入框和发送按钮的坐标")
            return
            
        self.root.withdraw()
        messagebox.showinfo("提示", "将测试坐标点击，请确保微信窗口在前台")
        time.sleep(2)
        
        try:
            # 点击输入框
            pyautogui.click(self.input_box_pos.x, self.input_box_pos.y)
            time.sleep(0.5)
            
            # 输入测试消息
            test_message = f"坐标测试消息 {time.strftime('%H:%M:%S')} - 请忽略"
            pyautogui.typewrite(test_message, interval=0.05)
            time.sleep(0.5)
            
            # 点击发送按钮
            pyautogui.click(self.send_button_pos.x, self.send_button_pos.y)
            
            self.status_var.set("坐标测试完成")
            messagebox.showinfo("成功", "坐标测试完成，如果成功发送了测试消息，说明坐标设置正确")
            
        except Exception as e:
            messagebox.showerror("错误", f"坐标测试失败: {str(e)}")
            
        self.root.deiconify()
        
    def start_sending(self):
        """开始发送消息"""
        if not self.input_box_pos or not self.send_button_pos:
            messagebox.showerror("错误", "请先设置输入框和发送按钮的坐标")
            return
            
        messages = self.message_text.get(1.0, tk.END).strip().split('\n')
        messages = [msg.strip() for msg in messages if msg.strip()]
        
        if not messages:
            messagebox.showerror("错误", "请输入要发送的消息")
            return
            
        try:
            interval = float(self.interval_var.get())
            repeat_count = int(self.repeat_var.get())
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
            return
            
        self.is_running = True
        self.stop_flag = False
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        
        # 在新线程中执行发送任务
        threading.Thread(target=self.send_messages_thread, args=(messages, interval, repeat_count), daemon=True).start()
        
    def send_messages_thread(self, messages: List[str], interval: float, repeat_count: int):
        """发送消息的线程函数"""
        try:
            self.root.withdraw()
            time.sleep(2)  # 给用户时间切换到微信窗口
            
            total_messages = len(messages) * repeat_count
            sent_count = 0
            
            for repeat in range(repeat_count):
                if self.stop_flag:
                    break
                    
                for i, message in enumerate(messages):
                    if self.stop_flag:
                        break
                        
                    try:
                        # 点击输入框
                        pyautogui.click(self.input_box_pos.x, self.input_box_pos.y)
                        time.sleep(0.2)
                        
                        # 清空输入框（选择全部内容并删除）
                        pyautogui.hotkey('ctrl', 'a')
                        time.sleep(0.1)
                        pyautogui.press('delete')
                        time.sleep(0.1)
                        
                        # 输入消息
                        pyautogui.typewrite(message, interval=0.05)
                        time.sleep(0.2)
                        
                        # 点击发送按钮
                        pyautogui.click(self.send_button_pos.x, self.send_button_pos.y)
                        
                        sent_count += 1
                        self.status_var.set(f"已发送 {sent_count}/{total_messages} 条消息")
                        
                        # 等待间隔时间
                        if i < len(messages) - 1 or repeat < repeat_count - 1:
                            time.sleep(interval)
                            
                    except Exception as e:
                        self.status_var.set(f"发送失败: {str(e)}")
                        break
                        
            if not self.stop_flag:
                self.status_var.set(f"发送完成！共发送 {sent_count} 条消息")
            else:
                self.status_var.set(f"发送已停止，共发送 {sent_count} 条消息")
                
        except Exception as e:
            self.status_var.set(f"发送出错: {str(e)}")
            
        finally:
            self.is_running = False
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            self.root.deiconify()
            
    def stop_sending(self):
        """停止发送消息"""
        self.stop_flag = True
        self.status_var.set("正在停止...")
        
    def save_config(self):
        """保存配置到文件"""
        try:
            config = {
                "input_box_pos": [self.input_box_pos.x, self.input_box_pos.y] if self.input_box_pos else None,
                "send_button_pos": [self.send_button_pos.x, self.send_button_pos.y] if self.send_button_pos else None,
                "messages": self.message_text.get(1.0, tk.END).strip(),
                "interval": self.interval_var.get(),
                "repeat_count": self.repeat_var.get()
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
                
            messagebox.showinfo("成功", "配置已保存到文件")
            self.status_var.set("配置已保存")
            
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {str(e)}")
            
    def load_config(self):
        """从文件加载配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # 加载坐标
                if config.get("input_box_pos"):
                    pos = config["input_box_pos"]
                    self.input_box_pos = pyautogui.Point(pos[0], pos[1])
                    self.input_coord_var.set(f"({pos[0]}, {pos[1]})")
                    
                if config.get("send_button_pos"):
                    pos = config["send_button_pos"]
                    self.send_button_pos = pyautogui.Point(pos[0], pos[1])
                    self.send_coord_var.set(f"({pos[0]}, {pos[1]})")
                
                # 加载其他设置
                if config.get("messages"):
                    self.message_text.delete(1.0, tk.END)
                    self.message_text.insert(tk.END, config["messages"])
                    
                if config.get("interval"):
                    self.interval_var.set(config["interval"])
                    
                if config.get("repeat_count"):
                    self.repeat_var.set(config["repeat_count"])
                    
                self.status_var.set("配置已加载")
                
        except Exception as e:
            self.status_var.set(f"加载配置失败: {str(e)}")
        
    def run(self):
        """运行应用程序"""
        self.root.mainloop()

def main():
    """主函数"""
    try:
        app = WeChatAutoSender()
        app.run()
    except KeyboardInterrupt:
        print("程序已退出")
    except Exception as e:
        print(f"程序运行出错: {e}")

if __name__ == "__main__":
    main()
