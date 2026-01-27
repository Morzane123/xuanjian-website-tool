import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
import os
import threading
from datetime import datetime
import sys
import subprocess
import paramiko
import time
import socket
import webbrowser
import tempfile
import shutil
import base64
import mimetypes

# 设置主题和外观
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class CompleteWebsiteManager(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 窗口设置
        self.title("玄剑公会 - 网站维护工具 v4.0")
        self.geometry("1400x850")
        self.minsize(1200, 700)
        
        # 初始化变量
        self.remote_root_path = ""
        self.local_cache_path = tempfile.mkdtemp(prefix="xuanjian_")
        self.data = {"decisions": [], "weekly": []}
        self.current_article_id = 0
        self.current_article_content = ""
        
        # SSH/SFTP相关
        self.ssh = None
        self.sftp = None
        self.is_connected = False
        self.connection_config = {}
        
        # 文章缓存
        self.article_cache = {}
        self.last_sync_time = None
        
        # 主题设置
        self.theme_var = ctk.StringVar(value="System")
        self.language_var = ctk.StringVar(value="zh")
        
        # 创建界面
        self.setup_ui()
        
        # 绑定关闭事件
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_ui(self):
        """创建用户界面"""
        # 设置网格布局
        self.grid_columnconfigure(0, weight=0)  # 侧边栏
        self.grid_columnconfigure(1, weight=1)  # 主内容区
        self.grid_rowconfigure(0, weight=1)
        
        # 左侧导航栏
        self.create_sidebar()
        
        # 右侧主内容区域
        self.main_container = ctk.CTkFrame(self, corner_radius=0)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(1, weight=1)
        
        # 显示欢迎界面
        self.show_welcome()
    
    def create_sidebar(self):
        """创建侧边栏"""
        sidebar = ctk.CTkFrame(self, width=260, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        sidebar.grid_rowconfigure(8, weight=1)
        
        # Logo区域
        logo_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        ctk.CTkLabel(
            logo_frame,
            text="⚔️ 玄剑公会",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack()
        
        ctk.CTkLabel(
            logo_frame,
            text="网站维护工具 v4.0",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack()
        
        # 服务器状态
        self.server_status_frame = ctk.CTkFrame(sidebar, corner_radius=8)
        self.server_status_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.server_status_label = ctk.CTkLabel(
            self.server_status_frame,
            text="❌ 未连接",
            font=ctk.CTkFont(size=12),
            text_color="#dc3545"
        )
        self.server_status_label.pack(padx=10, pady=10)
        
        self.server_info_label = ctk.CTkLabel(
            self.server_status_frame,
            text="",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        self.server_info_label.pack(padx=10, pady=(0, 10))
        
        # 导航按钮
        nav_buttons = [
            ("🏠 欢迎", self.show_welcome),
            ("🔌 服务器连接", self.show_connection),
            ("📝 文章编辑", self.show_editor),
            ("📊 网站分析", self.show_analytics),
            ("🔧 系统设置", self.show_settings)
        ]
        
        for i, (text, command) in enumerate(nav_buttons, 2):
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                font=ctk.CTkFont(size=14),
                command=command,
                height=45,
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                anchor="w",
                corner_radius=8
            )
            btn.grid(row=i, column=0, padx=20, pady=5, sticky="ew")
        
        # 分隔线
        ctk.CTkFrame(sidebar, height=2, fg_color=("gray70", "gray30")).grid(
            row=len(nav_buttons)+2, column=0, padx=20, pady=15, sticky="ew"
        )
        
        # 快速操作
        quick_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        quick_frame.grid(row=9, column=0, padx=20, pady=10, sticky="s")
        
        ctk.CTkLabel(
            quick_frame,
            text="快速操作",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        
        ctk.CTkButton(
            quick_frame,
            text="🔄 同步",
            width=120,
            height=35,
            command=self.quick_sync
        ).pack(pady=3)
        
        ctk.CTkButton(
            quick_frame,
            text="📤 上传",
            width=120,
            height=35,
            command=self.quick_upload
        ).pack(pady=3)
        
        ctk.CTkButton(
            quick_frame,
            text="💾 备份",
            width=120,
            height=35,
            command=self.quick_backup
        ).pack(pady=3)
        
        # 状态栏
        self.sidebar_status = ctk.CTkLabel(
            sidebar,
            text="就绪",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        self.sidebar_status.grid(row=10, column=0, padx=20, pady=20, sticky="s")
    
    def clear_main_container(self):
        """清除主容器内容"""
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def show_welcome(self):
        """显示欢迎界面"""
        self.clear_main_container()
        
        # 欢迎卡片
        welcome_card = ctk.CTkFrame(self.main_container, corner_radius=20)
        welcome_card.grid(row=0, column=0, sticky="nsew", padx=40, pady=40)
        welcome_card.grid_columnconfigure(0, weight=1)
        welcome_card.grid_rowconfigure(0, weight=1)
        
        content_frame = ctk.CTkFrame(welcome_card, fg_color="transparent")
        content_frame.grid(row=0, column=0, padx=40, pady=40, sticky="nsew")
        
        # 欢迎文本
        ctk.CTkLabel(
            content_frame,
            text="欢迎使用玄剑公会网站维护工具",
            font=ctk.CTkFont(size=36, weight="bold")
        ).pack(pady=(0, 20))
        
        ctk.CTkLabel(
            content_frame,
            text="v4.0 - 简化稳定版",
            font=ctk.CTkFont(size=18),
            text_color="gray"
        ).pack(pady=(0, 40))
        
        # 功能介绍
        features = [
            "✅ 稳定的SSH/SFTP连接",
            "✅ 文章编辑和内容管理",
            "✅ 实时同步和上传",
            "✅ 网站分析和统计",
            "✅ 一键备份和恢复",
            "✅ 多语言和主题支持"
        ]
        
        for feature in features:
            ctk.CTkLabel(
                content_frame,
                text=feature,
                font=ctk.CTkFont(size=16)
            ).pack(anchor="w", pady=8, padx=20)
        
        # 快速开始按钮
        quick_start_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        quick_start_frame.pack(pady=40)
        
        ctk.CTkButton(
            quick_start_frame,
            text="🚀 快速开始",
            height=50,
            font=ctk.CTkFont(size=18),
            command=self.show_connection
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            quick_start_frame,
            text="📖 使用指南",
            height=50,
            font=ctk.CTkFont(size=18),
            fg_color="transparent",
            border_width=2,
            command=self.show_guide
        ).pack(side="left", padx=10)
        
        # 版本信息
        version_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        version_frame.pack(pady=20)
        
        ctk.CTkLabel(
            version_frame,
            text="© 2024 玄剑公会 - 北域工作室",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack()
        
        ctk.CTkLabel(
            version_frame,
            text="开发者: faqiu234, Morzane123",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack()
    
    def show_connection(self):
        """显示服务器连接界面"""
        self.clear_main_container()
        
        # 使用可滚动框架
        scroll_frame = ctk.CTkScrollableFrame(self.main_container, corner_radius=0)
        scroll_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        scroll_frame.grid_columnconfigure(0, weight=1)
        
        # 标题
        title_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=40, pady=(40, 20))
        
        ctk.CTkLabel(
            title_frame,
            text="🔌 服务器连接",
            font=ctk.CTkFont(size=32, weight="bold")
        ).pack(side="left")
        
        ctk.CTkLabel(
            title_frame,
            text="连接到远程服务器",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        ).pack(side="left", padx=(20, 0))
        
        # 连接配置卡片
        config_card = ctk.CTkFrame(scroll_frame, corner_radius=15)
        config_card.grid(row=1, column=0, sticky="ew", padx=40, pady=(0, 20))
        config_card.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            config_card,
            text="连接配置",
            font=ctk.CTkFont(size=22, weight="bold")
        ).grid(row=0, column=0, columnspan=3, padx=30, pady=(30, 20), sticky="w")
        
        # 配置字段
        fields = [
            ("🌐 主机地址", "host", "localhost"),
            ("🔢 端口", "port", "22"),
            ("👤 用户名", "username", "root"),
            ("🔑 密码", "password", "", True),
            ("📁 网站路径", "path", "/var/www/mywebsite")
        ]
        
        self.conn_entries = {}
        for i, (label, key, default, *options) in enumerate(fields, 1):
            ctk.CTkLabel(
                config_card,
                text=label,
                font=ctk.CTkFont(size=14)
            ).grid(row=i, column=0, padx=30, pady=15, sticky="w")
            
            if options and options[0]:  # 密码字段
                entry = ctk.CTkEntry(
                    config_card,
                    placeholder_text=f"请输入{label}",
                    show="•",
                    height=40
                )
            else:
                entry = ctk.CTkEntry(
                    config_card,
                    placeholder_text=f"请输入{label}",
                    height=40
                )
                if default:
                    entry.insert(0, default)
            
            entry.grid(row=i, column=1, padx=(0, 30), pady=15, sticky="ew")
            self.conn_entries[key] = entry
        
        # 连接按钮
        button_frame = ctk.CTkFrame(config_card, fg_color="transparent")
        button_frame.grid(row=len(fields)+1, column=0, columnspan=2, padx=30, pady=30, sticky="ew")
        
        self.connect_btn = ctk.CTkButton(
            button_frame,
            text="🚀 连接服务器",
            height=45,
            font=ctk.CTkFont(size=16),
            command=self.connect_server
        )
        self.connect_btn.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            button_frame,
            text="🔄 测试连接",
            height=45,
            fg_color="#6c757d",
            command=self.test_connection
        ).pack(side="left")
        
        # 配置管理卡片
        mgmt_card = ctk.CTkFrame(scroll_frame, corner_radius=15)
        mgmt_card.grid(row=2, column=0, sticky="ew", padx=40, pady=(0, 20))
        
        ctk.CTkLabel(
            mgmt_card,
            text="配置管理",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(padx=30, pady=(30, 20), anchor="w")
        
        mgmt_buttons = ctk.CTkFrame(mgmt_card, fg_color="transparent")
        mgmt_buttons.pack(padx=30, pady=(0, 30))
        
        ctk.CTkButton(
            mgmt_buttons,
            text="💾 保存配置",
            width=120,
            height=40,
            command=self.save_config
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            mgmt_buttons,
            text="📂 加载配置",
            width=120,
            height=40,
            command=self.load_config
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            mgmt_buttons,
            text="🗑️ 清除配置",
            width=120,
            height=40,
            fg_color="#dc3545",
            command=self.clear_config
        ).pack(side="left", padx=5)
        
        # 历史记录卡片
        history_card = ctk.CTkFrame(scroll_frame, corner_radius=15)
        history_card.grid(row=3, column=0, sticky="ew", padx=40, pady=(0, 40))
        
        ctk.CTkLabel(
            history_card,
            text="连接历史",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(padx=30, pady=(30, 20), anchor="w")
        
        # 历史记录列表
        history_list_frame = ctk.CTkFrame(history_card)
        history_list_frame.pack(padx=30, pady=(0, 20), fill="both", expand=True)
        
        self.history_listbox = tk.Listbox(
            history_list_frame,
            bg=ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1],
            fg=ctk.ThemeManager.theme["CTkLabel"]["text_color"][1],
            selectbackground=ctk.ThemeManager.theme["CTkButton"]["fg_color"][1],
            borderwidth=0,
            highlightthickness=0,
            font=('Microsoft YaHei', 11),
            height=8
        )
        self.history_listbox.pack(side="left", fill="both", expand=True, padx=(0, 2))
        
        scrollbar = tk.Scrollbar(history_list_frame, orient="vertical", command=self.history_listbox.yview)
        self.history_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        
        # 历史记录操作按钮
        history_buttons = ctk.CTkFrame(history_card, fg_color="transparent")
        history_buttons.pack(padx=30, pady=(0, 30))
        
        ctk.CTkButton(
            history_buttons,
            text="📝 加载选中",
            width=100,
            command=self.load_history
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            history_buttons,
            text="🗑️ 删除选中",
            width=100,
            fg_color="#dc3545",
            command=self.delete_history
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            history_buttons,
            text="🧹 清空历史",
            width=100,
            fg_color="#ffc107",
            text_color="black",
            command=self.clear_history
        ).pack(side="left", padx=5)
        
        # 加载历史记录
        self.load_history_list()
    
    def connect_server(self):
        """连接服务器"""
        config = {}
        for key, entry in self.conn_entries.items():
            value = entry.get().strip()
            if not value and key != "password":  # 密码可以为空
                messagebox.showwarning("输入错误", f"请填写{key}")
                return
            config[key] = value
        
        try:
            config["port"] = int(config["port"])
        except ValueError:
            messagebox.showerror("输入错误", "端口必须是数字")
            return
        
        self.connect_btn.configure(state="disabled", text="连接中...")
        self.connection_config = config
        
        threading.Thread(target=self._connect_thread, daemon=True).start()
    
    def _connect_thread(self):
        """连接线程"""
        try:
            # 建立SSH连接
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            self.ssh.connect(
                hostname=self.connection_config["host"],
                port=self.connection_config["port"],
                username=self.connection_config["username"],
                password=self.connection_config["password"],
                timeout=15,
                banner_timeout=15,
                allow_agent=False,
                look_for_keys=False
            )
            
            # 开启SFTP
            self.sftp = self.ssh.open_sftp()
            self.is_connected = True
            self.remote_root_path = self.connection_config["path"]
            
            # 保存历史记录
            self.save_to_history()
            
            self.after(0, self._on_connect_success)
            
        except Exception as e:
            self.after(0, self._on_connect_error, str(e))
    
    def _on_connect_success(self):
        """连接成功"""
        self.connect_btn.configure(text="✅ 已连接", state="normal")
        self.server_status_label.configure(
            text="✅ 已连接",
            text_color="#28a745"
        )
        self.server_info_label.configure(
            text=f"{self.connection_config['username']}@{self.connection_config['host']}"
        )
        self.sidebar_status.configure(text="已连接到服务器")
        
        # 显示编辑器
        self.show_editor()
        
        # 自动同步
        self.sync_data()
    
    def _on_connect_error(self, error_msg):
        """连接失败"""
        self.connect_btn.configure(text="🚀 连接服务器", state="normal")
        self.server_status_label.configure(
            text="❌ 连接失败",
            text_color="#dc3545"
        )
        messagebox.showerror("连接失败", f"无法连接到服务器：\n{error_msg}")
    
    def test_connection(self):
        """测试连接"""
        host = self.conn_entries["host"].get().strip()
        port = self.conn_entries["port"].get().strip()
        
        if not host or not port:
            messagebox.showwarning("输入错误", "请输入主机地址和端口")
            return
        
        try:
            port = int(port)
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex((host, port))
            sock.close()
            
            if result == 0:
                messagebox.showinfo("测试成功", f"✅ 可以连接到 {host}:{port}")
            else:
                messagebox.showwarning("测试失败", f"❌ 无法连接到 {host}:{port}")
                
        except Exception as e:
            messagebox.showerror("测试错误", f"连接测试失败：\n{str(e)}")
    
    def save_config(self):
        """保存配置"""
        config = {}
        for key, entry in self.conn_entries.items():
            config[key] = entry.get()
        
        file_path = filedialog.asksaveasfilename(
            title="保存配置",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(config, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("成功", "配置已保存")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败：\n{str(e)}")
    
    def load_config(self):
        """加载配置"""
        file_path = filedialog.askopenfilename(
            title="加载配置",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                for key, entry in self.conn_entries.items():
                    if key in config:
                        entry.delete(0, tk.END)
                        entry.insert(0, config[key])
                
                messagebox.showinfo("成功", "配置已加载")
            except Exception as e:
                messagebox.showerror("错误", f"加载失败：\n{str(e)}")
    
    def clear_config(self):
        """清除配置"""
        for entry in self.conn_entries.values():
            entry.delete(0, tk.END)
    
    def load_history_list(self):
        """加载历史记录列表"""
        history_file = os.path.join(os.path.expanduser("~"), ".xuanjian_history.json")
        
        if os.path.exists(history_file):
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except:
                self.history = []
        else:
            self.history = []
        
        # 更新列表显示
        self.history_listbox.delete(0, tk.END)
        for item in self.history[-10:]:  # 只显示最近10条
            host = item.get('host', '未知')
            user = item.get('username', '未知')
            time_str = datetime.fromisoformat(item.get('timestamp', '')).strftime('%m-%d %H:%M')
            display = f"{user}@{host} ({time_str})"
            self.history_listbox.insert(tk.END, display)
    
    def save_to_history(self):
        """保存到历史记录"""
        history_item = {
            "host": self.connection_config["host"],
            "port": self.connection_config["port"],
            "username": self.connection_config["username"],
            "path": self.connection_config["path"],
            "timestamp": datetime.now().isoformat()
        }
        
        # 添加到历史记录
        self.history.append(history_item)
        
        # 保持最多20条记录
        if len(self.history) > 20:
            self.history = self.history[-20:]
        
        # 保存到文件
        history_file = os.path.join(os.path.expanduser("~"), ".xuanjian_history.json")
        try:
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except:
            pass
        
        # 刷新列表
        self.load_history_list()
    
    def load_history(self):
        """加载选中的历史记录"""
        selection = self.history_listbox.curselection()
        if not selection:
            messagebox.showwarning("选择错误", "请先选择一条历史记录")
            return
        
        index = selection[0]
        if index < len(self.history):
            item = self.history[-(index+1)]  # 因为是倒序显示
            
            # 更新界面
            self.conn_entries["host"].delete(0, tk.END)
            self.conn_entries["host"].insert(0, item.get('host', ''))
            
            self.conn_entries["port"].delete(0, tk.END)
            self.conn_entries["port"].insert(0, str(item.get('port', 22)))
            
            self.conn_entries["username"].delete(0, tk.END)
            self.conn_entries["username"].insert(0, item.get('username', ''))
            
            self.conn_entries["path"].delete(0, tk.END)
            self.conn_entries["path"].insert(0, item.get('path', '/var/www/html'))
    
    def delete_history(self):
        """删除选中的历史记录"""
        selection = self.history_listbox.curselection()
        if not selection:
            messagebox.showwarning("选择错误", "请先选择一条历史记录")
            return
        
        response = messagebox.askyesno("确认删除", "确定要删除选中的历史记录吗？")
        if not response:
            return
        
        index = selection[0]
        if index < len(self.history):
            del self.history[-(index+1)]
            
            # 保存到文件
            history_file = os.path.join(os.path.expanduser("~"), ".xuanjian_history.json")
            try:
                with open(history_file, 'w', encoding='utf-8') as f:
                    json.dump(self.history, f, ensure_ascii=False, indent=2)
            except:
                pass
            
            # 刷新列表
            self.load_history_list()
    
    def clear_history(self):
        """清空历史记录"""
        response = messagebox.askyesno("确认清空", "确定要清空所有历史记录吗？此操作不可撤销。")
        if response:
            self.history = []
            history_file = os.path.join(os.path.expanduser("~"), ".xuanjian_history.json")
            try:
                with open(history_file, 'w', encoding='utf-8') as f:
                    json.dump([], f)
            except:
                pass
            
            self.load_history_list()
    
    def show_editor(self):
        """显示文章编辑器"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            self.show_connection()
            return
        
        self.clear_main_container()
        
        # 编辑器容器
        editor_container = ctk.CTkFrame(self.main_container, corner_radius=0)
        editor_container.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        editor_container.grid_columnconfigure(0, weight=1)
        editor_container.grid_rowconfigure(1, weight=1)
        
        # 顶部工具栏
        toolbar = ctk.CTkFrame(editor_container, height=60)
        toolbar.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        toolbar.grid_columnconfigure(1, weight=1)
        
        # 路径显示
        ctk.CTkLabel(toolbar, text="路径:").grid(row=0, column=0, padx=(0, 10), pady=10, sticky="w")
        
        path_label = ctk.CTkLabel(
            toolbar,
            text=self.remote_root_path,
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        path_label.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="w")
        
        # 同步按钮
        sync_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        sync_frame.grid(row=0, column=2, padx=10, pady=10)
        
        self.sync_status = ctk.CTkLabel(
            sync_frame,
            text="就绪",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.sync_status.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            sync_frame,
            text="🔄 同步",
            width=80,
            height=30,
            command=self.sync_data
        ).pack(side="left")
        
        # 主编辑区域
        main_editor = ctk.CTkFrame(editor_container)
        main_editor.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        main_editor.grid_columnconfigure(0, weight=1)
        main_editor.grid_rowconfigure(1, weight=1)
        
        # 文章类型和选择
        type_frame = ctk.CTkFrame(main_editor)
        type_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        ctk.CTkLabel(type_frame, text="文章类型:").pack(side="left", padx=20, pady=10)
        
        self.article_type = ctk.StringVar(value="decisions")
        ctk.CTkRadioButton(
            type_frame,
            text="公会决策",
            variable=self.article_type,
            value="decisions",
            command=self.on_type_change
        ).pack(side="left", padx=5, pady=10)
        
        ctk.CTkRadioButton(
            type_frame,
            text="玄剑周报",
            variable=self.article_type,
            value="weekly",
            command=self.on_type_change
        ).pack(side="left", padx=5, pady=10)
        
        # 文章选择
        select_frame = ctk.CTkFrame(type_frame, fg_color="transparent")
        select_frame.pack(side="right", padx=20, pady=10)
        
        ctk.CTkLabel(select_frame, text="选择文章:").pack(side="left", padx=(0, 5))
        
        self.article_var = ctk.StringVar()
        self.article_combo = ctk.CTkComboBox(
            select_frame,
            variable=self.article_var,
            state="readonly",
            width=250,
            command=self.on_article_select
        )
        self.article_combo.pack(side="left", padx=(0, 5))
        
        ctk.CTkButton(
            select_frame,
            text="📝 新建",
            width=60,
            command=self.new_article
        ).pack(side="left")
        
        # 编辑区域
        edit_area = ctk.CTkFrame(main_editor)
        edit_area.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        edit_area.grid_columnconfigure(1, weight=1)
        edit_area.grid_rowconfigure(0, weight=1)
        
        # 左侧：内容编辑
        left_frame = ctk.CTkFrame(edit_area)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        left_frame.grid_columnconfigure(0, weight=1)
        left_frame.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(
            left_frame,
            text="文章内容",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        self.content_text = scrolledtext.ScrolledText(
            left_frame,
            wrap=tk.WORD,
            font=('Microsoft YaHei', 12),
            bg=ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1],
            fg=ctk.ThemeManager.theme["CTkLabel"]["text_color"][1],
            height=25
        )
        self.content_text.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.content_text.bind('<KeyRelease>', self.update_word_count)
        
        # 右侧：文章信息
        right_frame = ctk.CTkFrame(edit_area)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        right_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            right_frame,
            text="文章信息",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 文章信息表单
        info_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        info_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        # 标题
        ctk.CTkLabel(info_frame, text="标题:").grid(row=0, column=0, sticky="w", pady=5)
        self.title_entry = ctk.CTkEntry(info_frame)
        self.title_entry.grid(row=0, column=1, padx=(10, 0), pady=5, sticky="ew")
        
        # 日期
        ctk.CTkLabel(info_frame, text="日期:").grid(row=1, column=0, sticky="w", pady=5)
        self.date_entry = ctk.CTkEntry(info_frame, width=120)
        self.date_entry.grid(row=1, column=1, padx=(10, 0), pady=5, sticky="w")
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # 发布机构
        ctk.CTkLabel(info_frame, text="发布机构:").grid(row=2, column=0, sticky="w", pady=5)
        self.publisher_entry = ctk.CTkEntry(info_frame)
        self.publisher_entry.grid(row=2, column=1, padx=(10, 0), pady=5, sticky="ew")
        self.publisher_entry.insert(0, "玄剑公会高层管理组")
        
        # 标签
        ctk.CTkLabel(info_frame, text="标签:").grid(row=3, column=0, sticky="w", pady=5)
        self.tags_entry = ctk.CTkEntry(info_frame)
        self.tags_entry.grid(row=3, column=1, padx=(10, 0), pady=5, sticky="ew")
        
        # 图片
        ctk.CTkLabel(info_frame, text="图片:").grid(row=4, column=0, sticky="w", pady=5)
        self.images_entry = ctk.CTkEntry(info_frame)
        self.images_entry.grid(row=4, column=1, padx=(10, 0), pady=5, sticky="ew")
        
        # 文章状态
        ctk.CTkLabel(info_frame, text="文章ID:").grid(row=5, column=0, sticky="w", pady=5)
        self.article_id_label = ctk.CTkLabel(
            info_frame,
            text="0",
            text_color="gray"
        )
        self.article_id_label.grid(row=5, column=1, padx=(10, 0), pady=5, sticky="w")
        
        # 字数统计
        ctk.CTkLabel(info_frame, text="字数:").grid(row=6, column=0, sticky="w", pady=5)
        self.word_count_label = ctk.CTkLabel(
            info_frame,
            text="0 字符",
            text_color="gray"
        )
        self.word_count_label.grid(row=6, column=1, padx=(10, 0), pady=5, sticky="w")
        
        # 底部按钮
        button_frame = ctk.CTkFrame(editor_container)
        button_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        buttons = [
            ("💾 保存", self.save_article, "#28a745"),
            ("📤 上传", self.upload_article, "#007bff"),
            ("🗑️ 删除", self.delete_article, "#dc3545"),
            ("👁️ 预览", self.preview_article, "#17a2b8"),
            ("🔄 重置", self.reset_article, "#6c757d"),
            ("📋 导出", self.export_article, "#ffc107")
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = ctk.CTkButton(
                button_frame,
                text=text,
                height=40,
                fg_color=color,
                hover_color=self._darken_color(color),
                command=command
            )
            btn.grid(row=0, column=i, padx=5, pady=10)
    
    def _darken_color(self, color):
        """颜色变暗"""
        # 简单的颜色变暗逻辑
        return color
    
    def sync_data(self):
        """同步数据"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            return
        
        self.sync_status.configure(text="同步中...")
        
        threading.Thread(target=self._sync_thread, daemon=True).start()
    
    def _sync_thread(self):
        """同步线程"""
        try:
            # 同步JSON文件
            json_path = f"{self.remote_root_path}/data/posts.json"
            
            try:
                # 读取远程JSON
                with self.sftp.open(json_path, 'r') as f:
                    json_data = f.read().decode('utf-8')
                    self.data = json.loads(json_data)
                
                # 更新文章列表
                self.after(0, self.update_article_list)
                self.after(0, self._on_sync_success)
                
            except FileNotFoundError:
                self.after(0, self._on_sync_no_json)
                
        except Exception as e:
            self.after(0, self._on_sync_error, str(e))
    
    def _on_sync_success(self):
        """同步成功"""
        self.sync_status.configure(text=f"已同步 {datetime.now().strftime('%H:%M:%S')}")
        self.sidebar_status.configure(text="数据已同步")
        self.last_sync_time = datetime.now()
        
        messagebox.showinfo("同步成功", "数据已从服务器同步")
    
    def _on_sync_no_json(self):
        """没有JSON文件"""
        self.sync_status.configure(text="无配置文件")
        self.data = {"decisions": [], "weekly": []}
        self.update_article_list()
        messagebox.showinfo("提示", "未找到配置文件，已创建新文件")
    
    def _on_sync_error(self, error_msg):
        """同步错误"""
        self.sync_status.configure(text="同步失败")
        messagebox.showerror("同步错误", f"同步失败：\n{error_msg}")
    
    def update_article_list(self):
        """更新文章列表"""
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        titles = [article.get('title', '无标题') for article in articles]
        self.article_combo.configure(values=titles)
        
        if titles:
            self.article_combo.set(titles[0])
            self.load_article_data(articles[0])
        else:
            self.clear_article_form()
    
    def load_article_data(self, article):
        """加载文章数据"""
        self.clear_article_form()
        
        self.title_entry.insert(0, article.get('title', ''))
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, article.get('date', datetime.now().strftime("%Y-%m-%d")))
        self.publisher_entry.delete(0, tk.END)
        self.publisher_entry.insert(0, article.get('publisher', ''))
        
        tags = article.get('tags', [])
        if isinstance(tags, list):
            self.tags_entry.insert(0, ', '.join(tags))
        
        images = article.get('images', [])
        if isinstance(images, list):
            self.images_entry.insert(0, ', '.join(images))
        
        # 获取内容
        content_file = article.get('contentFile', '')
        if content_file and self.is_connected:
            try:
                remote_path = f"{self.remote_root_path}/{content_file}"
                with self.sftp.open(remote_path, 'r') as f:
                    content = f.read().decode('utf-8')
                    self.content_text.delete(1.0, tk.END)
                    self.content_text.insert(1.0, content)
                    self.current_article_content = content
            except:
                self.content_text.delete(1.0, tk.END)
                self.content_text.insert(1.0, "[无法读取内容文件]")
        
        self.current_article_id = article.get('id', 0)
        self.article_id_label.configure(text=str(self.current_article_id))
        self.update_word_count()
    
    def clear_article_form(self):
        """清空文章表单"""
        self.title_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.publisher_entry.delete(0, tk.END)
        self.publisher_entry.insert(0, "玄剑公会高层管理组")
        self.tags_entry.delete(0, tk.END)
        self.images_entry.delete(0, tk.END)
        self.content_text.delete(1.0, tk.END)
        self.current_article_id = 0
        self.current_article_content = ""
        self.article_id_label.configure(text="0")
        self.update_word_count()
    
    def update_word_count(self, event=None):
        """更新字数统计"""
        content = self.content_text.get(1.0, tk.END).strip()
        char_count = len(content)
        word_count = len(content.split())
        self.word_count_label.configure(text=f"{char_count} 字符, {word_count} 词")
    
    def new_article(self):
        """新建文章"""
        if self.content_text.get(1.0, tk.END).strip():
            response = messagebox.askyesnocancel("新建文章", "当前文章有未保存的更改，是否保存？")
            if response is None:
                return
            elif response:
                self.save_article()
        
        self.clear_article_form()
        self.article_combo.set("")
        
        # 生成新ID
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        if articles:
            max_id = max(article.get('id', 0) for article in articles)
            self.current_article_id = max_id + 1
        else:
            self.current_article_id = 1
        
        self.article_id_label.configure(text=str(self.current_article_id))
        self.sidebar_status.configure(text=f"新建文章 ID: {self.current_article_id}")
    
    def save_article(self):
        """保存文章"""
        # 验证输入
        title = self.title_entry.get().strip()
        date = self.date_entry.get().strip()
        publisher = self.publisher_entry.get().strip()
        content = self.content_text.get(1.0, tk.END).strip()
        
        if not all([title, date, publisher, content]):
            messagebox.showwarning("输入错误", "请填写所有必填字段")
            return False
        
        # 处理标签和图片
        tags_str = self.tags_entry.get().strip()
        tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()] if tags_str else []
        
        images_str = self.images_entry.get().strip()
        images = [img.strip() for img in images_str.split(',') if img.strip()] if images_str else []
        
        article_type = self.article_type.get()
        
        # 生成内容文件名
        safe_title = ''.join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_title = safe_title.replace(' ', '_')[:50]
        date_str = date.replace('-', '')
        filename = f"{date_str}_{safe_title}.txt"
        content_file = f"data/{article_type}/{filename}"
        
        # 创建文章数据
        article_data = {
            "id": self.current_article_id,
            "title": title,
            "date": date,
            "publisher": publisher,
            "tags": tags,
            "images": images,
            "contentFile": content_file,
            "content": content  # 临时保存内容
        }
        
        # 保存到数据
        articles = self.data.get(article_type, [])
        
        # 查找是否已存在
        existing_index = -1
        for i, article in enumerate(articles):
            if article.get('id') == self.current_article_id:
                existing_index = i
                break
        
        if existing_index >= 0:
            articles[existing_index] = article_data
        else:
            articles.append(article_data)
        
        self.data[article_type] = articles
        
        # 更新文章列表
        self.update_article_list()
        
        # 缓存内容
        self.current_article_content = content
        
        messagebox.showinfo("保存成功", "文章已保存到本地缓存")
        return True
    
    def upload_article(self):
        """上传文章"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            return
        
        # 先保存
        if not self.save_article():
            return
        
        threading.Thread(target=self._upload_thread, daemon=True).start()
    
    def _upload_thread(self):
        """上传线程"""
        try:
            article_type = self.article_type.get()
            articles = self.data.get(article_type, [])
            article_data = None
            
            # 查找当前文章
            for article in articles:
                if article.get('id') == self.current_article_id:
                    article_data = article
                    break
            
            if not article_data:
                self.after(0, lambda: messagebox.showerror("错误", "未找到文章数据"))
                return
            
            # 上传内容文件
            content = article_data.get('content', '')
            content_file = article_data.get('contentFile', '')
            
            if content_file and content:
                remote_path = f"{self.remote_root_path}/{content_file}"
                
                # 确保目录存在
                remote_dir = os.path.dirname(remote_path)
                try:
                    self.sftp.stat(remote_dir)
                except FileNotFoundError:
                    parts = remote_dir.split('/')
                    path = ''
                    for part in parts:
                        if part:
                            path += '/' + part
                            try:
                                self.sftp.stat(path)
                            except FileNotFoundError:
                                self.sftp.mkdir(path)
                
                # 上传文件
                with self.sftp.open(remote_path, 'w') as f:
                    f.write(content.encode('utf-8'))
            
            # 上传JSON文件
            json_path = f"{self.remote_root_path}/data/posts.json"
            json_dir = os.path.dirname(json_path)
            
            try:
                self.sftp.stat(json_dir)
            except FileNotFoundError:
                self.sftp.mkdir(json_dir)
            
            # 准备上传的数据（移除临时content字段）
            upload_data = {}
            for key, articles_list in self.data.items():
                upload_data[key] = []
                for article in articles_list:
                    article_copy = article.copy()
                    if 'content' in article_copy:
                        del article_copy['content']
                    upload_data[key].append(article_copy)
            
            # 上传JSON
            with self.sftp.open(json_path, 'w') as f:
                json_str = json.dumps(upload_data, ensure_ascii=False, indent=2)
                f.write(json_str.encode('utf-8'))
            
            self.after(0, self._on_upload_success)
            
        except Exception as e:
            self.after(0, self._on_upload_error, str(e))
    
    def _on_upload_success(self):
        """上传成功"""
        messagebox.showinfo("上传成功", "文章已上传到服务器")
        self.sidebar_status.configure(text="文章已上传")
        self.sync_status.configure(text=f"已上传 {datetime.now().strftime('%H:%M')}")
    
    def _on_upload_error(self, error_msg):
        """上传错误"""
        messagebox.showerror("上传错误", f"上传失败：\n{error_msg}")
        self.sidebar_status.configure(text="上传失败")
    
    def delete_article(self):
        """删除文章"""
        if not self.current_article_id:
            messagebox.showwarning("警告", "没有选中任何文章")
            return
        
        response = messagebox.askyesno("确认删除", "确定要删除这篇文章吗？此操作不可撤销。")
        if not response:
            return
        
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        new_articles = [article for article in articles if article.get('id') != self.current_article_id]
        self.data[article_type] = new_articles
        
        self.clear_article_form()
        self.update_article_list()
        
        messagebox.showinfo("删除成功", "文章已删除")
    
    def reset_article(self):
        """重置文章"""
        response = messagebox.askyesno("确认重置", "确定要重置当前文章吗？所有未保存的更改将丢失。")
        if response:
            article_type = self.article_type.get()
            articles = self.data.get(article_type, [])
            
            for article in articles:
                if article.get('id') == self.current_article_id:
                    self.load_article_data(article)
                    break
    
    def preview_article(self):
        """预览文章"""
        if not self.current_article_id:
            messagebox.showwarning("警告", "没有选中任何文章")
            return
        
        # 创建预览窗口
        preview_window = ctk.CTkToplevel(self)
        preview_window.title("文章预览")
        preview_window.geometry("800x600")
        
        # 居中显示
        preview_window.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 800) // 2
        y = self.winfo_y() + (self.winfo_height() - 600) // 2
        preview_window.geometry(f"+{x}+{y}")
        
        # 预览内容
        preview_frame = ctk.CTkFrame(preview_window)
        preview_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        title = self.title_entry.get().strip()
        date = self.date_entry.get().strip()
        publisher = self.publisher_entry.get().strip()
        content = self.content_text.get(1.0, tk.END).strip()
        
        # 预览标题
        ctk.CTkLabel(
            preview_frame,
            text=title,
            font=ctk.CTkFont(size=24, weight="bold"),
            wraplength=750
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        # 预览信息
        info_frame = ctk.CTkFrame(preview_frame, fg_color="transparent")
        info_frame.pack(padx=20, pady=(0, 20), fill="x")
        
        ctk.CTkLabel(
            info_frame,
            text=f"发布日期：{date}",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(side="left", padx=(0, 20))
        
        ctk.CTkLabel(
            info_frame,
            text=f"发布机构：{publisher}",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(side="left")
        
        # 预览内容
        content_frame = ctk.CTkFrame(preview_frame)
        content_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        preview_text = scrolledtext.ScrolledText(
            content_frame,
            wrap=tk.WORD,
            font=('Microsoft YaHei', 12),
            bg="white",
            fg="black",
            borderwidth=0,
            highlightthickness=0
        )
        preview_text.pack(fill="both", expand=True, padx=5, pady=5)
        preview_text.insert(1.0, content)
        preview_text.configure(state="disabled")
    
    def export_article(self):
        """导出文章"""
        if not self.current_article_id:
            messagebox.showwarning("警告", "没有选中任何文章")
            return
        
        content = self.content_text.get(1.0, tk.END).strip()
        title = self.title_entry.get().strip()
        
        if not content or not title:
            messagebox.showwarning("警告", "文章内容或标题为空")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="导出文章",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            initialfile=f"{title}.txt"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("导出成功", f"文章已导出到：\n{file_path}")
            except Exception as e:
                messagebox.showerror("导出错误", f"导出失败：\n{str(e)}")
    
    def on_type_change(self):
        """文章类型改变"""
        self.update_article_list()
    
    def on_article_select(self, choice):
        """选择文章"""
        if not choice:
            return
        
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        for article in articles:
            if article.get('title') == choice:
                self.load_article_data(article)
                break
    
    def show_analytics(self):
        """显示网站分析"""
        self.clear_main_container()
        
        # 分析容器
        analytics_container = ctk.CTkFrame(self.main_container)
        analytics_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        analytics_container.grid_columnconfigure(0, weight=1)
        
        # 标题
        ctk.CTkLabel(
            analytics_container,
            text="📊 网站分析",
            font=ctk.CTkFont(size=28, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 统计卡片
        stats_frame = ctk.CTkFrame(analytics_container)
        stats_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        stats_frame.grid_columnconfigure(0, weight=1)
        
        # 文章统计
        ctk.CTkLabel(
            stats_frame,
            text="📈 文章统计",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        decisions_count = len(self.data.get('decisions', []))
        weekly_count = len(self.data.get('weekly', []))
        total_count = decisions_count + weekly_count
        
        stats_grid = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_grid.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        stats_data = [
            ("📋 总文章数", str(total_count), "#007bff"),
            ("⚖️ 公会决策", str(decisions_count), "#28a745"),
            ("📰 玄剑周报", str(weekly_count), "#17a2b8"),
            ("📅 最后同步", self.last_sync_time.strftime("%Y-%m-%d %H:%M") if self.last_sync_time else "未同步", "#6c757d")
        ]
        
        for i, (title, value, color) in enumerate(stats_data):
            stat_card = ctk.CTkFrame(stats_grid, fg_color=color, corner_radius=10)
            stat_card.grid(row=i//2, column=i%2, padx=5, pady=5, sticky="nsew")
            
            ctk.CTkLabel(
                stat_card,
                text=title,
                font=ctk.CTkFont(size=14),
                text_color="white"
            ).pack(padx=15, pady=(15, 5))
            
            ctk.CTkLabel(
                stat_card,
                text=value,
                font=ctk.CTkFont(size=24, weight="bold"),
                text_color="white"
            ).pack(padx=15, pady=(0, 15))
        
        # 最近文章
        recent_frame = ctk.CTkFrame(analytics_container)
        recent_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        
        ctk.CTkLabel(
            recent_frame,
            text="📰 最近文章",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 获取最近5篇文章
        all_articles = []
        for article_type in ["decisions", "weekly"]:
            for article in self.data.get(article_type, []):
                article_copy = article.copy()
                article_copy['type'] = "决策" if article_type == "decisions" else "周报"
                all_articles.append(article_copy)
        
        # 按日期排序
        all_articles.sort(key=lambda x: x.get('date', ''), reverse=True)
        recent_articles = all_articles[:5]
        
        recent_list = ctk.CTkFrame(recent_frame, fg_color="transparent")
        recent_list.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        for i, article in enumerate(recent_articles):
            article_frame = ctk.CTkFrame(recent_list, height=50)
            article_frame.grid(row=i, column=0, sticky="ew", pady=2)
            article_frame.grid_columnconfigure(1, weight=1)
            
            # 文章类型标签
            type_color = "#28a745" if article['type'] == "决策" else "#17a2b8"
            type_label = ctk.CTkLabel(
                article_frame,
                text=article['type'],
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="white",
                fg_color=type_color,
                corner_radius=5,
                width=40
            )
            type_label.grid(row=0, column=0, padx=(10, 5), pady=5, sticky="w")
            
            # 文章标题
            title_label = ctk.CTkLabel(
                article_frame,
                text=article.get('title', '无标题'),
                font=ctk.CTkFont(size=12),
                anchor="w"
            )
            title_label.grid(row=0, column=1, padx=5, pady=5, sticky="w")
            
            # 文章日期
            date_label = ctk.CTkLabel(
                article_frame,
                text=article.get('date', ''),
                font=ctk.CTkFont(size=10),
                text_color="gray"
            )
            date_label.grid(row=0, column=2, padx=(0, 10), pady=5, sticky="e")
        
        # 操作按钮
        button_frame = ctk.CTkFrame(analytics_container, fg_color="transparent")
        button_frame.grid(row=3, column=0, padx=20, pady=20)
        
        ctk.CTkButton(
            button_frame,
            text="🔄 刷新统计",
            height=40,
            command=self.refresh_analytics
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="📊 生成报告",
            height=40,
            fg_color="#28a745"
        ).pack(side="left", padx=5)
    
    def refresh_analytics(self):
        """刷新分析"""
        self.show_analytics()
    
    def show_settings(self):
        """显示系统设置"""
        self.clear_main_container()
        
        # 设置容器
        settings_container = ctk.CTkFrame(self.main_container)
        settings_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        settings_container.grid_columnconfigure(0, weight=1)
        
        # 标题
        ctk.CTkLabel(
            settings_container,
            text="⚙️ 系统设置",
            font=ctk.CTkFont(size=28, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 外观设置
        appearance_frame = ctk.CTkFrame(settings_container)
        appearance_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        
        ctk.CTkLabel(
            appearance_frame,
            text="🎨 外观设置",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 主题选择
        theme_frame = ctk.CTkFrame(appearance_frame, fg_color="transparent")
        theme_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")
        
        ctk.CTkLabel(theme_frame, text="主题模式:").pack(side="left", padx=(0, 10))
        
        theme_combo = ctk.CTkComboBox(
            theme_frame,
            values=["System", "Light", "Dark"],
            variable=self.theme_var,
            width=150,
            command=self.change_theme
        )
        theme_combo.pack(side="left")
        
        # 语言设置
        language_frame = ctk.CTkFrame(appearance_frame, fg_color="transparent")
        language_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="w")
        
        ctk.CTkLabel(language_frame, text="界面语言:").pack(side="left", padx=(0, 10))
        
        language_combo = ctk.CTkComboBox(
            language_frame,
            values=["zh (中文)", "en (English)"],
            variable=self.language_var,
            width=150,
            command=self.change_language
        )
        language_combo.pack(side="left")
        
        # 连接设置
        connection_frame = ctk.CTkFrame(settings_container)
        connection_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        
        ctk.CTkLabel(
            connection_frame,
            text="🔗 连接设置",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 连接超时
        timeout_frame = ctk.CTkFrame(connection_frame, fg_color="transparent")
        timeout_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")
        
        ctk.CTkLabel(timeout_frame, text="连接超时(秒):").pack(side="left", padx=(0, 10))
        
        self.timeout_var = ctk.StringVar(value="15")
        timeout_entry = ctk.CTkEntry(timeout_frame, textvariable=self.timeout_var, width=80)
        timeout_entry.pack(side="left")
        
        # 自动同步
        auto_sync_frame = ctk.CTkFrame(connection_frame, fg_color="transparent")
        auto_sync_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="w")
        
        self.auto_sync_var = ctk.BooleanVar(value=True)
        auto_sync_check = ctk.CTkCheckBox(
            auto_sync_frame,
            text="连接后自动同步",
            variable=self.auto_sync_var
        )
        auto_sync_check.pack(side="left")
        
        # 高级设置
        advanced_frame = ctk.CTkFrame(settings_container)
        advanced_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=10)
        
        ctk.CTkLabel(
            advanced_frame,
            text="⚡ 高级设置",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 缓存设置
        cache_frame = ctk.CTkFrame(advanced_frame, fg_color="transparent")
        cache_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")
        
        ctk.CTkButton(
            cache_frame,
            text="🧹 清理缓存",
            width=120,
            command=self.clear_cache
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            cache_frame,
            text="🔧 重置设置",
            width=120,
            fg_color="#dc3545",
            command=self.reset_settings
        ).pack(side="left")
        
        # 关于
        about_frame = ctk.CTkFrame(settings_container)
        about_frame.grid(row=4, column=0, sticky="ew", padx=20, pady=10)
        
        ctk.CTkLabel(
            about_frame,
            text="ℹ️ 关于",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        about_text = """
        玄剑公会网站维护工具 v4.0
        
        功能：
        • 远程网站管理
        • 文章编辑和发布
        • 数据同步和备份
        • 网站分析和统计
        
        开发者：玄剑公会技术部
        联系：北域工作室
        
        © 2024 玄剑公会 版权所有
        """
        
        about_label = ctk.CTkLabel(
            about_frame,
            text=about_text,
            font=ctk.CTkFont(size=12),
            justify="left"
        )
        about_label.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")
    
    def change_theme(self, choice):
        """更改主题"""
        ctk.set_appearance_mode(choice)
    
    def change_language(self, choice):
        """更改语言"""
        # 这里可以添加多语言支持
        pass
    
    def clear_cache(self):
        """清理缓存"""
        try:
            if os.path.exists(self.local_cache_path):
                shutil.rmtree(self.local_cache_path)
                self.local_cache_path = tempfile.mkdtemp(prefix="xuanjian_")
                messagebox.showinfo("清理成功", "缓存已清理")
            else:
                messagebox.showinfo("提示", "缓存目录不存在")
        except Exception as e:
            messagebox.showerror("清理失败", f"清理缓存失败：\n{str(e)}")
    
    def reset_settings(self):
        """重置设置"""
        response = messagebox.askyesno("确认重置", "确定要重置所有设置吗？此操作不可撤销。")
        if response:
            self.theme_var.set("System")
            self.language_var.set("zh")
            self.timeout_var.set("15")
            self.auto_sync_var.set(True)
            ctk.set_appearance_mode("System")
            messagebox.showinfo("重置成功", "设置已重置为默认值")
    
    def quick_sync(self):
        """快速同步"""
        if self.is_connected:
            self.sync_data()
        else:
            messagebox.showwarning("未连接", "请先连接到服务器")
    
    def quick_upload(self):
        """快速上传"""
        if self.is_connected:
            self.upload_article()
        else:
            messagebox.showwarning("未连接", "请先连接到服务器")
    
    def quick_backup(self):
        """快速备份"""
        if self.is_connected:
            self.backup_data()
        else:
            messagebox.showwarning("未连接", "请先连接到服务器")
    
    def backup_data(self):
        """备份数据"""
        backup_dir = filedialog.askdirectory(title="选择备份目录")
        if not backup_dir:
            return
        
        backup_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(backup_dir, f"xuanjian_backup_{backup_time}")
        
        try:
            os.makedirs(backup_path, exist_ok=True)
            
            # 保存数据
            with open(os.path.join(backup_path, "data.json"), 'w', encoding='utf-8') as f:
                json.dump({
                    "data": self.data,
                    "backup_time": backup_time,
                    "remote_path": self.remote_root_path
                }, f, ensure_ascii=False, indent=2)
            
            messagebox.showinfo("备份成功", f"数据已备份到：\n{backup_path}")
            
        except Exception as e:
            messagebox.showerror("备份失败", f"备份失败：\n{str(e)}")
    
    def show_guide(self):
        """显示使用指南"""
        guide_window = ctk.CTkToplevel(self)
        guide_window.title("使用指南")
        guide_window.geometry("700x500")
        
        # 居中显示
        guide_window.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 700) // 2
        y = self.winfo_y() + (self.winfo_height() - 500) // 2
        guide_window.geometry(f"+{x}+{y}")
        
        # 指南内容
        guide_frame = ctk.CTkFrame(guide_window)
        guide_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        guide_text = """
        玄剑公会网站维护工具使用指南
        
        1. 连接服务器
           • 输入服务器地址、端口、用户名、密码
           • 点击"连接服务器"按钮
           • 连接成功后自动跳转到文章编辑器
        
        2. 文章编辑
           • 选择文章类型：公会决策或玄剑周报
           • 选择或新建文章
           • 编辑文章内容和信息
           • 点击"保存"保存到本地缓存
           • 点击"上传"同步到服务器
        
        3. 数据同步
           • 点击"同步"从服务器获取最新数据
           • 自动同步连接后的数据
           • 手动同步需要的数据
        
        4. 网站分析
           • 查看网站统计信息
           • 查看文章发布情况
           • 生成网站报告
        
        5. 系统设置
           • 更改界面主题
           • 配置连接参数
           • 清理缓存数据
        
        提示：
        • 确保服务器SSH服务正常运行
        • 定期备份重要数据
        • 操作前请确认数据完整性
        """
        
        guide_label = ctk.CTkLabel(
            guide_frame,
            text=guide_text,
            font=ctk.CTkFont(size=12),
            justify="left",
            wraplength=650
        )
        guide_label.pack(padx=20, pady=20, fill="both", expand=True)
    
    def on_closing(self):
        """关闭窗口"""
        # 断开连接
        if self.ssh:
            try:
                if self.sftp:
                    self.sftp.close()
                self.ssh.close()
            except:
                pass
        
        # 清理临时目录
        try:
            if os.path.exists(self.local_cache_path):
                shutil.rmtree(self.local_cache_path)
        except:
            pass
        
        self.destroy()

def main():
    """主函数"""
    app = CompleteWebsiteManager()
    app.mainloop()

if __name__ == "__main__":
    main()