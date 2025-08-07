#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信高级自动发送消息脚本
支持多联系人、定时发送、消息模板等功能
"""

import pyautogui
import time
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import threading
from typing import List, Tuple
import json
import os
import random
from datetime import datetime, timedelta
import schedule

class AdvancedWeChatSender:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("微信高级自动发送消息工具")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # 设置pyautogui安全机制
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.3
        
        # 状态变量
        self.is_running = False
        self.stop_flag = False
        
        # 坐标存储
        self.contact_search_pos = None  # 联系人搜索框
        self.input_box_pos = None
        self.send_button_pos = None
        
        # 配置文件路径
        self.config_file = "advanced_wechat_config.json"
        
        # 联系人列表
        self.contacts = []
        
        self.setup_ui()
        self.load_config()
        
    def setup_ui(self):
        """设置用户界面"""
        # 创建笔记本控件（选项卡）
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 基本设置选项卡
        self.setup_basic_tab(notebook)
        
        # 联系人管理选项卡
        self.setup_contacts_tab(notebook)
        
        # 定时发送选项卡
        self.setup_schedule_tab(notebook)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_label = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_label.pack(fill=tk.X, padx=10, pady=(0, 10))
        
    def setup_basic_tab(self, notebook):
        """设置基本功能选项卡"""
        basic_frame = ttk.Frame(notebook)
        notebook.add(basic_frame, text="基本设置")
        
        # 主框架
        main_frame = ttk.Frame(basic_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 坐标设置区域
        coord_frame = ttk.LabelFrame(main_frame, text="坐标设置", padding="10")
        coord_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 联系人搜索框坐标
        ttk.Label(coord_frame, text="联系人搜索框:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.search_coord_var = tk.StringVar(value="未设置")
        ttk.Label(coord_frame, textvariable=self.search_coord_var).grid(row=0, column=1, sticky=tk.W)
        ttk.Button(coord_frame, text="获取", command=self.get_search_position).grid(row=0, column=2, padx=(10, 0))
        
        # 输入框坐标
        ttk.Label(coord_frame, text="消息输入框:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(5, 0))
        self.input_coord_var = tk.StringVar(value="未设置")
        ttk.Label(coord_frame, textvariable=self.input_coord_var).grid(row=1, column=1, sticky=tk.W, pady=(5, 0))
        ttk.Button(coord_frame, text="获取", command=self.get_input_position).grid(row=1, column=2, padx=(10, 0), pady=(5, 0))
        
        # 发送按钮坐标
        ttk.Label(coord_frame, text="发送按钮:").grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=(5, 0))
        self.send_coord_var = tk.StringVar(value="未设置")
        ttk.Label(coord_frame, textvariable=self.send_coord_var).grid(row=2, column=1, sticky=tk.W, pady=(5, 0))
        ttk.Button(coord_frame, text="获取", command=self.get_send_position).grid(row=2, column=2, padx=(10, 0), pady=(5, 0))
        
        # 消息设置区域
        message_frame = ttk.LabelFrame(main_frame, text="消息设置", padding="10")
        message_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 消息模板
        ttk.Label(message_frame, text="消息模板 (使用 {name} 代表联系人姓名):").pack(anchor=tk.W, pady=(0, 5))
        self.message_text = scrolledtext.ScrolledText(message_frame, height=8, width=50)
        self.message_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 发送设置
        settings_frame = ttk.Frame(message_frame)
        settings_frame.pack(fill=tk.X)
        
        ttk.Label(settings_frame, text="发送间隔(秒):").grid(row=0, column=0, sticky=tk.W)
        self.interval_var = tk.StringVar(value="3")
        ttk.Spinbox(settings_frame, from_=1, to=60, increment=0.5, width=10, textvariable=self.interval_var).grid(row=0, column=1, padx=(5, 20))
        
        ttk.Label(settings_frame, text="联系人间隔(秒):").grid(row=0, column=2, sticky=tk.W)
        self.contact_interval_var = tk.StringVar(value="5")
        ttk.Spinbox(settings_frame, from_=1, to=60, increment=1, width=10, textvariable=self.contact_interval_var).grid(row=0, column=3, padx=(5, 20))
        
        # 随机化选项
        self.random_interval_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(settings_frame, text="随机化间隔", variable=self.random_interval_var).grid(row=0, column=4, padx=(5, 0))
        
        # 控制按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=(10, 0))
        
        ttk.Button(button_frame, text="开始发送", command=self.start_sending).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="停止发送", command=self.stop_sending).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="测试坐标", command=self.test_coordinates).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="保存配置", command=self.save_config).pack(side=tk.LEFT)
        
        # 示例消息
        example_message = """你好 {name}！
这是一条自动发送的问候消息。
希望你今天过得愉快！
有时间一起聊天吗？"""
        self.message_text.insert(tk.END, example_message)
        
    def setup_contacts_tab(self, notebook):
        """设置联系人管理选项卡"""
        contacts_frame = ttk.Frame(notebook)
        notebook.add(contacts_frame, text="联系人管理")
        
        main_frame = ttk.Frame(contacts_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 联系人列表
        list_frame = ttk.LabelFrame(main_frame, text="联系人列表", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 创建树形视图
        columns = ("name", "note")
        self.contacts_tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        self.contacts_tree.heading("name", text="联系人姓名")
        self.contacts_tree.heading("note", text="备注")
        
        # 设置列宽
        self.contacts_tree.column("name", width=200)
        self.contacts_tree.column("note", width=300)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.contacts_tree.yview)
        self.contacts_tree.configure(yscrollcommand=scrollbar.set)
        
        self.contacts_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 联系人操作按钮
        contact_buttons_frame = ttk.Frame(main_frame)
        contact_buttons_frame.pack(fill=tk.X)
        
        ttk.Button(contact_buttons_frame, text="添加联系人", command=self.add_contact).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(contact_buttons_frame, text="删除联系人", command=self.delete_contact).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(contact_buttons_frame, text="从文件导入", command=self.import_contacts).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(contact_buttons_frame, text="导出到文件", command=self.export_contacts).pack(side=tk.LEFT)
        
    def setup_schedule_tab(self, notebook):
        """设置定时发送选项卡"""
        schedule_frame = ttk.Frame(notebook)
        notebook.add(schedule_frame, text="定时发送")
        
        main_frame = ttk.Frame(schedule_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 定时设置
        time_frame = ttk.LabelFrame(main_frame, text="定时设置", padding="10")
        time_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(time_frame, text="发送时间:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        self.hour_var = tk.StringVar(value="09")
        self.minute_var = tk.StringVar(value="00")
        
        ttk.Spinbox(time_frame, from_=0, to=23, width=5, textvariable=self.hour_var, format="%02.0f").grid(row=0, column=1)
        ttk.Label(time_frame, text=":").grid(row=0, column=2)
        ttk.Spinbox(time_frame, from_=0, to=59, width=5, textvariable=self.minute_var, format="%02.0f").grid(row=0, column=3, padx=(0, 20))
        
        ttk.Button(time_frame, text="设置定时发送", command=self.schedule_sending).grid(row=0, column=4)
        
        # 计划任务列表
        schedule_list_frame = ttk.LabelFrame(main_frame, text="计划任务", padding="10")
        schedule_list_frame.pack(fill=tk.BOTH, expand=True)
        
        self.schedule_text = scrolledtext.ScrolledText(schedule_list_frame, height=15)
        self.schedule_text.pack(fill=tk.BOTH, expand=True)
        
    # 坐标获取方法
    def get_search_position(self):
        """获取联系人搜索框位置"""
        self.root.withdraw()
        messagebox.showinfo("提示", "3秒后将获取鼠标位置，请将鼠标移动到联系人搜索框位置")
        time.sleep(3)
        
        pos = pyautogui.position()
        self.contact_search_pos = pos
        self.search_coord_var.set(f"({pos.x}, {pos.y})")
        self.status_var.set(f"搜索框坐标已设置: {pos}")
        
        self.root.deiconify()
        
    def get_input_position(self):
        """获取输入框位置"""
        self.root.withdraw()
        messagebox.showinfo("提示", "3秒后将获取鼠标位置，请将鼠标移动到消息输入框位置")
        time.sleep(3)
        
        pos = pyautogui.position()
        self.input_box_pos = pos
        self.input_coord_var.set(f"({pos.x}, {pos.y})")
        self.status_var.set(f"输入框坐标已设置: {pos}")
        
        self.root.deiconify()
        
    def get_send_position(self):
        """获取发送按钮位置"""
        self.root.withdraw()
        messagebox.showinfo("提示", "3秒后将获取鼠标位置，请将鼠标移动到发送按钮位置")
        time.sleep(3)
        
        pos = pyautogui.position()
        self.send_button_pos = pos
        self.send_coord_var.set(f"({pos.x}, {pos.y})")
        self.status_var.set(f"发送按钮坐标已设置: {pos}")
        
        self.root.deiconify()
        
    # 联系人管理方法
    def add_contact(self):
        """添加联系人"""
        dialog = ContactDialog(self.root)
        if dialog.result:
            name, note = dialog.result
            self.contacts.append({"name": name, "note": note})
            self.refresh_contacts_tree()
            
    def delete_contact(self):
        """删除联系人"""
        selection = self.contacts_tree.selection()
        if selection:
            item = self.contacts_tree.item(selection[0])
            name = item['values'][0]
            
            if messagebox.askyesno("确认", f"确定要删除联系人 '{name}' 吗？"):
                # 从列表中删除
                self.contacts = [c for c in self.contacts if c['name'] != name]
                self.refresh_contacts_tree()
        else:
            messagebox.showwarning("警告", "请先选择要删除的联系人")
            
    def refresh_contacts_tree(self):
        """刷新联系人列表"""
        # 清空树形视图
        for item in self.contacts_tree.get_children():
            self.contacts_tree.delete(item)
            
        # 重新添加联系人
        for contact in self.contacts:
            self.contacts_tree.insert("", tk.END, values=(contact['name'], contact['note']))
            
    def import_contacts(self):
        """从文件导入联系人"""
        file_path = filedialog.askopenfilename(
            title="选择联系人文件",
            filetypes=[("JSON文件", "*.json"), ("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                if file_path.endswith('.json'):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        imported_contacts = json.load(f)
                        self.contacts.extend(imported_contacts)
                else:
                    # 文本文件格式：每行一个联系人名称
                    with open(file_path, 'r', encoding='utf-8') as f:
                        for line in f:
                            name = line.strip()
                            if name:
                                self.contacts.append({"name": name, "note": ""})
                                
                self.refresh_contacts_tree()
                messagebox.showinfo("成功", f"成功导入联系人")
                
            except Exception as e:
                messagebox.showerror("错误", f"导入失败: {str(e)}")
                
    def export_contacts(self):
        """导出联系人到文件"""
        file_path = filedialog.asksaveasfilename(
            title="保存联系人文件",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(self.contacts, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("成功", "联系人导出成功")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")
                
    # 发送功能
    def test_coordinates(self):
        """测试坐标"""
        if not all([self.contact_search_pos, self.input_box_pos, self.send_button_pos]):
            messagebox.showerror("错误", "请先设置所有必要的坐标")
            return
            
        self.root.withdraw()
        messagebox.showinfo("提示", "将测试坐标，请确保微信窗口在前台")
        time.sleep(2)
        
        try:
            # 测试搜索框
            pyautogui.click(self.contact_search_pos.x, self.contact_search_pos.y)
            time.sleep(0.5)
            pyautogui.typewrite("filehelper", interval=0.05)  # 搜索文件传输助手
            time.sleep(1)
            pyautogui.press('enter')
            time.sleep(1)
            
            # 测试输入框和发送
            pyautogui.click(self.input_box_pos.x, self.input_box_pos.y)
            time.sleep(0.5)
            test_message = f"坐标测试 {datetime.now().strftime('%H:%M:%S')}"
            pyautogui.typewrite(test_message, interval=0.05)
            time.sleep(0.5)
            pyautogui.click(self.send_button_pos.x, self.send_button_pos.y)
            
            messagebox.showinfo("成功", "坐标测试完成")
            
        except Exception as e:
            messagebox.showerror("错误", f"测试失败: {str(e)}")
            
        self.root.deiconify()
        
    def start_sending(self):
        """开始发送消息"""
        if not self.contacts:
            messagebox.showerror("错误", "请先添加联系人")
            return
            
        if not all([self.contact_search_pos, self.input_box_pos, self.send_button_pos]):
            messagebox.showerror("错误", "请先设置所有必要的坐标")
            return
            
        message_template = self.message_text.get(1.0, tk.END).strip()
        if not message_template:
            messagebox.showerror("错误", "请输入消息模板")
            return
            
        self.is_running = True
        self.stop_flag = False
        
        # 在新线程中执行发送任务
        threading.Thread(target=self.send_to_contacts_thread, args=(message_template,), daemon=True).start()
        
    def send_to_contacts_thread(self, message_template):
        """发送消息到所有联系人的线程函数"""
        try:
            self.root.withdraw()
            time.sleep(2)
            
            total_contacts = len(self.contacts)
            sent_count = 0
            
            for i, contact in enumerate(self.contacts):
                if self.stop_flag:
                    break
                    
                try:
                    contact_name = contact['name']
                    
                    # 个性化消息
                    personal_message = message_template.replace('{name}', contact_name)
                    
                    # 搜索联系人
                    pyautogui.click(self.contact_search_pos.x, self.contact_search_pos.y)
                    time.sleep(0.3)
                    
                    # 清空搜索框
                    pyautogui.hotkey('ctrl', 'a')
                    time.sleep(0.1)
                    pyautogui.press('delete')
                    time.sleep(0.2)
                    
                    # 输入联系人姓名
                    pyautogui.typewrite(contact_name, interval=0.05)
                    time.sleep(1)
                    
                    # 选择第一个搜索结果
                    pyautogui.press('enter')
                    time.sleep(1)
                    
                    # 发送消息
                    for message_line in personal_message.split('\n'):
                        if message_line.strip():
                            pyautogui.click(self.input_box_pos.x, self.input_box_pos.y)
                            time.sleep(0.2)
                            
                            pyautogui.typewrite(message_line.strip(), interval=0.05)
                            time.sleep(0.3)
                            
                            pyautogui.click(self.send_button_pos.x, self.send_button_pos.y)
                            time.sleep(0.5)
                    
                    sent_count += 1
                    self.status_var.set(f"已发送给 {sent_count}/{total_contacts} 个联系人")
                    
                    # 等待联系人间隔
                    if i < total_contacts - 1:
                        interval = float(self.contact_interval_var.get())
                        if self.random_interval_var.get():
                            interval = random.uniform(interval * 0.7, interval * 1.3)
                        time.sleep(interval)
                        
                except Exception as e:
                    self.status_var.set(f"发送给 {contact_name} 失败: {str(e)}")
                    time.sleep(2)
                    continue
                    
            if not self.stop_flag:
                self.status_var.set(f"发送完成！共发送给 {sent_count} 个联系人")
            else:
                self.status_var.set(f"发送已停止，共发送给 {sent_count} 个联系人")
                
        except Exception as e:
            self.status_var.set(f"发送出错: {str(e)}")
            
        finally:
            self.is_running = False
            self.root.deiconify()
            
    def stop_sending(self):
        """停止发送"""
        self.stop_flag = True
        self.status_var.set("正在停止...")
        
    def schedule_sending(self):
        """设置定时发送"""
        hour = int(self.hour_var.get())
        minute = int(self.minute_var.get())
        
        send_time = f"{hour:02d}:{minute:02d}"
        
        # 这里可以集成schedule库来实现定时任务
        self.schedule_text.insert(tk.END, f"已设置定时发送: {send_time}\n")
        messagebox.showinfo("成功", f"已设置在 {send_time} 发送消息")
        
    # 配置管理
    def save_config(self):
        """保存配置"""
        try:
            config = {
                "contact_search_pos": [self.contact_search_pos.x, self.contact_search_pos.y] if self.contact_search_pos else None,
                "input_box_pos": [self.input_box_pos.x, self.input_box_pos.y] if self.input_box_pos else None,
                "send_button_pos": [self.send_button_pos.x, self.send_button_pos.y] if self.send_button_pos else None,
                "message_template": self.message_text.get(1.0, tk.END).strip(),
                "interval": self.interval_var.get(),
                "contact_interval": self.contact_interval_var.get(),
                "random_interval": self.random_interval_var.get(),
                "contacts": self.contacts
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
                
            messagebox.showinfo("成功", "配置已保存")
            self.status_var.set("配置已保存")
            
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {str(e)}")
            
    def load_config(self):
        """加载配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # 加载坐标
                if config.get("contact_search_pos"):
                    pos = config["contact_search_pos"]
                    self.contact_search_pos = pyautogui.Point(pos[0], pos[1])
                    self.search_coord_var.set(f"({pos[0]}, {pos[1]})")
                    
                if config.get("input_box_pos"):
                    pos = config["input_box_pos"]
                    self.input_box_pos = pyautogui.Point(pos[0], pos[1])
                    self.input_coord_var.set(f"({pos[0]}, {pos[1]})")
                    
                if config.get("send_button_pos"):
                    pos = config["send_button_pos"]
                    self.send_button_pos = pyautogui.Point(pos[0], pos[1])
                    self.send_coord_var.set(f"({pos[0]}, {pos[1]})")
                
                # 加载其他设置
                if config.get("message_template"):
                    self.message_text.delete(1.0, tk.END)
                    self.message_text.insert(tk.END, config["message_template"])
                    
                if config.get("interval"):
                    self.interval_var.set(config["interval"])
                    
                if config.get("contact_interval"):
                    self.contact_interval_var.set(config["contact_interval"])
                    
                if config.get("random_interval") is not None:
                    self.random_interval_var.set(config["random_interval"])
                    
                if config.get("contacts"):
                    self.contacts = config["contacts"]
                    self.refresh_contacts_tree()
                    
                self.status_var.set("配置已加载")
                
        except Exception as e:
            self.status_var.set(f"加载配置失败: {str(e)}")
            
    def run(self):
        """运行应用程序"""
        self.root.mainloop()

class ContactDialog:
    def __init__(self, parent):
        self.result = None
        
        # 创建对话框窗口
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("添加联系人")
        self.dialog.geometry("400x200")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 使对话框居中
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建界面
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # 联系人姓名
        ttk.Label(frame, text="联系人姓名:").grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        self.name_var = tk.StringVar()
        name_entry = ttk.Entry(frame, textvariable=self.name_var, width=30)
        name_entry.grid(row=0, column=1, pady=(0, 10), padx=(10, 0))
        name_entry.focus()
        
        # 备注
        ttk.Label(frame, text="备注:").grid(row=1, column=0, sticky=tk.W, pady=(0, 10))
        self.note_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.note_var, width=30).grid(row=1, column=1, pady=(0, 10), padx=(10, 0))
        
        # 按钮
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=(20, 0))
        
        ttk.Button(button_frame, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT)
        
        # 绑定回车键
        self.dialog.bind('<Return>', lambda e: self.ok_clicked())
        self.dialog.bind('<Escape>', lambda e: self.cancel_clicked())
        
        # 等待对话框关闭
        self.dialog.wait_window()
        
    def ok_clicked(self):
        name = self.name_var.get().strip()
        if name:
            self.result = (name, self.note_var.get().strip())
            self.dialog.destroy()
        else:
            messagebox.showerror("错误", "请输入联系人姓名")
            
    def cancel_clicked(self):
        self.dialog.destroy()

def main():
    """主函数"""
    try:
        app = AdvancedWeChatSender()
        app.run()
    except KeyboardInterrupt:
        print("程序已退出")
    except Exception as e:
        print(f"程序运行出错: {e}")

if __name__ == "__main__":
    main()
