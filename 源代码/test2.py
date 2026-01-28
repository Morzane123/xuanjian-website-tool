import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, scrolledtext, filedialog
import json
import os
import threading
from datetime import datetime
import paramiko
import socket

# 设置主题和外观
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class SimpleArticleManager(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 设置窗口图标
        self.set_window_icon()
        
        # 窗口设置
        self.title("玄剑公会 - 文章管理工具 v1.0")
        self.geometry("1000x700")
        self.minsize(900, 600)
        
        # 初始化变量
        self.remote_root_path = "/var/www/html"
        self.data = {"decisions": [], "weekly": []}
        self.current_article_id = 0
        
        # SSH/SFTP相关
        self.ssh = None
        self.sftp = None
        self.is_connected = False
        self.connection_config = {}
        
        # 连接配置字段
        self.conn_entries = {}
        
        # 文章编辑字段
        self.title_entry = None
        self.date_entry = None
        self.publisher_entry = None
        self.tags_entry = None
        self.images_entry = None
        self.content_text = None
        
        # 创建界面
        self.setup_ui()
        
        # 绑定关闭事件
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def set_window_icon(self):
        """设置窗口图标"""
        try:
            icon_paths = ["1.ico", "./1.ico", os.path.join(os.getcwd(), "1.ico")]
            for icon_path in icon_paths:
                if os.path.exists(icon_path):
                    self.iconbitmap(icon_path)
                    break
        except:
            pass
    
    def setup_ui(self):
        """创建简化用户界面"""
        # 设置网格布局
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # 创建主容器
        self.main_container = ctk.CTkFrame(self, corner_radius=0)
        self.main_container.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(1, weight=1)
        
        # 顶部工具栏
        self.create_toolbar()
        
        # 主内容区域
        self.content_frame = ctk.CTkFrame(self.main_container)
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(1, weight=1)
        
        # 显示连接界面
        self.show_connection()
    
    def create_toolbar(self):
        """创建顶部工具栏"""
        toolbar = ctk.CTkFrame(self.main_container, height=50)
        toolbar.grid(row=0, column=0, sticky="ew", padx=20, pady=10)
        toolbar.grid_columnconfigure(1, weight=1)
        
        # 连接状态
        self.connection_status = ctk.CTkLabel(
            toolbar,
            text="❌ 未连接",
            font=ctk.CTkFont(size=12),
            text_color="#dc3545"
        )
        self.connection_status.grid(row=0, column=0, padx=10, pady=10)
        
        # 导航按钮
        nav_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        nav_frame.grid(row=0, column=1, padx=10, pady=10, sticky="e")
        
        ctk.CTkButton(
            nav_frame,
            text="🔌 连接",
            width=80,
            height=30,
            command=self.show_connection
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            nav_frame,
            text="📝 编辑",
            width=80,
            height=30,
            command=self.show_editor
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            nav_frame,
            text="🔄 同步",
            width=80,
            height=30,
            command=self.sync_data
        ).pack(side="left", padx=5)
    
    def clear_content(self):
        """清除内容区域"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_connection(self):
        """显示连接界面"""
        self.clear_content()
        
        # 标题
        title_label = ctk.CTkLabel(
            self.content_frame,
            text="🔌 服务器连接",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.grid(row=0, column=0, padx=20, pady=(30, 20), sticky="w")
        
        # 连接配置
        config_frame = ctk.CTkFrame(self.content_frame, corner_radius=15)
        config_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        config_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            config_frame,
            text="连接配置",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, columnspan=2, padx=30, pady=(30, 20), sticky="w")
        
        # 配置字段
        fields = [
            ("主机地址:", "host", "localhost"),
            ("端口:", "port", "22"),
            ("用户名:", "username", "root"),
            ("密码:", "password", ""),
            ("网站路径:", "path", "/var/www/html")
        ]
        
        self.conn_entries = {}
        for i, (label, key, default) in enumerate(fields, 1):
            ctk.CTkLabel(
                config_frame,
                text=label,
                font=ctk.CTkFont(size=14)
            ).grid(row=i, column=0, padx=30, pady=15, sticky="w")
            
            if key == "password":
                entry = ctk.CTkEntry(
                    config_frame,
                    placeholder_text=f"请输入{label}",
                    show="•",
                    height=40
                )
            else:
                entry = ctk.CTkEntry(
                    config_frame,
                    placeholder_text=f"请输入{label}",
                    height=40
                )
                entry.insert(0, default)
            
            entry.grid(row=i, column=1, padx=(0, 30), pady=15, sticky="ew")
            self.conn_entries[key] = entry
        
        # 连接按钮
        button_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        button_frame.grid(row=len(fields)+1, column=0, columnspan=2, padx=30, pady=30)
        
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
            
            self.after(0, self._on_connect_success)
            
        except Exception as e:
            self.after(0, self._on_connect_error, str(e))
    
    def _on_connect_success(self):
        """连接成功"""
        self.connect_btn.configure(text="✅ 已连接", state="normal")
        self.connection_status.configure(
            text="✅ 已连接",
            text_color="#28a745"
        )
        
        # 显示编辑器
        self.show_editor()
        
        # 自动同步数据
        self.sync_data()
    
    def _on_connect_error(self, error_msg):
        """连接失败"""
        self.connect_btn.configure(text="🚀 连接服务器", state="normal")
        self.connection_status.configure(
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
    
    def show_editor(self):
        """显示文章编辑器"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            self.show_connection()
            return
        
        self.clear_content()
        
        # 主编辑区域
        editor_frame = ctk.CTkFrame(self.content_frame)
        editor_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        editor_frame.grid_columnconfigure(0, weight=1)
        editor_frame.grid_rowconfigure(1, weight=1)
        
        # 文章类型和选择
        type_frame = ctk.CTkFrame(editor_frame)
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
        edit_area = ctk.CTkFrame(editor_frame)
        edit_area.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        edit_area.grid_columnconfigure(0, weight=1)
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
            height=20
        )
        self.content_text.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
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
        
        # 文章ID
        ctk.CTkLabel(info_frame, text="文章ID:").grid(row=5, column=0, sticky="w", pady=5)
        self.article_id_label = ctk.CTkLabel(
            info_frame,
            text="0",
            text_color="gray"
        )
        self.article_id_label.grid(row=5, column=1, padx=(10, 0), pady=5, sticky="w")
        
        # 配置列权重
        info_frame.grid_columnconfigure(1, weight=1)
        
        # 底部按钮
        button_frame = ctk.CTkFrame(editor_frame)
        button_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        buttons = [
            ("💾 保存", self.save_article, "#28a745"),
            ("📤 上传", self.upload_article, "#007bff"),
            ("🗑️ 删除", self.delete_article, "#dc3545"),
            ("🔄 重置", self.reset_article, "#6c757d"),
            ("📋 导出", self.export_article, "#ffc107")
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = ctk.CTkButton(
                button_frame,
                text=text,
                height=40,
                fg_color=color,
                command=command
            )
            btn.grid(row=0, column=i, padx=5, pady=10)
        
        # 配置按钮框架列权重
        for i in range(len(buttons)):
            button_frame.grid_columnconfigure(i, weight=1)
    
    def sync_data(self):
        """同步数据"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接到服务器")
            return
        
        threading.Thread(target=self._sync_thread, daemon=True).start()
    
    def _sync_thread(self):
        """同步线程"""
        try:
            # 尝试读取远程JSON文件
            json_path = f"{self.remote_root_path}/data/posts.json"
            
            try:
                # 读取远程JSON
                with self.sftp.open(json_path, 'r') as f:
                    json_data = f.read().decode('utf-8')
                    self.data = json.loads(json_data)
                
                # 更新文章列表
                self.after(0, self.update_article_list)
                self.after(0, lambda: messagebox.showinfo("同步成功", "数据已从服务器同步"))
                
            except FileNotFoundError:
                # 如果文件不存在，创建空数据
                self.data = {"decisions": [], "weekly": []}
                self.after(0, self.update_article_list)
                self.after(0, lambda: messagebox.showinfo("提示", "未找到配置文件，已创建新文件"))
                
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("同步错误", f"同步失败：\n{str(e)}"))
    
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
            except:
                self.content_text.delete(1.0, tk.END)
                self.content_text.insert(1.0, "[无法读取内容文件]")
        
        self.current_article_id = article.get('id', 0)
        self.article_id_label.configure(text=str(self.current_article_id))
    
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
        self.article_id_label.configure(text="0")
    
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
        """上传线程 - 创建TXT文件和更新JSON"""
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
            
            # 1. 上传TXT文件
            if content_file and content:
                remote_txt_path = f"{self.remote_root_path}/{content_file}"
                
                # 确保目录存在
                remote_dir = os.path.dirname(remote_txt_path)
                try:
                    self.sftp.stat(remote_dir)
                except FileNotFoundError:
                    # 目录不存在，逐级创建
                    parts = remote_dir.split('/')
                    current_path = ""
                    for part in parts:
                        if part:  # 跳过空的部分
                            current_path = f"{current_path}/{part}" if current_path else f"/{part}"
                            try:
                                self.sftp.stat(current_path)
                            except FileNotFoundError:
                                print(f"创建目录: {current_path}")
                                self.sftp.mkdir(current_path)
                
                # 上传TXT文件
                with self.sftp.open(remote_txt_path, 'w') as f:
                    f.write(content.encode('utf-8'))
                print(f"已上传TXT文件: {remote_txt_path}")
            
            # 2. 上传JSON文件
            json_path = f"{self.remote_root_path}/data/posts.json"
            json_dir = os.path.dirname(json_path)
            
            # 确保data目录存在
            try:
                self.sftp.stat(json_dir)
            except FileNotFoundError:
                parts = json_dir.split('/')
                current_path = ""
                for part in parts:
                    if part:
                        current_path = f"{current_path}/{part}" if current_path else f"/{part}"
                        try:
                            self.sftp.stat(current_path)
                        except FileNotFoundError:
                            print(f"创建目录: {current_path}")
                            self.sftp.mkdir(current_path)
            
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
            print(f"已更新JSON文件: {json_path}")
            
            self.after(0, self._on_upload_success)
            
        except Exception as e:
            print(f"上传错误: {str(e)}")
            self.after(0, lambda: messagebox.showerror("上传错误", f"上传失败：\n{str(e)}"))
    
    def _on_upload_success(self):
        """上传成功"""
        messagebox.showinfo("上传成功", "文章已上传到服务器（包括TXT文件和JSON文件）")
    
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
    
    def export_article(self):
        """导出文章"""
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
        
        self.destroy()

def main():
    """主函数"""
    app = SimpleArticleManager()
    app.mainloop()

if __name__ == "__main__":
    main()