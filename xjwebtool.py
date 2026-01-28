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
from pathlib import Path, PurePosixPath
import hashlib
from collections import deque
import shutil

# 设置主题和外观
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class CompleteWebsiteManager(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 设置窗口图标
        self.set_window_icon()
        
        # 窗口设置
        self.title("玄剑公会 - 网站维护工具 v4.0")
        self.geometry("1400x850")
        self.minsize(1200, 700)
        
        # 初始化变量
        self.remote_root_path = ""
        self.local_cache_path = tempfile.mkdtemp(prefix="xuanjian_")
        self.data = {"decisions": [], "weekly": []}
        self.server_data = {"decisions": [], "weekly": []}  # 服务器版本
        self.current_article_id = 0
        self.current_article_content = ""
        
        # SSH/SFTP相关
        self.ssh = None
        self.sftp = None
        self.is_connected = False
        self.connection_config = {}
        
        # 文章缓存和版本控制
        self.article_cache = {}
        self.last_sync_time = None
        self.local_modified = False  # 本地是否有未提交的修改
        self.article_modified = {}   # 记录每篇文章的修改状态
        
        # 文件管理相关
        self.current_remote_path = "/"
        self.file_tree_items = {}
        
        # 文件浏览器历史记录（类似资源管理器）
        self.path_history = deque(maxlen=50)  # 历史路径
        self.path_history_index = -1  # 当前历史索引
        self.forward_history = deque(maxlen=50)  # 前进历史
        
        # 主题设置
        self.theme_var = ctk.StringVar(value="System")
        self.language_var = ctk.StringVar(value="zh")
        
        # 创建界面
        self.setup_ui()
        
        # 绑定关闭事件
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def set_window_icon(self):
        """设置窗口图标"""
        try:
            icon_path = "1.ico"
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
            else:
                # 尝试从程序目录查找
                current_dir = os.path.dirname(os.path.abspath(__file__))
                icon_path = os.path.join(current_dir, "1.ico")
                if os.path.exists(icon_path):
                    self.iconbitmap(icon_path)
        except:
            pass
    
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
        self.main_container.grid_rowconfigure(0, weight=1)  # 只有一行，权重为1
        
        # 显示欢迎界面
        self.show_welcome()
    
    def create_sidebar(self):
        """创建侧边栏"""
        sidebar = ctk.CTkFrame(self, width=260, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        sidebar.grid_rowconfigure(9, weight=1)
        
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
        
        # 导航按钮 - 新增文件管理按钮
        nav_buttons = [
            ("🏠 欢迎", self.show_welcome),
            ("🔌 服务器连接", self.show_connection),
            ("📝 文章编辑", self.show_editor),
            ("📁 文件管理", self.show_file_manager),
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
        quick_frame.grid(row=10, column=0, padx=20, pady=10, sticky="s")
        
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
        
        self.quick_upload_btn = ctk.CTkButton(
            quick_frame,
            text="📤 上传",
            width=120,
            height=35,
            command=self.quick_upload
        )
        self.quick_upload_btn.pack(pady=3)
        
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
        self.sidebar_status.grid(row=11, column=0, padx=20, pady=20, sticky="s")
    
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
            "✅ Git式版本控制",
            "✅ 文件管理和同步",
            "✅ 网站结构检测",
            "✅ 实时同步和上传",
            "✅ 网站分析和统计",
            "✅ 一键备份和恢复"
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
           • 连接成功后自动跳转到文件管理器
        
        2. 文件管理
           • 浏览远程服务器文件
           • 上传、下载、删除文件
           • 创建和管理文件夹
           • 检测网站结构
        
        3. 文章编辑
           • 选择文章类型：公会决策或玄剑周报
           • 选择或新建文章
           • 编辑文章内容和信息
           • 点击"保存"保存到本地缓存
           • 点击"上传"同步到服务器
        
        4. 数据同步
           • 点击"同步"从服务器获取最新数据
           • 自动同步连接后的数据
           • 手动同步需要的数据
        
        5. 网站分析
           • 查看网站统计信息
           • 查看文章发布情况
           • 生成网站报告
        
        6. 系统设置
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
    
    def show_connection(self):
        """显示服务器连接界面"""
        self.clear_main_container()
        
        # 创建主框架，使用grid布局
        main_frame = ctk.CTkFrame(self.main_container)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        
        # 标题区域
        title_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 20))
        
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
        
        # 创建可滚动框架
        scrollable_frame = ctk.CTkScrollableFrame(main_frame, height=600)
        scrollable_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        scrollable_frame.grid_columnconfigure(0, weight=1)
        
        # 连接配置卡片
        config_card = ctk.CTkFrame(scrollable_frame, corner_radius=15)
        config_card.pack(fill="x", padx=5, pady=(0, 15))
        
        ctk.CTkLabel(
            config_card,
            text="连接配置",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(padx=30, pady=(30, 20), anchor="w")
        
        # 配置字段
        fields = [
            ("🌐 主机地址", "host", "localhost", False),
            ("🔢 端口", "port", "22", False),
            ("👤 用户名", "username", "root", False),
            ("🔑 密码", "password", "", True),
            ("📁 网站路径", "path", "/var/www/html", False)
        ]
        
        self.conn_entries = {}
        for label, key, default, is_password in fields:
            field_frame = ctk.CTkFrame(config_card, fg_color="transparent")
            field_frame.pack(fill="x", padx=30, pady=8)
            
            ctk.CTkLabel(
                field_frame,
                text=label,
                font=ctk.CTkFont(size=14),
                width=100
            ).pack(side="left", padx=(0, 15))
            
            if is_password:
                entry = ctk.CTkEntry(
                    field_frame,
                    placeholder_text=f"请输入{label}",
                    show="•",
                    height=40
                )
            else:
                entry = ctk.CTkEntry(
                    field_frame,
                    placeholder_text=f"请输入{label}",
                    height=40
                )
                if default:
                    entry.insert(0, default)
            
            entry.pack(side="left", fill="x", expand=True)
            self.conn_entries[key] = entry
        
        # 连接按钮框架
        button_frame = ctk.CTkFrame(config_card, fg_color="transparent")
        button_frame.pack(padx=30, pady=30)
        
        self.connect_btn = ctk.CTkButton(
            button_frame,
            text="🚀 连接服务器",
            height=50,
            font=ctk.CTkFont(size=16),
            command=self.connect_server,
            width=200
        )
        self.connect_btn.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            button_frame,
            text="🔄 测试连接",
            height=50,
            width=150,
            fg_color="#6c757d",
            command=self.test_connection
        ).pack(side="left")
        
        # 配置管理卡片
        mgmt_card = ctk.CTkFrame(scrollable_frame, corner_radius=15)
        mgmt_card.pack(fill="x", padx=5, pady=(0, 15))
        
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
        history_card = ctk.CTkFrame(scrollable_frame, corner_radius=15)
        history_card.pack(fill="x", padx=5, pady=(0, 15))
        
        ctk.CTkLabel(
            history_card,
            text="连接历史",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(padx=30, pady=(30, 20), anchor="w")
        
        # 历史记录列表框架
        history_list_frame = ctk.CTkFrame(history_card)
        history_list_frame.pack(padx=30, pady=(0, 20), fill="both", expand=True)
        
        # 创建Listbox和滚动条
        listbox_frame = ctk.CTkFrame(history_list_frame)
        listbox_frame.pack(fill="both", expand=True)
        
        self.history_listbox = tk.Listbox(
            listbox_frame,
            bg=ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1],
            fg=ctk.ThemeManager.theme["CTkLabel"]["text_color"][1],
            selectbackground=ctk.ThemeManager.theme["CTkButton"]["fg_color"][1],
            borderwidth=0,
            highlightthickness=0,
            font=('Microsoft YaHei', 11),
            height=6
        )
        self.history_listbox.pack(side="left", fill="both", expand=True, padx=(0, 2))
        
        scrollbar = tk.Scrollbar(listbox_frame, orient="vertical", command=self.history_listbox.yview)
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
            self.current_remote_path = self.remote_root_path
            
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
        
        # 显示文件管理器
        self.show_file_manager()
        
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
        """显示文章编辑器 - 增加Git式版本控制"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            self.show_connection()
            return
        
        self.clear_main_container()
        
        # 编辑器容器
        editor_container = ctk.CTkFrame(self.main_container, corner_radius=0)
        editor_container.pack(fill="both", expand=True, padx=0, pady=0)
        editor_container.grid_columnconfigure(0, weight=1)
        editor_container.grid_rowconfigure(1, weight=1)
        
        # 顶部工具栏
        toolbar = ctk.CTkFrame(editor_container, height=60)
        toolbar.pack(fill="x", padx=20, pady=10)
        
        # 版本控制状态显示
        version_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        version_frame.pack(side="left", padx=(0, 20), pady=10)
        
        self.version_status_label = ctk.CTkLabel(
            version_frame,
            text="🟢 已同步",
            font=ctk.CTkFont(size=12),
            text_color="#28a745"
        )
        self.version_status_label.pack(side="left", padx=(0, 10))
        
        # 版本切换按钮
        self.version_mode = ctk.StringVar(value="local")  # local或server
        
        version_btn_frame = ctk.CTkFrame(version_frame, fg_color="transparent")
        version_btn_frame.pack(side="left")
        
        self.local_version_btn = ctk.CTkButton(
            version_btn_frame,
            text="📱 本地缓存",
            width=100,
            height=30,
            fg_color="#28a745",
            command=lambda: self.switch_version_mode("local")
        )
        self.local_version_btn.pack(side="left", padx=2)
        
        self.server_version_btn = ctk.CTkButton(
            version_btn_frame,
            text="☁️ 服务器版本",
            width=100,
            height=30,
            fg_color="#6c757d",
            command=lambda: self.switch_version_mode("server")
        )
        self.server_version_btn.pack(side="left", padx=2)
        
        # 同步按钮
        sync_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        sync_frame.pack(side="right", padx=10, pady=10)
        
        self.sync_status = ctk.CTkLabel(
            sync_frame,
            text="就绪",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.sync_status.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            sync_frame,
            text="🔄 从服务器拉取",
            width=120,
            height=30,
            command=self.pull_from_server
        ).pack(side="left", padx=2)
        
        # 主编辑区域
        main_editor = ctk.CTkFrame(editor_container)
        main_editor.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # 文章类型和选择
        type_frame = ctk.CTkFrame(main_editor)
        type_frame.pack(fill="x", pady=(0, 10))
        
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
        edit_area.pack(fill="both", expand=True, pady=(0, 10))
        
        # 左侧：内容编辑
        left_frame = ctk.CTkFrame(edit_area)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        ctk.CTkLabel(
            left_frame,
            text="文章内容",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        self.content_text = scrolledtext.ScrolledText(
            left_frame,
            wrap=tk.WORD,
            font=('Microsoft YaHei', 12),
            bg=ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1],
            fg=ctk.ThemeManager.theme["CTkLabel"]["text_color"][1],
            height=25
        )
        self.content_text.pack(padx=20, pady=(0, 20), fill="both", expand=True)
        self.content_text.bind('<KeyRelease>', self.on_content_modified)
        
        # 右侧：文章信息
        right_frame = ctk.CTkFrame(edit_area)
        right_frame.pack(side="right", fill="both", padx=(5, 0))
        
        ctk.CTkLabel(
            right_frame,
            text="文章信息",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        # 文章信息表单
        info_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        info_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        # 标题
        ctk.CTkLabel(info_frame, text="标题:").grid(row=0, column=0, sticky="w", pady=5)
        self.title_entry = ctk.CTkEntry(info_frame)
        self.title_entry.grid(row=0, column=1, padx=(10, 0), pady=5, sticky="ew")
        self.title_entry.bind('<KeyRelease>', self.on_content_modified)
        
        # 日期
        ctk.CTkLabel(info_frame, text="日期:").grid(row=1, column=0, sticky="w", pady=5)
        self.date_entry = ctk.CTkEntry(info_frame, width=120)
        self.date_entry.grid(row=1, column=1, padx=(10, 0), pady=5, sticky="w")
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.bind('<KeyRelease>', self.on_content_modified)
        
        # 发布机构
        ctk.CTkLabel(info_frame, text="发布机构:").grid(row=2, column=0, sticky="w", pady=5)
        self.publisher_entry = ctk.CTkEntry(info_frame)
        self.publisher_entry.grid(row=2, column=1, padx=(10, 0), pady=5, sticky="ew")
        self.publisher_entry.insert(0, "玄剑公会高层管理组")
        self.publisher_entry.bind('<KeyRelease>', self.on_content_modified)
        
        # 标签
        ctk.CTkLabel(info_frame, text="标签:").grid(row=3, column=0, sticky="w", pady=5)
        self.tags_entry = ctk.CTkEntry(info_frame)
        self.tags_entry.grid(row=3, column=1, padx=(10, 0), pady=5, sticky="ew")
        self.tags_entry.bind('<KeyRelease>', self.on_content_modified)
        
        # 图片
        ctk.CTkLabel(info_frame, text="图片:").grid(row=4, column=0, sticky="w", pady=5)
        self.images_entry = ctk.CTkEntry(info_frame)
        self.images_entry.grid(row=4, column=1, padx=(10, 0), pady=5, sticky="ew")
        self.images_entry.bind('<KeyRelease>', self.on_content_modified)
        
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
        
        # 版本信息
        ctk.CTkLabel(info_frame, text="版本状态:").grid(row=7, column=0, sticky="w", pady=5)
        self.version_info_label = ctk.CTkLabel(
            info_frame,
            text="已同步",
            text_color="#28a745"
        )
        self.version_info_label.grid(row=7, column=1, padx=(10, 0), pady=5, sticky="w")
        
        # 配置列权重
        info_frame.grid_columnconfigure(1, weight=1)
        
        # 底部按钮
        button_frame = ctk.CTkFrame(editor_container)
        button_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        # 上传按钮初始为正常颜色
        self.upload_btn_color = "#007bff"
        self.upload_button = ctk.CTkButton(
            button_frame,
            text="📤 上传到服务器",
            height=40,
            fg_color=self.upload_btn_color,
            command=self.upload_article
        )
        
        buttons = [
            ("💾 保存到本地", self.save_article, "#28a745"),
            self.upload_button,
            ("🗑️ 删除文章", self.delete_article, "#dc3545"),
            ("👁️ 预览文章", self.preview_article, "#17a2b8"),
            ("🔄 重置修改", self.reset_article, "#6c757d"),
            ("📋 导出文章", self.export_article, "#ffc107")
        ]
        
        for i, item in enumerate(buttons):
            if isinstance(item, tuple):
                text, command, color = item
                btn = ctk.CTkButton(
                    button_frame,
                    text=text,
                    height=40,
                    fg_color=color,
                    command=command
                )
            else:
                btn = item
            btn.grid(row=0, column=i, padx=5, pady=10, sticky="ew")
        
        # 配置按钮框架列权重
        for i in range(len(buttons)):
            button_frame.grid_columnconfigure(i, weight=1)
        
        # 同步数据
        self.sync_data()
        self.update_upload_button_status()
    
    def on_content_modified(self, event=None):
        """内容修改事件"""
        if self.current_article_id and self.version_mode.get() == "local":
            self.local_modified = True
            self.article_modified[self.current_article_id] = True
            self.update_upload_button_status()
            self.update_word_count()
    
    def update_upload_button_status(self):
        """更新上传按钮状态"""
        if self.local_modified and self.current_article_id in self.article_modified:
            # 有未提交的修改，按钮标红
            self.upload_button.configure(fg_color="#dc3545", text="📤 上传到服务器 (有修改)")
            self.quick_upload_btn.configure(fg_color="#dc3545")
            self.version_status_label.configure(text="🔴 有未提交的修改", text_color="#dc3545")
            self.version_info_label.configure(text="有未提交的修改", text_color="#dc3545")
        else:
            # 已同步，按钮正常
            self.upload_button.configure(fg_color="#007bff", text="📤 上传到服务器")
            self.quick_upload_btn.configure(fg_color="#3a7ebf")
            self.version_status_label.configure(text="🟢 已同步", text_color="#28a745")
            self.version_info_label.configure(text="已同步", text_color="#28a745")
    
    def switch_version_mode(self, mode):
        """切换版本模式"""
        if mode == self.version_mode.get():
            return
        
        if mode == "local":
            # 切换到本地缓存
            self.version_mode.set("local")
            self.local_version_btn.configure(fg_color="#28a745")
            self.server_version_btn.configure(fg_color="#6c757d")
            self.load_local_article()
        else:
            # 切换到服务器版本
            self.version_mode.set("server")
            self.local_version_btn.configure(fg_color="#6c757d")
            self.server_version_btn.configure(fg_color="#28a745")
            self.load_server_article()
    
    def load_local_article(self):
        """加载本地缓存文章"""
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        for article in articles:
            if article.get('id') == self.current_article_id:
                self.load_article_data(article, "local")
                break
    
    def load_server_article(self):
        """加载服务器版本文章"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "无法连接到服务器")
            self.switch_version_mode("local")
            return
        
        article_type = self.article_type.get()
        articles = self.server_data.get(article_type, [])
        
        for article in articles:
            if article.get('id') == self.current_article_id:
                self.load_article_data(article, "server")
                break
    
    def load_article_data(self, article, source="local"):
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
        if content_file:
            try:
                if source == "server":
                    # 从服务器实时获取
                    remote_path = f"{self.remote_root_path}/{content_file}"
                    with self.sftp.open(remote_path, 'r') as f:
                        content = f.read().decode('utf-8')
                else:
                    # 从本地缓存获取
                    content = article.get('content', '')
                    if not content and self.is_connected:
                        # 如果本地没有内容但已连接，尝试从服务器获取
                        try:
                            remote_path = f"{self.remote_root_path}/{content_file}"
                            with self.sftp.open(remote_path, 'r') as f:
                                content = f.read().decode('utf-8')
                            # 更新本地缓存
                            article['content'] = content
                        except:
                            content = "[内容下载失败]"
                
                self.content_text.delete(1.0, tk.END)
                self.content_text.insert(1.0, content)
                self.current_article_content = content
                
                # 标记为未修改
                self.article_modified[self.current_article_id] = False
                self.update_upload_button_status()
                
            except Exception as e:
                print(f"加载文章内容失败: {str(e)}")
                self.content_text.delete(1.0, tk.END)
                self.content_text.insert(1.0, f"[无法读取内容文件: {str(e)}]")
        else:
            # 新文章或没有contentFile
            content = article.get('content', '')
            self.content_text.delete(1.0, tk.END)
            if content:
                self.content_text.insert(1.0, content)
            self.current_article_content = content
        
        self.current_article_id = article.get('id', 0)
        self.article_id_label.configure(text=str(self.current_article_id))
        
        # 更新版本信息
        if source == "server":
            self.version_info_label.configure(text="服务器版本", text_color="#17a2b8")
        else:
            self.version_info_label.configure(text="本地缓存版本", text_color="#28a745")
        
        self.update_word_count()
    
    def sync_data(self):
        """同步数据"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            return
        
        self.sync_status.configure(text="同步中...")
        
        threading.Thread(target=self._sync_thread, daemon=True).start()
    
    def _sync_thread(self):
        """同步线程 - 增强版：下载所有文章内容和文件"""
        try:
            # 同步JSON文件
            json_path = f"{self.remote_root_path}/data/posts.json"
            
            try:
                # 读取远程JSON
                with self.sftp.open(json_path, 'r') as f:
                    json_data = f.read().decode('utf-8')
                    self.server_data = json.loads(json_data)
                
                # 更新本地缓存，深拷贝
                self.data = self.deep_copy_data(self.server_data)
                
                # 遍历所有文章，下载txt文件内容
                for article_type in ["decisions", "weekly"]:
                    articles = self.data.get(article_type, [])
                    for article in articles:
                        content_file = article.get('contentFile', '')
                        if content_file:
                            remote_txt_path = f"{self.remote_root_path}/{content_file}"
                            try:
                                # 下载文章内容
                                with self.sftp.open(remote_txt_path, 'r') as txt_file:
                                    content = txt_file.read().decode('utf-8')
                                    article['content'] = content
                                
                                # 确保本地缓存目录存在
                                local_file_path = os.path.join(self.local_cache_path, content_file.lstrip('/'))
                                local_dir = os.path.dirname(local_file_path)
                                if not os.path.exists(local_dir):
                                    os.makedirs(local_dir, exist_ok=True)
                                
                                # 保存到本地缓存文件
                                with open(local_file_path, 'w', encoding='utf-8') as local_file:
                                    local_file.write(content)
                                    
                                print(f"已同步文章内容: {content_file}")
                                
                            except Exception as e:
                                print(f"下载文章内容失败 {content_file}: {str(e)}")
                                article['content'] = f"[内容下载失败: {str(e)}]"
                
                # 更新文章列表
                self.after(0, self.update_article_list)
                self.after(0, self._on_sync_success)
                
            except FileNotFoundError:
                self.after(0, self._on_sync_no_json)
                
        except Exception as e:
            self.after(0, self._on_sync_error, str(e))
    
    def deep_copy_data(self, data):
        """深拷贝数据"""
        import copy
        return copy.deepcopy(data)
    
    def _on_sync_success(self):
        """同步成功"""
        self.sync_status.configure(text=f"已同步 {datetime.now().strftime('%H:%M:%S')}")
        self.sidebar_status.configure(text="数据已同步")
        self.last_sync_time = datetime.now()
        
        # 重置修改状态
        self.local_modified = False
        self.article_modified.clear()
        self.update_upload_button_status()
        
        messagebox.showinfo("同步成功", "数据已从服务器同步到本地缓存")
    
    def _on_sync_no_json(self):
        """没有JSON文件"""
        self.sync_status.configure(text="无配置文件")
        self.data = {"decisions": [], "weekly": []}
        self.server_data = {"decisions": [], "weekly": []}
        self.update_article_list()
        messagebox.showinfo("提示", "未找到配置文件，已创建新文件")
    
    def _on_sync_error(self, error_msg):
        """同步错误"""
        self.sync_status.configure(text="同步失败")
        messagebox.showerror("同步错误", f"同步失败：\n{error_msg}")
    
    def pull_from_server(self):
        """从服务器拉取最新版本"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            return
        
        if self.local_modified:
            response = messagebox.askyesno("确认拉取", "本地有未保存的修改，拉取会覆盖这些修改。是否继续？")
            if not response:
                return
        
        self.sync_data()
    
    def update_article_list(self):
        """更新文章列表"""
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        titles = [article.get('title', '无标题') for article in articles]
        self.article_combo.configure(values=titles)
        
        if titles:
            self.article_combo.set(titles[0])
            self.load_article_data(articles[0], self.version_mode.get())
        else:
            self.clear_article_form()
    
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
        
        # 新文章标记为已修改
        self.local_modified = True
        self.article_modified[self.current_article_id] = True
        self.update_upload_button_status()
    
    def save_article(self):
        """保存文章到本地缓存"""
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
        safe_title = ''.join(c for c in title if c.isalnum() or c in (' ', '-', '_', '【', '】', '（', '）')).strip()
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
        
        # 保存到本地数据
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
        
        # 标记为已保存但未上传
        self.local_modified = True
        self.article_modified[self.current_article_id] = True
        self.update_upload_button_status()
        
        messagebox.showinfo("保存成功", "文章已保存到本地缓存")
        return True
    
    def upload_article(self):
        """上传文章到服务器"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            return
        
        # 先保存到本地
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
            
            # 获取文章内容
            content = article_data.get('content', '')
            content_file = article_data.get('contentFile', '')
            
            # 上传内容文件（TXT文件）
            if content_file and content:
                remote_txt_path = f"{self.remote_root_path}/{content_file}"
                
                # 确保目录存在
                remote_dir = os.path.dirname(remote_txt_path)
                self.ensure_remote_directory_exists(remote_dir)
                
                # 上传TXT文件
                with self.sftp.open(remote_txt_path, 'w') as f:
                    f.write(content.encode('utf-8'))
                
                print(f"已上传文章内容文件: {content_file}")
            
            # 上传JSON文件
            json_path = f"{self.remote_root_path}/data/posts.json"
            json_dir = os.path.dirname(json_path)
            
            # 确保data目录存在
            self.ensure_remote_directory_exists(json_dir)
            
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
            
            # 更新服务器数据
            self.server_data = upload_data
            
            self.after(0, self._on_upload_success)
            
        except Exception as e:
            self.after(0, self._on_upload_error, str(e))
    
    def ensure_remote_directory_exists(self, remote_dir):
        """确保远程目录存在"""
        parts = remote_dir.split('/')
        current_path = ""
        for part in parts:
            if part:
                current_path = f"{current_path}/{part}" if current_path else f"/{part}"
                try:
                    self.sftp.stat(current_path)
                except FileNotFoundError:
                    self.sftp.mkdir(current_path)
    
    def _on_upload_success(self):
        """上传成功"""
        # 标记为已同步
        self.local_modified = False
        if self.current_article_id in self.article_modified:
            del self.article_modified[self.current_article_id]
        
        self.update_upload_button_status()
        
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
        
        if self.current_article_id in self.article_modified:
            del self.article_modified[self.current_article_id]
        
        self.clear_article_form()
        self.update_article_list()
        
        messagebox.showinfo("删除成功", "文章已删除")
    
    def reset_article(self):
        """重置文章"""
        response = messagebox.askyesno("确认重置", "确定要重置当前文章吗？所有未保存的更改将丢失。")
        if response:
            # 根据当前模式重新加载
            if self.version_mode.get() == "local":
                self.load_local_article()
            else:
                self.load_server_article()
            
            # 重置修改状态
            if self.current_article_id in self.article_modified:
                self.article_modified[self.current_article_id] = False
            self.update_upload_button_status()
    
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
                if self.version_mode.get() == "local":
                    self.load_article_data(article, "local")
                else:
                    self.load_server_article()
                break
    
    def show_file_manager(self):
        """显示文件管理器 - 增加资源管理器回退功能"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            self.show_connection()
            return
        
        self.clear_main_container()
        
        # 文件管理器容器
        file_manager_container = ctk.CTkFrame(self.main_container, corner_radius=0)
        file_manager_container.pack(fill="both", expand=True, padx=0, pady=0)
        
        # 顶部工具栏
        toolbar = ctk.CTkFrame(file_manager_container, height=60)
        toolbar.pack(fill="x", padx=20, pady=10)
        
        # 导航按钮（资源管理器风格）
        nav_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        nav_frame.pack(side="left", padx=(0, 20), pady=10)
        
        # 后退按钮
        self.back_button = ctk.CTkButton(
            nav_frame,
            text="⬅️",
            width=35,
            height=30,
            fg_color="transparent",
            hover_color=("gray70", "gray30"),
            command=self.go_back
        )
        self.back_button.pack(side="left", padx=2)
        
        # 前进按钮
        self.forward_button = ctk.CTkButton(
            nav_frame,
            text="➡️",
            width=35,
            height=30,
            fg_color="transparent",
            hover_color=("gray70", "gray30"),
            command=self.go_forward
        )
        self.forward_button.pack(side="left", padx=2)
        
        # 向上按钮
        self.up_button = ctk.CTkButton(
            nav_frame,
            text="⬆️",
            width=35,
            height=30,
            fg_color="transparent",
            hover_color=("gray70", "gray30"),
            command=self.go_up
        )
        self.up_button.pack(side="left", padx=2)
        
        # 刷新按钮
        ctk.CTkButton(
            nav_frame,
            text="🔄",
            width=35,
            height=30,
            fg_color="transparent",
            hover_color=("gray70", "gray30"),
            command=self.refresh_file_list
        ).pack(side="left", padx=2)
        
        # 地址栏
        address_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        address_frame.pack(side="left", fill="x", expand=True, padx=(0, 10), pady=10)
        
        ctk.CTkLabel(address_frame, text="地址:").pack(side="left", padx=(0, 10))
        
        self.address_var = ctk.StringVar(value=self.current_remote_path)
        self.address_entry = ctk.CTkEntry(
            address_frame,
            textvariable=self.address_var,
            height=30
        )
        self.address_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.address_entry.bind('<Return>', lambda e: self.navigate_to_address())
        
        ctk.CTkButton(
            address_frame,
            text="转到",
            width=50,
            height=30,
            command=self.navigate_to_address
        ).pack(side="left")
        
        # 操作按钮
        op_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        op_frame.pack(side="right", padx=10, pady=10)
        
        ctk.CTkButton(
            op_frame,
            text="📁 新建文件夹",
            width=100,
            height=30,
            command=self.create_directory
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            op_frame,
            text="📤 上传文件",
            width=100,
            height=30,
            command=self.upload_file
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            op_frame,
            text="🔍 检测结构",
            width=100,
            height=30,
            command=self.check_structure
        ).pack(side="left", padx=2)
        
        # 主内容区域
        main_content = ctk.CTkFrame(file_manager_container)
        main_content.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # 左侧文件列表
        left_frame = ctk.CTkFrame(main_content)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        ctk.CTkLabel(
            left_frame,
            text="文件列表",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        # 创建Treeview
        tree_frame = ctk.CTkFrame(left_frame)
        tree_frame.pack(padx=20, pady=(0, 20), fill="both", expand=True)
        
        # Treeview
        self.file_tree = ttk.Treeview(
            tree_frame,
            columns=("size", "type", "modified"),
            selectmode="extended",
            height=20
        )
        
        # 设置列
        self.file_tree.column("#0", width=300, minwidth=200)
        self.file_tree.column("size", width=80, minwidth=60)
        self.file_tree.column("type", width=80, minwidth=60)
        self.file_tree.column("modified", width=120, minwidth=100)
        
        # 设置列标题
        self.file_tree.heading("#0", text="名称", anchor=tk.W)
        self.file_tree.heading("size", text="大小", anchor=tk.W)
        self.file_tree.heading("type", text="类型", anchor=tk.W)
        self.file_tree.heading("modified", text="修改时间", anchor=tk.W)
        
        # 滚动条
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.file_tree.yview)
        self.file_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.file_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        
        # 绑定双击事件
        self.file_tree.bind('<Double-Button-1>', self.on_file_tree_double_click)
        
        # 文件操作按钮
        file_buttons_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        file_buttons_frame.pack(padx=20, pady=(0, 10))
        
        buttons = [
            ("📥 下载", self.download_selected, "#28a745"),
            ("🗑️ 删除", self.delete_selected, "#dc3545"),
            ("📋 复制路径", self.copy_path, "#6c757d"),
            ("📝 重命名", self.rename_file, "#17a2b8")
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = ctk.CTkButton(
                file_buttons_frame,
                text=text,
                height=35,
                fg_color=color,
                command=command
            )
            btn.grid(row=0, column=i, padx=5)
        
        # 右侧信息面板
        right_frame = ctk.CTkFrame(main_content)
        right_frame.pack(side="right", fill="both", padx=(5, 0), expand=False, width=350)
        
        ctk.CTkLabel(
            right_frame,
            text="文件信息",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        # 文件信息显示
        info_frame = ctk.CTkFrame(right_frame)
        info_frame.pack(padx=20, pady=(0, 20), fill="both", expand=True)
        
        self.file_info_labels = {}
        info_items = [
            ("名称:", "name"),
            ("大小:", "size"),
            ("类型:", "type"),
            ("权限:", "permission"),
            ("修改时间:", "modified"),
            ("路径:", "path")
        ]
        
        for i, (label, key) in enumerate(info_items):
            ctk.CTkLabel(
                info_frame,
                text=label,
                font=ctk.CTkFont(size=12, weight="bold")
            ).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            
            self.file_info_labels[key] = ctk.CTkLabel(
                info_frame,
                text="-",
                font=ctk.CTkFont(size=12),
                text_color="gray"
            )
            self.file_info_labels[key].grid(row=i, column=1, padx=10, pady=5, sticky="w")
        
        # 预览区域
        ctk.CTkLabel(
            right_frame,
            text="预览",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(padx=20, pady=(10, 5), anchor="w")
        
        preview_frame = ctk.CTkFrame(right_frame)
        preview_frame.pack(padx=20, pady=(0, 20), fill="both", expand=True)
        
        self.preview_text = scrolledtext.ScrolledText(
            preview_frame,
            wrap=tk.WORD,
            font=('Microsoft YaHei', 10),
            bg=ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1],
            fg=ctk.ThemeManager.theme["CTkLabel"]["text_color"][1],
            height=10
        )
        self.preview_text.pack(padx=5, pady=5, fill="both", expand=True)
        self.preview_text.configure(state="disabled")
        
        # 初始加载文件列表
        self.refresh_file_list()
        
        # 初始化历史记录
        self.add_to_history(self.current_remote_path)
    
    def add_to_history(self, path):
        """添加到历史记录"""
        if not self.path_history or self.path_history[-1] != path:
            self.path_history.append(path)
            self.path_history_index = len(self.path_history) - 1
            self.forward_history.clear()
            self.update_nav_buttons()
    
    def update_nav_buttons(self):
        """更新导航按钮状态"""
        # 后退按钮
        if self.path_history_index > 0:
            self.back_button.configure(state="normal", fg_color="transparent")
        else:
            self.back_button.configure(state="disabled", fg_color=("gray85", "gray25"))
        
        # 前进按钮
        if self.forward_history:
            self.forward_button.configure(state="normal", fg_color="transparent")
        else:
            self.forward_button.configure(state="disabled", fg_color=("gray85", "gray25"))
        
        # 向上按钮
        if self.current_remote_path != "/":
            self.up_button.configure(state="normal", fg_color="transparent")
        else:
            self.up_button.configure(state="disabled", fg_color=("gray85", "gray25"))
    
    def go_back(self):
        """后退"""
        if self.path_history_index > 0:
            # 保存当前位置到前进历史
            self.forward_history.appendleft(self.current_remote_path)
            
            # 后退
            self.path_history_index -= 1
            new_path = self.path_history[self.path_history_index]
            self.current_remote_path = new_path
            self.address_var.set(new_path)
            self.refresh_file_list()
            self.update_nav_buttons()
    
    def go_forward(self):
        """前进"""
        if self.forward_history:
            # 保存当前位置到后退历史
            self.add_to_history(self.current_remote_path)
            
            # 前进
            new_path = self.forward_history.popleft()
            self.current_remote_path = new_path
            self.address_var.set(new_path)
            self.refresh_file_list()
            self.update_nav_buttons()
    
    def go_up(self):
        """向上"""
        if self.current_remote_path == "/":
            return
        
        # 获取父目录
        parent = os.path.dirname(self.current_remote_path.rstrip('/'))
        if not parent:
            parent = "/"
        
        # 添加到历史
        self.add_to_history(self.current_remote_path)
        
        # 切换到父目录
        self.current_remote_path = parent
        self.address_var.set(parent)
        self.refresh_file_list()
        self.update_nav_buttons()
    
    def navigate_to_address(self):
        """导航到地址栏输入的路径"""
        path = self.address_var.get().strip()
        if not path:
            return
        
        # 规范化路径
        if not path.startswith('/'):
            path = '/' + path
        
        # 添加到历史
        self.add_to_history(self.current_remote_path)
        
        # 导航到新路径
        self.current_remote_path = path
        self.refresh_file_list()
        self.update_nav_buttons()
    
    def refresh_file_list(self):
        """刷新文件列表"""
        if not self.is_connected:
            return
        
        # 清空当前树
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
        
        try:
            # 获取当前路径
            current_path = self.current_remote_path
            
            # 获取文件列表
            files = self.sftp.listdir_attr(current_path)
            
            # 先添加目录，再添加文件
            dirs = []
            regular_files = []
            
            for f in files:
                if self.is_directory_attr(f):
                    dirs.append(f)
                else:
                    regular_files.append(f)
            
            # 添加目录
            for f in sorted(dirs, key=lambda x: x.filename.lower()):
                self.add_file_tree_item(f, "directory")
            
            # 添加文件
            for f in sorted(regular_files, key=lambda x: x.filename.lower()):
                self.add_file_tree_item(f, "file")
                
            # 更新地址栏显示
            self.address_var.set(current_path)
            
        except Exception as e:
            messagebox.showerror("错误", f"无法读取目录: {str(e)}")
            # 如果路径无效，回到根目录
            self.current_remote_path = "/"
            self.address_var.set("/")
            self.refresh_file_list()
    
    def on_file_tree_double_click(self, event):
        """文件树双击事件"""
        item = self.file_tree.selection()[0] if self.file_tree.selection() else None
        if not item:
            return
        
        # 获取项目信息
        item_info = self.file_tree_items.get(item, {})
        
        if item_info.get("type") == "directory":
            # 添加到历史
            self.add_to_history(self.current_remote_path)
            
            # 进入目录
            current_path = self.current_remote_path.rstrip('/')
            filename = item_info.get("filename", "")
            new_path = f"{current_path}/{filename}"
            self.current_remote_path = new_path
            self.address_var.set(new_path)
            self.refresh_file_list()
            self.update_nav_buttons()
        else:
            # 如果是文件，预览文件内容
            self.preview_selected_file()
    
    def is_directory_attr(self, f):
        """检查是否为目录"""
        return f.st_mode & 0o40000
    
    def add_file_tree_item(self, f, item_type):
        """添加项目到文件树"""
        size = self.format_size(f.st_size) if item_type == "file" else "<DIR>"
        
        # 格式化修改时间
        modified = datetime.fromtimestamp(f.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
        
        # 添加项目
        item_id = self.file_tree.insert("", "end", text=f.filename, 
                                      values=(size, item_type, modified))
        
        # 存储文件属性
        self.file_tree_items[item_id] = {
            "filename": f.filename,
            "type": item_type,
            "size": f.st_size,
            "modified": modified,
            "permission": oct(f.st_mode)[-3:]
        }
    
    def format_size(self, size):
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"
    
    def preview_selected_file(self):
        """预览选中的文件"""
        item = self.file_tree.selection()[0] if self.file_tree.selection() else None
        if not item:
            return
        
        item_info = self.file_tree_items.get(item, {})
        if item_info.get("type") != "file":
            return
        
        filename = item_info.get("filename", "")
        current_path = self.current_remote_path.rstrip('/')
        file_path = f"{current_path}/{filename}"
        
        try:
            # 获取文件信息
            file_stat = self.sftp.stat(file_path)
            
            # 更新文件信息显示
            self.update_file_info(file_stat, filename, file_path)
            
            # 检查文件大小（限制预览大小为100KB）
            if file_stat.st_size > 100 * 1024:
                self.preview_text.configure(state="normal")
                self.preview_text.delete(1.0, tk.END)
                self.preview_text.insert(1.0, f"文件大小: {self.format_size(file_stat.st_size)}\n文件过大，请下载后查看。")
                self.preview_text.configure(state="disabled")
                return
            
            # 读取文件内容
            with self.sftp.open(file_path, 'r') as f:
                content = f.read()
            
            # 清空并显示内容
            self.preview_text.configure(state="normal")
            self.preview_text.delete(1.0, tk.END)
            
            # 尝试按文本显示
            try:
                if isinstance(content, bytes):
                    content = content.decode('utf-8', errors='replace')
                self.preview_text.insert(1.0, content)
            except:
                self.preview_text.insert(1.0, f"二进制文件，大小: {self.format_size(file_stat.st_size)}\n无法以文本形式预览。")
            
            self.preview_text.configure(state="disabled")
            
        except Exception as e:
            self.preview_text.configure(state="normal")
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, f"无法预览文件: {str(e)}")
            self.preview_text.configure(state="disabled")
    
    def update_file_info(self, file_stat, filename, file_path):
        """更新文件信息显示"""
        # 获取文件权限
        permissions = oct(file_stat.st_mode)[-3:]
        
        # 更新标签
        self.file_info_labels["name"].configure(text=filename)
        self.file_info_labels["size"].configure(text=self.format_size(file_stat.st_size))
        self.file_info_labels["type"].configure(text="文件" if not self.is_directory_stat(file_stat) else "目录")
        self.file_info_labels["permission"].configure(text=permissions)
        self.file_info_labels["modified"].configure(text=datetime.fromtimestamp(file_stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'))
        self.file_info_labels["path"].configure(text=file_path)
    
    def is_directory_stat(self, file_stat):
        """检查文件状态是否为目录"""
        return file_stat.st_mode & 0o40000
    
    def download_selected(self):
        """下载选中的文件"""
        items = self.file_tree.selection()
        if not items:
            messagebox.showinfo("提示", "请先选择要下载的文件")
            return
        
        for item in items:
            item_info = self.file_tree_items.get(item, {})
            if item_info.get("type") == "file":
                filename = item_info.get("filename", "")
                current_path = self.current_remote_path.rstrip('/')
                remote_path = f"{current_path}/{filename}"
                
                # 选择保存位置
                local_path = filedialog.asksaveasfilename(
                    title=f"保存 {filename}",
                    initialfile=filename
                )
                
                if local_path:
                    try:
                        self.sftp.get(remote_path, local_path)
                        messagebox.showinfo("成功", f"文件已下载到: {local_path}")
                    except Exception as e:
                        messagebox.showerror("错误", f"下载失败: {str(e)}")
    
    def delete_selected(self):
        """删除选中的文件或目录"""
        items = self.file_tree.selection()
        if not items:
            messagebox.showinfo("提示", "请先选择要删除的项目")
            return
        
        if not messagebox.askyesno("确认删除", "确定要删除选中的项目吗？"):
            return
        
        for item in items:
            item_info = self.file_tree_items.get(item, {})
            filename = item_info.get("filename", "")
            current_path = self.current_remote_path.rstrip('/')
            remote_path = f"{current_path}/{filename}"
            
            try:
                if item_info.get("type") == "directory":
                    # 删除目录
                    self.delete_directory_recursive(remote_path)
                else:
                    # 删除文件
                    self.sftp.remove(remote_path)
                
            except Exception as e:
                messagebox.showerror("错误", f"删除失败: {str(e)}")
        
        # 刷新文件列表
        self.refresh_file_list()
    
    def delete_directory_recursive(self, remote_path):
        """递归删除目录"""
        for f in self.sftp.listdir_attr(remote_path):
            filepath = f"{remote_path}/{f.filename}"
            
            if self.is_directory_attr(f):
                self.delete_directory_recursive(filepath)
            else:
                self.sftp.remove(filepath)
        
        self.sftp.rmdir(remote_path)
    
    def create_directory(self):
        """创建新目录"""
        dir_name = tk.simpledialog.askstring("新建文件夹", "请输入文件夹名称:")
        if dir_name:
            try:
                current_path = self.current_remote_path.rstrip('/')
                remote_path = f"{current_path}/{dir_name}"
                self.sftp.mkdir(remote_path)
                self.refresh_file_list()
                messagebox.showinfo("成功", f"文件夹 '{dir_name}' 已创建")
            except Exception as e:
                messagebox.showerror("错误", f"创建失败: {str(e)}")
    
    def upload_file(self):
        """上传文件"""
        file_path = filedialog.askopenfilename(
            title="选择要上传的文件"
        )
        
        if file_path:
            filename = os.path.basename(file_path)
            current_path = self.current_remote_path.rstrip('/')
            remote_path = f"{current_path}/{filename}"
            
            try:
                self.sftp.put(file_path, remote_path)
                self.refresh_file_list()
                messagebox.showinfo("成功", f"文件 '{filename}' 已上传")
            except Exception as e:
                messagebox.showerror("错误", f"上传失败: {str(e)}")
    
    def copy_path(self):
        """复制文件路径"""
        item = self.file_tree.selection()[0] if self.file_tree.selection() else None
        if not item:
            return
        
        item_info = self.file_tree_items.get(item, {})
        filename = item_info.get("filename", "")
        current_path = self.current_remote_path.rstrip('/')
        full_path = f"{current_path}/{filename}"
        
        # 复制到剪贴板
        self.clipboard_clear()
        self.clipboard_append(full_path)
        self.sidebar_status.configure(text="路径已复制到剪贴板")
    
    def rename_file(self):
        """重命名文件"""
        item = self.file_tree.selection()[0] if self.file_tree.selection() else None
        if not item:
            messagebox.showinfo("提示", "请先选择要重命名的文件")
            return
        
        item_info = self.file_tree_items.get(item, {})
        old_name = item_info.get("filename", "")
        
        new_name = tk.simpledialog.askstring("重命名", f"请输入新的文件名:\n当前文件名: {old_name}")
        
        if new_name and new_name != old_name:
            try:
                current_path = self.current_remote_path.rstrip('/')
                old_path = f"{current_path}/{old_name}"
                new_path = f"{current_path}/{new_name}"
                
                self.sftp.rename(old_path, new_path)
                self.refresh_file_list()
                messagebox.showinfo("成功", f"文件已重命名为: {new_name}")
            except Exception as e:
                messagebox.showerror("错误", f"重命名失败: {str(e)}")
    
    def check_structure(self):
        """检测网站结构"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            return
        
        try:
            # 获取网站根目录结构
            root_path = self.remote_root_path
            structure = self.get_directory_structure(root_path)
            
            # 显示结构检测结果
            self.show_structure_result(structure)
            
        except Exception as e:
            messagebox.showerror("错误", f"结构检测失败: {str(e)}")
    
    def get_directory_structure(self, path, level=0, max_level=3):
        """递归获取目录结构"""
        if level >= max_level:
            return {"type": "directory", "name": os.path.basename(path), "children": []}
        
        structure = {
            "type": "directory",
            "name": os.path.basename(path) or "/",
            "path": path,
            "children": []
        }
        
        try:
            items = self.sftp.listdir_attr(path)
            
            for item in items:
                item_path = f"{path.rstrip('/')}/{item.filename}"
                
                if self.is_directory_attr(item):
                    # 如果是目录，递归获取
                    child_structure = self.get_directory_structure(item_path, level + 1, max_level)
                    structure["children"].append(child_structure)
                else:
                    # 如果是文件
                    structure["children"].append({
                        "type": "file",
                        "name": item.filename,
                        "size": item.st_size,
                        "modified": datetime.fromtimestamp(item.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                    })
        
        except Exception as e:
            structure["error"] = str(e)
        
        return structure
    
    def show_structure_result(self, structure):
        """显示结构检测结果"""
        result_window = ctk.CTkToplevel(self)
        result_window.title("网站结构检测结果")
        result_window.geometry("800x600")
        
        # 居中显示
        result_window.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 800) // 2
        y = self.winfo_y() + (self.winfo_height() - 600) // 2
        result_window.geometry(f"+{x}+{y}")
        
        # 标题
        title_frame = ctk.CTkFrame(result_window, fg_color="transparent")
        title_frame.pack(padx=20, pady=20, fill="x")
        
        ctk.CTkLabel(
            title_frame,
            text="📁 网站结构检测结果",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(side="left")
        
        # 统计信息
        stats = self.count_structure_items(structure)
        stats_text = f"目录: {stats['dirs']} 个, 文件: {stats['files']} 个, 总大小: {self.format_size(stats['total_size'])}"
        
        ctk.CTkLabel(
            title_frame,
            text=stats_text,
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(side="right")
        
        # 树形视图
        tree_frame = ctk.CTkFrame(result_window)
        tree_frame.pack(padx=20, pady=(0, 20), fill="both", expand=True)
        
        # 创建Treeview
        structure_tree = ttk.Treeview(tree_frame, columns=("size", "type", "modified"), height=20)
        structure_tree.column("#0", width=300)
        structure_tree.column("size", width=100)
        structure_tree.column("type", width=100)
        structure_tree.column("modified", width=150)
        
        structure_tree.heading("#0", text="名称")
        structure_tree.heading("size", text="大小")
        structure_tree.heading("type", text="类型")
        structure_tree.heading("modified", text="修改时间")
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=structure_tree.yview)
        structure_tree.configure(yscrollcommand=scrollbar.set)
        
        structure_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # 填充数据
        self.populate_structure_tree(structure_tree, "", structure)
        
        # 操作按钮
        button_frame = ctk.CTkFrame(result_window, fg_color="transparent")
        button_frame.pack(padx=20, pady=(0, 20))
        
        ctk.CTkButton(
            button_frame,
            text="💾 导出报告",
            width=120,
            command=lambda: self.export_structure_report(structure)
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="📋 复制路径",
            width=120,
            command=lambda: self.copy_structure_path(structure)
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="关闭",
            width=120,
            fg_color="#6c757d",
            command=result_window.destroy
        ).pack(side="left", padx=5)
    
    def count_structure_items(self, structure):
        """统计结构中的项目"""
        stats = {"dirs": 0, "files": 0, "total_size": 0}
        
        def count_recursive(node):
            if node["type"] == "directory":
                stats["dirs"] += 1
                for child in node.get("children", []):
                    count_recursive(child)
            else:
                stats["files"] += 1
                stats["total_size"] += node.get("size", 0)
        
        count_recursive(structure)
        return stats
    
    def populate_structure_tree(self, tree, parent_id, node):
        """填充结构树"""
        node_id = tree.insert(parent_id, "end", 
                             text=node["name"],
                             values=(
                                 self.format_size(node.get("size", 0)),
                                 node["type"],
                                 node.get("modified", "")
                             ))
        
        if node["type"] == "directory":
            for child in node.get("children", []):
                self.populate_structure_tree(tree, node_id, child)
    
    def export_structure_report(self, structure):
        """导出结构报告"""
        file_path = filedialog.asksaveasfilename(
            title="导出结构报告",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("JSON文件", "*.json"), ("所有文件", "*.*")],
            initialfile="网站结构报告.txt"
        )
        
        if file_path:
            try:
                if file_path.endswith('.json'):
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(structure, f, ensure_ascii=False, indent=2)
                else:
                    report = self.generate_text_report(structure)
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(report)
                
                messagebox.showinfo("成功", f"报告已导出到: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")
    
    def generate_text_report(self, structure, indent=0):
        """生成文本报告"""
        indent_str = "  " * indent
        
        if structure["type"] == "directory":
            report = f"{indent_str}📁 {structure['name']}\n"
            for child in structure.get("children", []):
                report += self.generate_text_report(child, indent + 1)
        else:
            size_str = self.format_size(structure.get("size", 0))
            report = f"{indent_str}📄 {structure['name']} ({size_str})\n"
        
        return report
    
    def copy_structure_path(self, structure):
        """复制结构路径"""
        path = structure.get("path", "")
        if path:
            self.clipboard_clear()
            self.clipboard_append(path)
            self.sidebar_status.configure(text="路径已复制到剪贴板")
    
    def show_analytics(self):
        """显示网站分析"""
        self.clear_main_container()
        
        # 分析容器
        analytics_container = ctk.CTkFrame(self.main_container)
        analytics_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 标题
        ctk.CTkLabel(
            analytics_container,
            text="📊 网站分析",
            font=ctk.CTkFont(size=28, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        # 统计卡片
        stats_frame = ctk.CTkFrame(analytics_container)
        stats_frame.pack(fill="x", padx=20, pady=10)
        
        # 文章统计
        ctk.CTkLabel(
            stats_frame,
            text="📈 文章统计",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        decisions_count = len(self.data.get('decisions', []))
        weekly_count = len(self.data.get('weekly', []))
        total_count = decisions_count + weekly_count
        
        stats_grid = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_grid.pack(padx=20, pady=(0, 20))
        
        stats_data = [
            ("📋 总文章数", str(total_count), "#007bff"),
            ("⚖️ 公会决策", str(decisions_count), "#28a745"),
            ("📰 玄剑周报", str(weekly_count), "#17a2b8"),
            ("📅 最后同步", self.last_sync_time.strftime("%Y-%m-%d %H:%M") if self.last_sync_time else "未同步", "#6c757d")
        ]
        
        for i, (title, value, color) in enumerate(stats_data):
            stat_card = ctk.CTkFrame(stats_grid, fg_color=color, corner_radius=10)
            if i < 2:
                stat_card.grid(row=0, column=i, padx=5, pady=5, sticky="nsew")
            else:
                stat_card.grid(row=1, column=i-2, padx=5, pady=5, sticky="nsew")
            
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
        
        # 配置网格列权重
        for i in range(2):
            stats_grid.grid_columnconfigure(i, weight=1)
        
        # 最近文章
        recent_frame = ctk.CTkFrame(analytics_container)
        recent_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            recent_frame,
            text="📰 最近文章",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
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
        recent_list.pack(padx=20, pady=(0, 20))
        
        for i, article in enumerate(recent_articles):
            article_frame = ctk.CTkFrame(recent_list, height=50)
            article_frame.pack(fill="x", pady=2)
            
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
            type_label.pack(side="left", padx=(10, 5), pady=5)
            
            # 文章标题
            title_label = ctk.CTkLabel(
                article_frame,
                text=article.get('title', '无标题'),
                font=ctk.CTkFont(size=12),
                anchor="w"
            )
            title_label.pack(side="left", padx=5, pady=5, fill="x", expand=True)
            
            # 文章日期
            date_label = ctk.CTkLabel(
                article_frame,
                text=article.get('date', ''),
                font=ctk.CTkFont(size=10),
                text_color="gray"
            )
            date_label.pack(side="right", padx=(0, 10), pady=5)
        
        # 操作按钮
        button_frame = ctk.CTkFrame(analytics_container, fg_color="transparent")
        button_frame.pack(padx=20, pady=20)
        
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
        settings_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 标题
        ctk.CTkLabel(
            settings_container,
            text="⚙️ 系统设置",
            font=ctk.CTkFont(size=28, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        # 外观设置
        appearance_frame = ctk.CTkFrame(settings_container)
        appearance_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            appearance_frame,
            text="🎨 外观设置",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        # 主题选择
        theme_frame = ctk.CTkFrame(appearance_frame, fg_color="transparent")
        theme_frame.pack(padx=20, pady=(0, 20))
        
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
        language_frame.pack(padx=20, pady=(0, 20))
        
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
        connection_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            connection_frame,
            text="🔗 连接设置",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        # 连接超时
        timeout_frame = ctk.CTkFrame(connection_frame, fg_color="transparent")
        timeout_frame.pack(padx=20, pady=(0, 20))
        
        ctk.CTkLabel(timeout_frame, text="连接超时(秒):").pack(side="left", padx=(0, 10))
        
        self.timeout_var = ctk.StringVar(value="15")
        timeout_entry = ctk.CTkEntry(timeout_frame, textvariable=self.timeout_var, width=80)
        timeout_entry.pack(side="left")
        
        # 自动同步
        auto_sync_frame = ctk.CTkFrame(connection_frame, fg_color="transparent")
        auto_sync_frame.pack(padx=20, pady=(0, 20))
        
        self.auto_sync_var = ctk.BooleanVar(value=True)
        auto_sync_check = ctk.CTkCheckBox(
            auto_sync_frame,
            text="连接后自动同步",
            variable=self.auto_sync_var
        )
        auto_sync_check.pack(side="left")
        
        # 高级设置
        advanced_frame = ctk.CTkFrame(settings_container)
        advanced_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            advanced_frame,
            text="⚡ 高级设置",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        # 缓存设置
        cache_frame = ctk.CTkFrame(advanced_frame, fg_color="transparent")
        cache_frame.pack(padx=20, pady=(0, 20))
        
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
        about_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            about_frame,
            text="ℹ️ 关于",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(padx=20, pady=(20, 10), anchor="w")
        
        about_text = """
        玄剑公会网站维护工具 v4.0
        
        功能：
        • 远程网站管理
        • 文章编辑和发布
        • 文件管理和同步
        • 网站结构检测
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
        about_label.pack(padx=20, pady=(0, 20), anchor="w")
    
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
                    "server_data": self.server_data,
                    "backup_time": backup_time,
                    "remote_path": self.remote_root_path
                }, f, ensure_ascii=False, indent=2)
            
            messagebox.showinfo("备份成功", f"数据已备份到：\n{backup_path}")
            
        except Exception as e:
            messagebox.showerror("备份失败", f"备份失败：\n{str(e)}")
    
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