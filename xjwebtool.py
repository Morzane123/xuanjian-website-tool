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
import hashlib
from pathlib import Path
import webbrowser
import tempfile
import shutil
import stat

# 设置主题和外观
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class RemoteWebsiteManager(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 窗口设置
        self.title("玄剑公会 - 远程网站维护工具 v3.0")
        self.geometry("1400x900")
        self.minsize(1200, 800)
        
        # 初始化变量
        self.remote_root_path = ""
        self.local_cache_path = tempfile.mkdtemp(prefix="xuanjian_")
        self.data = {"decisions": [], "weekly": []}
        self.current_article_id = 0
        self.original_articles = {}
        
        # SSH/SFTP相关
        self.ssh = None
        self.sftp = None
        self.is_connected = False
        self.upload_queue = []
        self.download_queue = []
        
        # 连接信息
        self.connection_info = {}
        
        # 网站状态
        self.site_structure = {}
        self.site_stats = {}
        self.last_sync_time = None
        
        # 历史连接
        self.history = []
        
        # 创建界面
        self.setup_ui()
        
        # 加载默认配置
        self.load_default_settings()
        
        # 绑定关闭事件
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # 定时自动保存
        self.after(30000, self.auto_save_cache)
    
    def setup_ui(self):
        """创建用户界面"""
        # 设置网格布局
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # 左侧导航栏
        self.create_sidebar()
        
        # 右侧主内容区域
        self.main_container = ctk.CTkFrame(self, corner_radius=0)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(1, weight=1)
        
        # 显示服务器连接界面
        self.show_server_connection()
    
    def create_sidebar(self):
        """创建侧边栏"""
        sidebar = ctk.CTkFrame(self, width=280, corner_radius=0)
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
            text="远程网站维护工具",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack()
        
        # 服务器状态
        self.server_status_frame = ctk.CTkFrame(sidebar, corner_radius=8)
        self.server_status_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.server_status_label = ctk.CTkLabel(
            self.server_status_frame,
            text="❌ 服务器未连接",
            font=ctk.CTkFont(size=12),
            text_color="#dc3545"
        )
        self.server_status_label.pack(padx=10, pady=10)
        
        # 连接信息
        self.connection_info_label = ctk.CTkLabel(
            self.server_status_frame,
            text="",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        self.connection_info_label.pack(padx=10, pady=(0, 10))
        
        # 导航按钮
        nav_buttons = [
            ("🔌 服务器连接", self.show_server_connection),
            ("📝 文章编辑器", self.show_editor),
            ("📤 文件管理", self.show_file_manager),
            ("🚀 一键部署", self.show_deployment),
            ("📊 网站分析", self.show_analytics),
            ("⚙️ 系统设置", self.show_settings)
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
            row=len(nav_buttons)+2, column=0, padx=20, pady=20, sticky="ew"
        )
        
        # 快速操作
        quick_actions_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        quick_actions_frame.grid(row=9, column=0, padx=20, pady=10, sticky="s")
        
        ctk.CTkLabel(
            quick_actions_frame,
            text="快速操作",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        
        ctk.CTkButton(
            quick_actions_frame,
            text="🌐 预览网站",
            width=120,
            height=35,
            command=self.preview_website
        ).pack(pady=5)
        
        ctk.CTkButton(
            quick_actions_frame,
            text="🔄 同步所有",
            width=120,
            height=35,
            command=self.sync_all
        ).pack(pady=5)
        
        ctk.CTkButton(
            quick_actions_frame,
            text="💾 备份网站",
            width=120,
            height=35,
            command=self.backup_site
        ).pack(pady=5)
        
        # 状态栏
        self.status_label = ctk.CTkLabel(
            sidebar,
            text="就绪",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        self.status_label.grid(row=10, column=0, padx=20, pady=20, sticky="s")
    
    def clear_main_container(self):
        """清除主容器内容"""
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def show_server_connection(self):
        """显示服务器连接界面"""
        self.clear_main_container()
        
        # 顶部标题
        title_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=40, pady=(40, 20))
        
        ctk.CTkLabel(
            title_frame,
            text="🔌 服务器连接",
            font=ctk.CTkFont(size=32, weight="bold")
        ).pack(side="left")
        
        ctk.CTkLabel(
            title_frame,
            text="连接到远程服务器以管理网站",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        ).pack(side="left", padx=(20, 0))
        
        # 主内容区域
        content_frame = ctk.CTkFrame(self.main_container)
        content_frame.grid(row=1, column=0, sticky="nsew", padx=40, pady=(0, 40))
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_rowconfigure(3, weight=1)
        
        # 服务器设置卡片
        server_card = ctk.CTkFrame(content_frame, corner_radius=12)
        server_card.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        server_card.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            server_card,
            text="服务器配置",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, columnspan=2, padx=30, pady=(30, 20), sticky="w")
        
        # 连接字段
        fields = [
            ("🌐 主机地址", "主机名或IP地址", "localhost"),
            ("🔢 端口", "SSH端口 (默认: 22)", "22"),
            ("👤 用户名", "服务器用户名", "root"),
            ("🔑 密码", "服务器密码", ""),
            ("📁 远程路径", "网站根目录路径", "/var/www/html")
        ]
        
        self.connection_entries = {}
        for i, (label, placeholder, default) in enumerate(fields, 1):
            # 标签
            ctk.CTkLabel(
                server_card,
                text=label,
                font=ctk.CTkFont(size=14)
            ).grid(row=i, column=0, padx=30, pady=15, sticky="w")
            
            # 输入框
            if label == "🔑 密码":
                entry = ctk.CTkEntry(
                    server_card,
                    placeholder_text=placeholder,
                    show="*",
                    height=40
                )
            else:
                entry = ctk.CTkEntry(
                    server_card,
                    placeholder_text=placeholder,
                    height=40
                )
                entry.insert(0, default)
            
            entry.grid(row=i, column=1, padx=(0, 30), pady=15, sticky="ew")
            self.connection_entries[label] = entry
        
        # 连接按钮
        self.connect_btn = ctk.CTkButton(
            server_card,
            text="🚀 连接服务器",
            height=45,
            font=ctk.CTkFont(size=16),
            command=self.connect_server
        )
        self.connect_btn.grid(row=len(fields)+1, column=0, columnspan=2, 
                            padx=30, pady=30, sticky="ew")
        
        # 保存配置按钮
        ctk.CTkButton(
            server_card,
            text="💾 保存配置",
            height=35,
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "gray90"),
            command=self.save_connection_config
        ).grid(row=len(fields)+2, column=0, columnspan=2, 
               padx=30, pady=(0, 30), sticky="ew")
        
        # 配置管理区域
        config_card = ctk.CTkFrame(content_frame, corner_radius=12)
        config_card.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))
        
        ctk.CTkLabel(
            config_card,
            text="配置管理",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(padx=30, pady=(30, 20), anchor="w")
        
        config_buttons_frame = ctk.CTkFrame(config_card, fg_color="transparent")
        config_buttons_frame.pack(padx=30, pady=(0, 30))
        
        ctk.CTkButton(
            config_buttons_frame,
            text="📋 导入配置",
            width=120,
            command=self.import_config
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            config_buttons_frame,
            text="📤 导出配置",
            width=120,
            command=self.export_config
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            config_buttons_frame,
            text="🔄 测试连接",
            width=120,
            command=self.test_connection
        ).pack(side="left", padx=5)
        
        # 历史连接
        history_card = ctk.CTkFrame(content_frame, corner_radius=12)
        history_card.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        history_card.grid_columnconfigure(0, weight=1)
        history_card.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(
            history_card,
            text="历史连接",
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(row=0, column=0, padx=30, pady=(30, 20), sticky="w")
        
        # 历史连接列表
        history_frame = ctk.CTkFrame(history_card)
        history_frame.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="nsew")
        history_frame.grid_columnconfigure(0, weight=1)
        history_frame.grid_rowconfigure(0, weight=1)
        
        self.history_listbox = tk.Listbox(
            history_frame,
            bg=ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1],
            fg=ctk.ThemeManager.theme["CTkLabel"]["text_color"][1],
            selectbackground=ctk.ThemeManager.theme["CTkButton"]["fg_color"][1],
            borderwidth=0,
            highlightthickness=0,
            font=('Microsoft YaHei', 11)
        )
        self.history_listbox.grid(row=0, column=0, sticky="nsew")
        
        # 滚动条
        history_scrollbar = tk.Scrollbar(history_frame, orient="vertical", command=self.history_listbox.yview)
        self.history_listbox.config(yscrollcommand=history_scrollbar.set)
        history_scrollbar.grid(row=0, column=1, sticky="ns")
        
        # 历史连接按钮
        history_buttons_frame = ctk.CTkFrame(history_card, fg_color="transparent")
        history_buttons_frame.grid(row=2, column=0, padx=30, pady=(0, 30), sticky="ew")
        
        ctk.CTkButton(
            history_buttons_frame,
            text="📝 加载选中",
            width=100,
            command=self.load_selected_history
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            history_buttons_frame,
            text="🗑️ 删除选中",
            width=100,
            command=self.delete_history
        ).pack(side="left", padx=5)
        
        # 加载历史连接
        self.load_connection_history()
    
    def check_connection(self):
        """检查连接是否活跃"""
        if not self.ssh or not self.sftp:
            return False
        
        try:
            # 发送一个简单的命令测试连接
            self.sftp.stat(".")
            return True
        except:
            return False
    
    def reconnect(self):
        """重新连接服务器"""
        if not self.connection_info:
            return False
        
        try:
            self.disconnect_server()
            
            # 重新连接
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            # 添加keepalive设置
            self.ssh.connect(
                hostname=self.connection_info["host"],
                port=self.connection_info["port"],
                username=self.connection_info["username"],
                password=self.connection_info["password"],
                timeout=30,  # 增加超时时间
                banner_timeout=30,
                allow_agent=False,
                look_for_keys=False
            )
            
            # 设置keepalive
            transport = self.ssh.get_transport()
            if transport:
                transport.set_keepalive(60)  # 每60秒发送keepalive包
            
            self.sftp = self.ssh.open_sftp()
            self.is_connected = True
            
            # 重新测试路径
            try:
                self.sftp.stat(self.connection_info["remote_path"])
            except FileNotFoundError:
                messagebox.showwarning("警告", f"远程路径不存在: {self.connection_info['remote_path']}")
                return False
            
            return True
            
        except Exception as e:
            print(f"重新连接失败: {e}")
            return False
    
    def connect_server(self):
        """连接服务器"""
        host = self.connection_entries["🌐 主机地址"].get().strip()
        port = self.connection_entries["🔢 端口"].get().strip()
        username = self.connection_entries["👤 用户名"].get().strip()
        password = self.connection_entries["🔑 密码"].get().strip()
        remote_path = self.connection_entries["📁 远程路径"].get().strip()
        
        if not all([host, port, username]):
            messagebox.showerror("错误", "请填写主机地址、端口和用户名！")
            return
        
        try:
            port = int(port)
        except ValueError:
            messagebox.showerror("错误", "端口号必须是数字！")
            return
        
        self.connect_btn.configure(state="disabled", text="连接中...")
        
        threading.Thread(
            target=self._connect_server_thread,
            args=(host, port, username, password, remote_path),
            daemon=True
        ).start()
    
    def _connect_server_thread(self, host, port, username, password, remote_path):
        """连接服务器线程"""
        try:
            # 连接SSH
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            # 保存连接信息
            self.connection_info = {
                "host": host,
                "port": port,
                "username": username,
                "password": password,
                "remote_path": remote_path
            }
            
            # 连接参数
            self.ssh.connect(
                hostname=host,
                port=port,
                username=username,
                password=password,
                timeout=30,  # 增加超时时间
                banner_timeout=30,
                allow_agent=False,
                look_for_keys=False
            )
            
            # 设置keepalive
            transport = self.ssh.get_transport()
            if transport:
                transport.set_keepalive(60)  # 每60秒发送keepalive包
            
            # 打开SFTP
            self.sftp = self.ssh.open_sftp()
            self.is_connected = True
            self.remote_root_path = remote_path
            
            # 测试路径
            try:
                self.sftp.stat(remote_path)
            except FileNotFoundError:
                messagebox.showwarning("警告", f"远程路径不存在: {remote_path}")
                self.disconnect_server()
                return
            
            # 更新UI
            self.after(0, self._on_connect_success, host, port, username)
            
            # 扫描网站结构
            self.scan_site_structure()
            
            # 同步数据
            self.sync_from_server()
            
        except Exception as e:
            self.after(0, self._on_connect_error, str(e))
    
    def _on_connect_success(self, host, port, username):
        """连接成功"""
        self.connect_btn.configure(text="✅ 已连接", state="normal")
        self.server_status_label.configure(
            text=f"✅ 已连接到 {host}",
            text_color="#28a745"
        )
        self.connection_info_label.configure(
            text=f"{username}@{host}:{port}"
        )
        
        # 保存到历史记录
        self.save_to_history(host, port, username, self.remote_root_path)
        
        # 显示编辑器
        self.show_editor()
    
    def _on_connect_error(self, error_msg):
        """连接失败"""
        self.connect_btn.configure(text="🚀 连接服务器", state="normal")
        self.server_status_label.configure(
            text="❌ 连接失败",
            text_color="#dc3545"
        )
        self.connection_info_label.configure(text="")
        messagebox.showerror("连接错误", f"连接失败:\n{error_msg}")
    
    def disconnect_server(self):
        """断开服务器连接"""
        if self.ssh:
            try:
                if self.sftp:
                    self.sftp.close()
                self.ssh.close()
            except:
                pass
        
        self.ssh = None
        self.sftp = None
        self.is_connected = False
        self.connection_info = {}
        
        if hasattr(self, 'server_status_label'):
            self.server_status_label.configure(
                text="❌ 服务器未连接",
                text_color="#dc3545"
            )
            self.connection_info_label.configure(text="")
    
    def scan_site_structure(self):
        """扫描网站结构"""
        try:
            structure = {
                "files": [],
                "directories": [],
                "stats": {}
            }
            
            # 扫描根目录
            self._scan_directory(self.remote_root_path, structure)
            
            self.site_structure = structure
            
            # 计算统计信息
            self.calculate_site_stats()
            
        except Exception as e:
            print(f"扫描网站结构失败: {e}")
    
    def _scan_directory(self, remote_path, structure, depth=0, max_depth=3):
        """递归扫描目录"""
        if depth > max_depth:
            return
        
        try:
            # 检查连接
            if not self.check_connection():
                if not self.reconnect():
                    print(f"连接已断开且无法重新连接，停止扫描: {remote_path}")
                    return
            
            items = self.sftp.listdir_attr(remote_path)
            
            for item in items:
                item_path = f"{remote_path}/{item.filename}"
                
                if stat.S_ISDIR(item.st_mode):
                    # 目录
                    structure["directories"].append({
                        "path": item_path,
                        "name": item.filename,
                        "size": item.st_size,
                        "modified": item.st_mtime
                    })
                    
                    # 递归扫描子目录
                    if depth < max_depth:
                        # 添加延迟避免连接断开
                        time.sleep(0.05)
                        self._scan_directory(item_path, structure, depth + 1, max_depth)
                else:
                    # 文件
                    structure["files"].append({
                        "path": item_path,
                        "name": item.filename,
                        "size": item.st_size,
                        "modified": item.st_mtime,
                        "type": self._get_file_type(item.filename)
                    })
        except Exception as e:
            print(f"扫描目录失败 {remote_path}: {e}")
    
    def _get_file_type(self, filename):
        """获取文件类型"""
        ext = os.path.splitext(filename)[1].lower()
        
        if ext in ['.html', '.htm']:
            return "html"
        elif ext in ['.js']:
            return "javascript"
        elif ext in ['.css']:
            return "css"
        elif ext in ['.json']:
            return "json"
        elif ext in ['.txt']:
            return "text"
        elif ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
            return "image"
        else:
            return "other"
    
    def calculate_site_stats(self):
        """计算网站统计信息"""
        stats = {
            "total_files": len(self.site_structure.get("files", [])),
            "total_dirs": len(self.site_structure.get("directories", [])),
            "total_size": 0,
            "html_files": 0,
            "image_files": 0,
            "text_files": 0,
            "other_files": 0
        }
        
        for file_info in self.site_structure.get("files", []):
            stats["total_size"] += file_info.get("size", 0)
            
            file_type = file_info.get("type", "other")
            if file_type == "html":
                stats["html_files"] += 1
            elif file_type == "image":
                stats["image_files"] += 1
            elif file_type == "text":
                stats["text_files"] += 1
            else:
                stats["other_files"] += 1
        
        self.site_stats = stats
    
    def sync_from_server(self):
        """从服务器同步数据"""
        if not self.is_connected:
            return
        
        if hasattr(self, 'sync_status_label'):
            self.sync_status_label.configure(text="🔄 同步中...")
        
        threading.Thread(
            target=self._sync_from_server_thread,
            daemon=True
        ).start()
    
    def _sync_from_server_thread(self):
        """同步线程"""
        try:
            # 检查连接
            if not self.check_connection():
                if not self.reconnect():
                    self.after(0, lambda: messagebox.showerror("同步错误", "连接已断开且无法重新连接"))
                    return
            
            # 同步JSON文件
            remote_json_path = f"{self.remote_root_path}/data/posts.json"
            local_json_path = os.path.join(self.local_cache_path, "posts.json")
            
            if self._file_exists_on_server(remote_json_path):
                # 下载JSON文件
                self.sftp.get(remote_json_path, local_json_path)
                
                # 加载JSON数据
                with open(local_json_path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                
                # 同步文章内容文件
                self._sync_article_files()
                
                self.last_sync_time = datetime.now()
                
                self.after(0, self._on_sync_complete)
            else:
                self.after(0, self._on_sync_no_json)
                
        except Exception as e:
            self.after(0, self._on_sync_error, str(e))
    
    def _file_exists_on_server(self, remote_path):
        """检查文件是否存在于服务器"""
        try:
            self.sftp.stat(remote_path)
            return True
        except FileNotFoundError:
            return False
        except Exception as e:
            print(f"检查文件失败 {remote_path}: {e}")
            return False
    
    def _sync_article_files(self):
        """同步文章文件"""
        # 为每种类型同步
        for article_type in ["decisions", "weekly"]:
            for article in self.data.get(article_type, []):
                content_file = article.get('contentFile', '')
                if content_file:
                    remote_file_path = f"{self.remote_root_path}/{content_file}"
                    local_file_path = os.path.join(self.local_cache_path, content_file)
                    
                    # 确保本地目录存在
                    os.makedirs(os.path.dirname(local_file_path), exist_ok=True)
                    
                    if self._file_exists_on_server(remote_file_path):
                        try:
                            # 添加延迟避免连接断开
                            time.sleep(0.1)
                            self.sftp.get(remote_file_path, local_file_path)
                        except Exception as e:
                            print(f"同步文件失败 {remote_file_path}: {e}")
    
    def _on_sync_complete(self):
        """同步完成"""
        if hasattr(self, 'sync_status_label'):
            self.sync_status_label.configure(text=f"✅ 已同步 {datetime.now().strftime('%H:%M:%S')}")
        
        # 更新文章列表
        self.load_articles_list()
        
        # 更新统计信息
        self.update_stats_display()
        
        messagebox.showinfo("同步完成", "已从服务器同步最新数据")
    
    def _on_sync_no_json(self):
        """未找到JSON文件"""
        if hasattr(self, 'sync_status_label'):
            self.sync_status_label.configure(text="⚠️ 未找到配置文件")
        messagebox.showinfo("提示", "未找到配置文件，将创建新的配置文件")
        
        # 创建默认数据
        self.data = {"decisions": [], "weekly": []}
        self.load_articles_list()
    
    def _on_sync_error(self, error_msg):
        """同步错误"""
        if hasattr(self, 'sync_status_label'):
            self.sync_status_label.configure(text="❌ 同步失败")
        messagebox.showerror("同步错误", f"同步失败:\n{error_msg}")
    
    def load_articles_list(self):
        """加载文章列表"""
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        # 保存原始文章数据
        self.original_articles = {}
        for article in articles:
            self.original_articles[article.get('id', 0)] = article.copy()
        
        # 更新下拉框
        titles = [article.get('title', '无标题') for article in articles]
        if hasattr(self, 'article_combo'):
            self.article_combo.configure(values=titles)
            if titles:
                self.article_combo.set(titles[0])
                self.load_article_data(articles[0])
            else:
                self.clear_form()
        
        # 更新统计信息
        self.update_stats_display()
    
    def update_stats_display(self):
        """更新统计显示"""
        decisions_count = len(self.data.get('decisions', []))
        weekly_count = len(self.data.get('weekly', []))
        
        if hasattr(self, 'stats_label'):
            self.stats_label.configure(
                text=f"决策: {decisions_count} | 周报: {weekly_count}"
            )
    
    def load_article_data(self, article):
        """加载文章数据"""
        self.clear_form()
        
        # 加载基础信息
        if hasattr(self, 'title_entry'):
            self.title_entry.delete(0, tk.END)
            self.title_entry.insert(0, article.get('title', ''))
        
        if hasattr(self, 'date_entry'):
            self.date_entry.delete(0, tk.END)
            date_value = article.get('date', datetime.now().strftime("%Y-%m-%d"))
            self.date_entry.insert(0, date_value)
        
        if hasattr(self, 'publisher_entry'):
            self.publisher_entry.delete(0, tk.END)
            publisher_value = article.get('publisher', '')
            self.publisher_entry.insert(0, publisher_value)
        
        # 加载标签
        if hasattr(self, 'tags_entry'):
            tags = article.get('tags', [])
            if isinstance(tags, list):
                self.tags_entry.delete(0, tk.END)
                self.tags_entry.insert(0, ', '.join(tags))
        
        # 加载图片
        if hasattr(self, 'images_entry'):
            images = article.get('images', [])
            if isinstance(images, list):
                self.images_entry.delete(0, tk.END)
                self.images_entry.insert(0, ', '.join(images))
        
        # 加载内容
        content_file = article.get('contentFile', '')
        if content_file and hasattr(self, 'content_text'):
            # 从本地缓存加载
            local_content_path = os.path.join(self.local_cache_path, content_file)
            if os.path.exists(local_content_path):
                try:
                    with open(local_content_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        self.content_text.delete(1.0, tk.END)
                        self.content_text.insert(1.0, content)
                        self.update_word_count()
                except Exception as e:
                    messagebox.showwarning("警告", f"无法读取内容文件: {str(e)}")
        
        # 保存当前文章ID和更新状态信息
        self.current_article_id = article.get('id', 0)
        
        if hasattr(self, 'article_info_label'):
            self.article_info_label.configure(
                text=f"ID: {self.current_article_id} | 状态: 已加载"
            )
    
    def clear_form(self):
        """清空表单"""
        if hasattr(self, 'title_entry'):
            self.title_entry.delete(0, tk.END)
        
        if hasattr(self, 'date_entry'):
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        if hasattr(self, 'publisher_entry'):
            self.publisher_entry.delete(0, tk.END)
            self.publisher_entry.insert(0, "玄剑公会高层管理组")
        
        if hasattr(self, 'tags_entry'):
            self.tags_entry.delete(0, tk.END)
        
        if hasattr(self, 'images_entry'):
            self.images_entry.delete(0, tk.END)
        
        if hasattr(self, 'content_text'):
            self.content_text.delete(1.0, tk.END)
        
        self.current_article_id = 0
        self.update_word_count()
        
        if hasattr(self, 'article_info_label'):
            self.article_info_label.configure(text="ID: 0 | 状态: 未保存")
    
    def save_article(self):
        """保存文章到本地缓存"""
        # 验证输入
        if not self.validate_article_input():
            return False
        
        # 获取文章数据
        article_data = self.get_article_data()
        
        # 保存到本地缓存
        try:
            # 保存JSON数据
            article_type = self.article_type.get()
            articles = self.data.get(article_type, [])
            
            # 查找是否已存在相同ID的文章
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
            
            # 保存内容到本地文件
            content_file = article_data.get('contentFile', '')
            if content_file:
                local_content_path = os.path.join(self.local_cache_path, content_file)
                os.makedirs(os.path.dirname(local_content_path), exist_ok=True)
                
                with open(local_content_path, 'w', encoding='utf-8') as f:
                    f.write(article_data['content'])
            
            # 更新文章列表
            self.load_articles_list()
            
            # 更新状态
            if hasattr(self, 'article_status_label'):
                self.article_status_label.configure(
                    text="🟢 已保存到本地",
                    text_color="#28a745"
                )
            
            if hasattr(self, 'article_info_label'):
                self.article_info_label.configure(
                    text=f"ID: {self.current_article_id} | 状态: 已保存"
                )
            
            messagebox.showinfo("成功", "文章已保存到本地缓存")
            return True
            
        except Exception as e:
            messagebox.showerror("错误", f"保存失败:\n{str(e)}")
            return False
    
    def upload_article(self):
        """上传文章到服务器"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接服务器")
            return
        
        # 先保存到本地
        if not self.save_article():
            return
        
        threading.Thread(
            target=self._upload_article_thread,
            daemon=True
        ).start()
    
    def _upload_article_thread(self):
        """上传文章线程"""
        try:
            # 检查连接
            if not self.check_connection():
                if not self.reconnect():
                    self.after(0, lambda: messagebox.showerror("上传错误", "连接已断开且无法重新连接"))
                    return
            
            article_type = self.article_type.get()
            article_data = None
            
            # 查找当前文章数据
            for article in self.data.get(article_type, []):
                if article.get('id') == self.current_article_id:
                    article_data = article
                    break
            
            if not article_data:
                self.after(0, lambda: messagebox.showerror("错误", "未找到文章数据"))
                return
            
            # 上传内容文件
            content_file = article_data.get('contentFile', '')
            if content_file:
                local_content_path = os.path.join(self.local_cache_path, content_file)
                remote_content_path = f"{self.remote_root_path}/{content_file}"
                
                # 确保远程目录存在
                remote_dir = os.path.dirname(remote_content_path)
                self._ensure_remote_directory(remote_dir)
                
                # 上传文件
                self.sftp.put(local_content_path, remote_content_path)
            
            # 上传JSON文件
            remote_json_path = f"{self.remote_root_path}/data/posts.json"
            local_json_path = os.path.join(self.local_cache_path, "posts.json")
            
            # 保存本地JSON
            with open(local_json_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            
            # 上传JSON
            self.sftp.put(local_json_path, remote_json_path)
            
            self.after(0, self._on_upload_complete)
            
        except Exception as e:
            self.after(0, self._on_upload_error, str(e))
    
    def _ensure_remote_directory(self, remote_dir):
        """确保远程目录存在"""
        try:
            self.sftp.stat(remote_dir)
        except FileNotFoundError:
            # 递归创建目录
            parts = remote_dir.split('/')
            path = ''
            for part in parts:
                if part:
                    path += '/' + part
                    try:
                        self.sftp.stat(path)
                    except FileNotFoundError:
                        self.sftp.mkdir(path)
    
    def _on_upload_complete(self):
        """上传完成"""
        if hasattr(self, 'article_status_label'):
            self.article_status_label.configure(
                text="✅ 已上传到服务器",
                text_color="#28a745"
            )
        
        if hasattr(self, 'article_info_label'):
            self.article_info_label.configure(
                text=f"ID: {self.current_article_id} | 状态: 已上传"
            )
        
        messagebox.showinfo("成功", "文章已上传到服务器")
    
    def _on_upload_error(self, error_msg):
        """上传错误"""
        if hasattr(self, 'article_status_label'):
            self.article_status_label.configure(
                text="❌ 上传失败",
                text_color="#dc3545"
            )
        messagebox.showerror("上传错误", f"上传失败:\n{error_msg}")
    
    def validate_article_input(self):
        """验证文章输入"""
        if not hasattr(self, 'title_entry'):
            return False
            
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showwarning("警告", "文章标题不能为空")
            return False
        
        if not hasattr(self, 'date_entry'):
            return False
            
        date = self.date_entry.get().strip()
        if not date:
            messagebox.showwarning("警告", "发布日期不能为空")
            return False
        
        if not hasattr(self, 'publisher_entry'):
            return False
            
        publisher = self.publisher_entry.get().strip()
        if not publisher:
            messagebox.showwarning("警告", "发布机构不能为空")
            return False
        
        if not hasattr(self, 'content_text'):
            return False
            
        content = self.content_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("警告", "文章内容不能为空")
            return False
        
        return True
    
    def get_article_data(self):
        """获取文章数据"""
        title = self.title_entry.get().strip()
        date = self.date_entry.get().strip()
        publisher = self.publisher_entry.get().strip()
        
        tags_str = self.tags_entry.get().strip()
        tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()] if tags_str else []
        
        images_str = self.images_entry.get().strip()
        images = [img.strip() for img in images_str.split(',') if img.strip()] if images_str else []
        
        content = self.content_text.get(1.0, tk.END).strip()
        
        article_type = self.article_type.get()
        
        # 生成或获取ID
        if self.current_article_id == 0:
            articles = self.data.get(article_type, [])
            if articles:
                max_id = max(article.get('id', 0) for article in articles)
                self.current_article_id = max_id + 1
            else:
                self.current_article_id = 1
        
        # 生成内容文件名
        safe_title = ''.join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_title = safe_title.replace(' ', '_')[:50]
        date_str = date.replace('-', '')
        filename = f"{date_str}_{safe_title}.txt"
        content_file = f"data/{article_type}/{filename}"
        
        return {
            "id": self.current_article_id,
            "title": title,
            "date": date,
            "publisher": publisher,
            "tags": tags,
            "images": images,
            "contentFile": content_file,
            "content": content
        }
    
    def update_word_count(self, event=None):
        """更新字数统计"""
        if hasattr(self, 'content_text') and hasattr(self, 'word_count_label'):
            content = self.content_text.get(1.0, tk.END).strip()
            char_count = len(content)
            word_count = len(content.split())
            self.word_count_label.configure(
                text=f"字数: {char_count} 字符, {word_count} 词"
            )
    
    def new_article(self):
        """新建文章"""
        if hasattr(self, 'content_text') and self.content_text.get(1.0, tk.END).strip():
            response = messagebox.askyesnocancel("新建文章", "当前文章尚未保存，是否保存？")
            if response is None:
                return
            elif response:
                if not self.save_article():
                    return
        
        self.clear_form()
        
        if hasattr(self, 'article_combo'):
            self.article_combo.set("")
        
        # 生成新ID
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        if articles:
            max_id = max(article.get('id', 0) for article in articles)
            self.current_article_id = max_id + 1
        else:
            self.current_article_id = 1
        
        self.update_status(f"已创建新文章，ID: {self.current_article_id}")
    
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
        
        # 从数据中删除
        new_articles = [article for article in articles if article.get('id') != self.current_article_id]
        self.data[article_type] = new_articles
        
        # 更新显示
        self.clear_form()
        self.load_articles_list()
        
        self.update_status(f"文章已删除 (ID: {self.current_article_id})")
    
    def show_editor(self):
        """显示文章编辑器"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接服务器")
            self.show_server_connection()
            return
        
        self.clear_main_container()
        
        # 顶部工具栏
        toolbar = ctk.CTkFrame(self.main_container, height=70)
        toolbar.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        toolbar.grid_columnconfigure(1, weight=1)
        
        # 网站路径显示
        ctk.CTkLabel(toolbar, text="网站路径:").grid(
            row=0, column=0, padx=(20, 10), pady=10, sticky="w"
        )
        
        self.path_label = ctk.CTkLabel(
            toolbar,
            text=self.remote_root_path,
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.path_label.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="w")
        
        # 同步状态
        sync_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        sync_frame.grid(row=0, column=2, padx=10, pady=10)
        
        self.sync_status_label = ctk.CTkLabel(
            sync_frame,
            text="就绪",
            font=ctk.CTkFont(size=12)
        )
        self.sync_status_label.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            sync_frame,
            text="🔄 同步",
            width=80,
            height=30,
            command=self.sync_from_server
        ).pack(side="left")
        
        # 主内容区域
        main_content = ctk.CTkFrame(self.main_container)
        main_content.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        main_content.grid_columnconfigure(0, weight=1)
        main_content.grid_rowconfigure(2, weight=1)
        
        # 文章类型和选择
        type_frame = ctk.CTkFrame(main_content)
        type_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        type_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(type_frame, text="文章类型:").grid(
            row=0, column=0, padx=(20, 10), pady=15, sticky="w"
        )
        
        self.article_type = ctk.StringVar(value="decisions")
        ctk.CTkRadioButton(
            type_frame,
            text="⚖️ 公会决策",
            variable=self.article_type,
            value="decisions",
            command=self.on_type_change
        ).grid(row=0, column=1, padx=(0, 20), pady=15, sticky="w")
        
        ctk.CTkRadioButton(
            type_frame,
            text="📰 玄剑周报",
            variable=self.article_type,
            value="weekly",
            command=self.on_type_change
        ).grid(row=0, column=2, pady=15, sticky="w")
        
        # 统计信息
        stats_frame = ctk.CTkFrame(type_frame, fg_color="transparent")
        stats_frame.grid(row=0, column=3, padx=20, pady=15, sticky="e")
        
        self.stats_label = ctk.CTkLabel(
            stats_frame,
            text="决策: 0 | 周报: 0",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.stats_label.pack()
        
        # 文章选择
        select_frame = ctk.CTkFrame(main_content)
        select_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        select_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(select_frame, text="选择文章:").grid(
            row=0, column=0, padx=(20, 10), pady=15, sticky="w"
        )
        
        self.article_var = ctk.StringVar()
        self.article_combo = ctk.CTkComboBox(
            select_frame,
            variable=self.article_var,
            state="readonly",
            command=self.on_article_select,
            width=400
        )
        self.article_combo.grid(row=0, column=1, padx=(0, 10), pady=15, sticky="w")
        
        # 操作按钮
        action_frame = ctk.CTkFrame(select_frame, fg_color="transparent")
        action_frame.grid(row=0, column=2, padx=10, pady=15)
        
        ctk.CTkButton(
            action_frame,
            text="📝 新建",
            width=80,
            height=35,
            command=self.new_article
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            action_frame,
            text="🔍 预览",
            width=80,
            height=35,
            command=self.preview_article
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            action_frame,
            text="🔄 刷新",
            width=80,
            height=35,
            command=self.refresh_articles
        ).pack(side="left", padx=2)
        
        # 文章表单
        form_frame = ctk.CTkFrame(main_content)
        form_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        form_frame.grid_columnconfigure(0, weight=1)
        form_frame.grid_rowconfigure(0, weight=1)
        
        # 使用PanedWindow分割左右
        paned_window = ctk.CTkFrame(form_frame)
        paned_window.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        paned_window.grid_columnconfigure(0, weight=2)
        paned_window.grid_columnconfigure(1, weight=1)
        paned_window.grid_rowconfigure(0, weight=1)
        
        # 左侧：内容编辑
        left_frame = ctk.CTkFrame(paned_window)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        left_frame.grid_columnconfigure(0, weight=1)
        left_frame.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(
            left_frame,
            text="文章内容",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 使用ScrolledText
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
        
        # 右侧：元数据
        right_frame = ctk.CTkFrame(paned_window)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        right_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            right_frame,
            text="文章信息",
            font=ctk.CTkFont(size=16, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # 保存right_frame引用
        self.right_frame = right_frame
        
        # 表单字段
        metadata_fields = [
            ("标题:", self.create_title_entry),
            ("发布日期:", self.create_date_entry),
            ("发布机构:", self.create_publisher_entry),
            ("标签:", self.create_tags_entry),
            ("图片:", self.create_images_entry),
            ("状态:", self.create_status_info)
        ]
        
        for i, (label, creator) in enumerate(metadata_fields, 1):
            ctk.CTkLabel(right_frame, text=label).grid(
                row=i*2-1, column=0, padx=20, pady=(10, 5), sticky="w"
            )
            creator().grid(row=i*2, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        # 底部工具栏
        button_frame = ctk.CTkFrame(self.main_container)
        button_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        buttons = [
            ("💾 保存", self.save_article, "#28a745"),
            ("📤 上传", self.upload_article, "#007bff"),
            ("🗑️ 删除", self.delete_article, "#dc3545"),
            ("📄 导出", self.export_article, "#17a2b8"),
            ("🔄 重置", self.reset_article, "#6c757d"),
            ("🔒 锁定", self.lock_article, "#ffc107")
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = ctk.CTkButton(
                button_frame,
                text=text,
                height=40,
                fg_color=color,
                hover_color=self.adjust_color(color, -20),
                command=command
            )
            btn.grid(row=0, column=i, padx=5, pady=10)
        
        # 字数统计和状态
        status_frame = ctk.CTkFrame(button_frame, fg_color="transparent")
        status_frame.grid(row=0, column=len(buttons), padx=20, pady=10, sticky="e")
        
        self.word_count_label = ctk.CTkLabel(
            status_frame,
            text="字数: 0",
            text_color="gray"
        )
        self.word_count_label.pack(side="left", padx=(0, 20))
        
        self.article_status_label = ctk.CTkLabel(
            status_frame,
            text="🟢 就绪",
            text_color="green"
        )
        self.article_status_label.pack(side="left")
        
        # 初始同步
        self.sync_from_server()
    
    def create_title_entry(self):
        """创建标题输入框"""
        self.title_entry = ctk.CTkEntry(self.right_frame)
        return self.title_entry
    
    def create_date_entry(self):
        """创建日期输入框"""
        date_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        
        self.date_entry = ctk.CTkEntry(date_frame, width=120)
        self.date_entry.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(
            date_frame,
            text="📅",
            width=30,
            command=self.show_calendar
        ).pack(side="left", padx=(5, 0))
        
        return date_frame
    
    def create_publisher_entry(self):
        """创建发布机构输入框"""
        self.publisher_entry = ctk.CTkEntry(self.right_frame)
        return self.publisher_entry
    
    def create_tags_entry(self):
        """创建标签输入框"""
        tags_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        tags_frame.grid_columnconfigure(0, weight=1)
        
        self.tags_entry = ctk.CTkEntry(tags_frame)
        self.tags_entry.grid(row=0, column=0, sticky="ew")
        
        ctk.CTkButton(
            tags_frame,
            text="📝",
            width=30,
            command=self.show_tags_manager
        ).grid(row=0, column=1, padx=(5, 0))
        
        return tags_frame
    
    def create_images_entry(self):
        """创建图片输入框"""
        images_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        images_frame.grid_columnconfigure(0, weight=1)
        
        self.images_entry = ctk.CTkEntry(images_frame)
        self.images_entry.grid(row=0, column=0, sticky="ew")
        
        ctk.CTkButton(
            images_frame,
            text="🖼️",
            width=30,
            command=self.browse_images
        ).grid(row=0, column=1, padx=(5, 0))
        
        return images_frame
    
    def create_status_info(self):
        """创建状态信息显示"""
        self.article_info_label = ctk.CTkLabel(
            self.right_frame,
            text="ID: 0 | 状态: 未保存",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        return self.article_info_label
    
    def export_article(self):
        """导出文章"""
        messagebox.showinfo("提示", "导出功能正在开发中")
    
    def reset_article(self):
        """重置文章"""
        response = messagebox.askyesno("确认重置", "确定要重置当前文章吗？所有未保存的更改将丢失。")
        if response:
            # 重新加载当前文章
            article_type = self.article_type.get()
            articles = self.data.get(article_type, [])
            
            for article in articles:
                if article.get('id') == self.current_article_id:
                    self.load_article_data(article)
                    break
    
    def lock_article(self):
        """锁定文章"""
        messagebox.showinfo("提示", "锁定功能正在开发中")
    
    def preview_article(self):
        """预览文章"""
        messagebox.showinfo("提示", "预览功能正在开发中")
    
    def preview_website(self):
        """预览网站"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接服务器")
            return
        
        # 获取网站URL（这里假设有HTTP服务运行）
        host = self.connection_entries["🌐 主机地址"].get().strip()
        try:
            webbrowser.open(f"http://{host}")
        except:
            messagebox.showinfo("提示", "请在浏览器中访问网站")
    
    def sync_all(self):
        """同步所有"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接服务器")
            return
        
        response = messagebox.askyesno("同步确认", "确定要同步所有数据吗？")
        if response:
            self.sync_from_server()
    
    def backup_site(self):
        """备份网站"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接服务器")
            return
        
        # 选择备份目录
        backup_dir = filedialog.askdirectory(title="选择备份目录")
        if backup_dir:
            threading.Thread(
                target=self._backup_site_thread,
                args=(backup_dir,),
                daemon=True
            ).start()
    
    def _backup_site_thread(self, backup_dir):
        """备份网站线程"""
        try:
            backup_path = os.path.join(backup_dir, f"xuanjian_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            os.makedirs(backup_path, exist_ok=True)
            
            # 复制本地缓存
            shutil.copytree(self.local_cache_path, os.path.join(backup_path, "cache"))
            
            # 备份配置
            config = {
                "remote_root": self.remote_root_path,
                "last_sync": self.last_sync_time.isoformat() if self.last_sync_time else None,
                "backup_time": datetime.now().isoformat(),
                "stats": self.site_stats
            }
            
            with open(os.path.join(backup_path, "config.json"), 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            self.after(0, lambda: messagebox.showinfo("备份完成", f"网站已备份到:\n{backup_path}"))
            
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("备份失败", f"备份失败:\n{str(e)}"))
    
    def save_connection_config(self):
        """保存连接配置"""
        config = {}
        for label, entry in self.connection_entries.items():
            key = label.replace(" ", "_").lower()
            config[key] = entry.get()
        
        # 选择保存路径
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
                messagebox.showerror("错误", f"保存失败:\n{str(e)}")
    
    def import_config(self):
        """导入配置"""
        file_path = filedialog.askopenfilename(
            title="加载配置",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # 更新界面
                for label, entry in self.connection_entries.items():
                    key = label.replace(" ", "_").lower()
                    if key in config:
                        entry.delete(0, tk.END)
                        entry.insert(0, config[key])
                
                messagebox.showinfo("成功", "配置已加载")
            except Exception as e:
                messagebox.showerror("错误", f"加载失败:\n{str(e)}")
    
    def export_config(self):
        """导出配置"""
        self.save_connection_config()
    
    def test_connection(self):
        """测试连接"""
        host = self.connection_entries["🌐 主机地址"].get().strip()
        port = self.connection_entries["🔢 端口"].get().strip()
        
        if not host or not port:
            messagebox.showwarning("警告", "请输入主机地址和端口")
            return
        
        try:
            port = int(port)
            
            # 测试端口连接
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex((host, port))
            sock.close()
            
            if result == 0:
                messagebox.showinfo("连接测试", f"✅ 可以连接到 {host}:{port}")
            else:
                messagebox.showwarning("连接测试", f"❌ 无法连接到 {host}:{port}")
                
        except Exception as e:
            messagebox.showerror("错误", f"连接测试失败:\n{str(e)}")
    
    def load_connection_history(self):
        """加载连接历史"""
        history_file = os.path.join(os.path.expanduser("~"), ".xuanjian_history.json")
        
        if os.path.exists(history_file):
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except:
                self.history = []
        else:
            self.history = []
        
        # 更新列表
        if hasattr(self, 'history_listbox'):
            self.history_listbox.delete(0, tk.END)
            for item in self.history[-10:]:  # 显示最近10条
                display_text = f"{item.get('host', '')} - {item.get('username', '')}"
                self.history_listbox.insert(tk.END, display_text)
    
    def save_to_history(self, host, port, username, remote_path):
        """保存到历史记录"""
        history_item = {
            "host": host,
            "port": port,
            "username": username,
            "remote_path": remote_path,
            "timestamp": datetime.now().isoformat()
        }
        
        # 添加到历史
        self.history.append(history_item)
        
        # 保持最多50条记录
        if len(self.history) > 50:
            self.history = self.history[-50:]
        
        # 保存到文件
        history_file = os.path.join(os.path.expanduser("~"), ".xuanjian_history.json")
        try:
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except:
            pass
        
        # 更新显示
        self.load_connection_history()
    
    def load_selected_history(self):
        """加载选中的历史记录"""
        if not hasattr(self, 'history_listbox'):
            return
        
        selection = self.history_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        if index < len(self.history):
            item = self.history[-(index+1)]  # 因为是倒序显示
            
            # 更新界面
            self.connection_entries["🌐 主机地址"].delete(0, tk.END)
            self.connection_entries["🌐 主机地址"].insert(0, item.get('host', ''))
            
            self.connection_entries["🔢 端口"].delete(0, tk.END)
            self.connection_entries["🔢 端口"].insert(0, str(item.get('port', 22)))
            
            self.connection_entries["👤 用户名"].delete(0, tk.END)
            self.connection_entries["👤 用户名"].insert(0, item.get('username', ''))
            
            self.connection_entries["📁 远程路径"].delete(0, tk.END)
            self.connection_entries["📁 远程路径"].insert(0, item.get('remote_path', '/var/www/html'))
    
    def delete_history(self):
        """删除历史记录"""
        if not hasattr(self, 'history_listbox'):
            return
        
        selection = self.history_listbox.curselection()
        if not selection:
            return
        
        response = messagebox.askyesno("确认删除", "确定要删除选中的历史记录吗？")
        if not response:
            return
        
        index = selection[0]
        if index < len(self.history):
            # 从历史中删除
            del self.history[-(index+1)]
            
            # 保存到文件
            history_file = os.path.join(os.path.expanduser("~"), ".xuanjian_history.json")
            try:
                with open(history_file, 'w', encoding='utf-8') as f:
                    json.dump(self.history, f, ensure_ascii=False, indent=2)
            except:
                pass
            
            # 更新显示
            self.load_connection_history()
    
    def auto_save_cache(self):
        """自动保存缓存"""
        if hasattr(self, 'data') and self.local_cache_path:
            try:
                cache_file = os.path.join(self.local_cache_path, "autosave.json")
                with open(cache_file, 'w', encoding='utf-8') as f:
                    json.dump({
                        "data": self.data,
                        "timestamp": datetime.now().isoformat()
                    }, f, ensure_ascii=False, indent=2)
            except:
                pass
        
        # 30秒后再次自动保存
        self.after(30000, self.auto_save_cache)
    
    def update_status(self, message):
        """更新状态"""
        if hasattr(self, 'status_label'):
            self.status_label.configure(text=message)
    
    def adjust_color(self, color, amount):
        """调整颜色亮度"""
        # 简化实现，实际需要将颜色代码转换为RGB并调整
        return color
    
    def show_calendar(self):
        """显示日历"""
        messagebox.showinfo("提示", "日历功能正在开发中")
    
    def show_tags_manager(self):
        """显示标签管理器"""
        messagebox.showinfo("提示", "标签管理功能正在开发中")
    
    def browse_images(self):
        """浏览图片"""
        messagebox.showinfo("提示", "图片选择功能正在开发中")
    
    def refresh_articles(self):
        """刷新文章列表"""
        self.sync_from_server()
    
    def load_default_settings(self):
        """加载默认设置"""
        # 设置默认日期
        if hasattr(self, 'date_entry'):
            self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
    
    def show_file_manager(self):
        """显示文件管理器"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接服务器")
            self.show_server_connection()
            return
        
        self.clear_main_container()
        messagebox.showinfo("提示", "文件管理器功能正在开发中")
    
    def show_deployment(self):
        """显示一键部署界面"""
        self.clear_main_container()
        messagebox.showinfo("提示", "一键部署功能正在开发中")
    
    def show_analytics(self):
        """显示网站分析界面"""
        self.clear_main_container()
        messagebox.showinfo("提示", "网站分析功能正在开发中")
    
    def show_settings(self):
        """显示系统设置界面"""
        self.clear_main_container()
        messagebox.showinfo("提示", "系统设置功能正在开发中")
    
    def on_type_change(self):
        """文章类型改变"""
        self.load_articles_list()
    
    def on_article_select(self, choice):
        """选择文章"""
        selected_title = choice
        if not selected_title:
            return
        
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        for article in articles:
            if article.get('title') == selected_title:
                self.load_article_data(article)
                break
    
    def on_closing(self):
        """关闭窗口"""
        # 清理临时目录
        try:
            if hasattr(self, 'local_cache_path') and os.path.exists(self.local_cache_path):
                shutil.rmtree(self.local_cache_path)
        except:
            pass
        
        # 断开连接
        if self.ssh:
            self.disconnect_server()
        
        self.destroy()

def main():
    """主函数"""
    app = RemoteWebsiteManager()
    app.mainloop()

if __name__ == "__main__":
    main()