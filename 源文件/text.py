import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import paramiko
import os
from io import StringIO
import threading
from datetime import datetime
import configparser
import json

class SSHFileBrowser:
    def __init__(self, root):
        self.root = root
        self.root.title("SSH远程文件浏览器")
        self.root.geometry("1200x700")
        
        # 设置DPI自适应
        self.setup_dpi_scaling()
        
        # SSH连接对象
        self.ssh_client = None
        self.sftp_client = None
        self.current_path = "/"
        
        # 加载配置
        self.config_file = "ssh_config.ini"
        self.servers_config = {}
        self.load_config()
        
        # 创建GUI组件
        self.create_widgets()
        
        # 设置窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_dpi_scaling(self):
        """设置DPI自适应"""
        try:
            # Windows DPI设置
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except:
            pass
        
        # 设置字体和缩放
        self.font_normal = ("Segoe UI", 10)
        self.font_small = ("Segoe UI", 9)
        self.font_large = ("Segoe UI", 12)
        
        # 创建样式
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
    def load_config(self):
        """加载保存的服务器配置"""
        if os.path.exists(self.config_file):
            config = configparser.ConfigParser()
            config.read(self.config_file, encoding='utf-8')
            if 'Servers' in config:
                for key in config['Servers']:
                    try:
                        self.servers_config[key] = json.loads(config['Servers'][key])
                    except:
                        pass
    
    def save_config(self):
        """保存服务器配置"""
        config = configparser.ConfigParser()
        config['Servers'] = {}
        for name, server_info in self.servers_config.items():
            config['Servers'][name] = json.dumps(server_info)
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            config.write(f)
    
    def create_widgets(self):
        """创建GUI界面组件"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置行和列的权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # 连接设置框架
        connection_frame = ttk.LabelFrame(main_frame, text="连接设置", padding="10")
        connection_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 服务器选择下拉框
        ttk.Label(connection_frame, text="服务器:").grid(row=0, column=0, padx=(0, 5))
        self.server_combo = ttk.Combobox(connection_frame, values=list(self.servers_config.keys()), 
                                         state="readonly", width=20)
        self.server_combo.grid(row=0, column=1, padx=(0, 10))
        self.server_combo.bind('<<ComboboxSelected>>', self.load_server_config)
        
        # 连接参数
        ttk.Label(connection_frame, text="主机:").grid(row=0, column=2, padx=(10, 5))
        self.host_entry = ttk.Entry(connection_frame, width=20)
        self.host_entry.grid(row=0, column=3, padx=(0, 10))
        
        ttk.Label(connection_frame, text="端口:").grid(row=0, column=4, padx=(0, 5))
        self.port_entry = ttk.Entry(connection_frame, width=8)
        self.port_entry.insert(0, "22")
        self.port_entry.grid(row=0, column=5, padx=(0, 10))
        
        ttk.Label(connection_frame, text="用户名:").grid(row=1, column=0, padx=(0, 5), pady=(10, 0))
        self.username_entry = ttk.Entry(connection_frame, width=20)
        self.username_entry.grid(row=1, column=1, padx=(0, 10), pady=(10, 0))
        
        ttk.Label(connection_frame, text="密码:").grid(row=1, column=2, padx=(10, 5), pady=(10, 0))
        self.password_entry = ttk.Entry(connection_frame, width=20, show="*")
        self.password_entry.grid(row=1, column=3, padx=(0, 10), pady=(10, 0))
        
        ttk.Label(connection_frame, text="密钥文件:").grid(row=1, column=4, padx=(0, 5), pady=(10, 0))
        self.keyfile_entry = ttk.Entry(connection_frame, width=20)
        self.keyfile_entry.grid(row=1, column=5, padx=(0, 10), pady=(10, 0))
        ttk.Button(connection_frame, text="浏览", width=8, 
                  command=self.browse_keyfile).grid(row=1, column=6, padx=(5, 0), pady=(10, 0))
        
        # 连接按钮
        self.connect_button = ttk.Button(connection_frame, text="连接", 
                                        command=self.toggle_connection, width=15)
        self.connect_button.grid(row=0, column=7, rowspan=2, padx=(20, 0), pady=(10, 0))
        
        # 服务器名称保存
        ttk.Label(connection_frame, text="配置名称:").grid(row=2, column=0, padx=(0, 5), pady=(10, 0))
        self.config_name_entry = ttk.Entry(connection_frame, width=20)
        self.config_name_entry.grid(row=2, column=1, padx=(0, 10), pady=(10, 0))
        
        ttk.Button(connection_frame, text="保存配置", command=self.save_server_config).grid(
            row=2, column=2, padx=(10, 5), pady=(10, 0))
        ttk.Button(connection_frame, text="删除配置", command=self.delete_server_config).grid(
            row=2, column=3, padx=(5, 10), pady=(10, 0))
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, 
                              anchor=tk.W, padding=(5, 2))
        status_bar.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # 创建主内容框架
        content_frame = ttk.Frame(main_frame)
        content_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        content_frame.columnconfigure(0, weight=3)
        content_frame.columnconfigure(1, weight=2)
        content_frame.rowconfigure(0, weight=1)
        
        # 左侧文件树框架
        tree_frame = ttk.LabelFrame(content_frame, text="远程文件系统", padding="5")
        tree_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(1, weight=1)
        
        # 路径导航
        path_frame = ttk.Frame(tree_frame)
        path_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        ttk.Button(path_frame, text="首页", width=8, 
                  command=lambda: self.change_directory("/")).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(path_frame, text="上级", width=8, 
                  command=self.go_parent).pack(side=tk.LEFT, padx=(0, 5))
        
        self.path_var = tk.StringVar(value="/")
        self.path_entry = ttk.Entry(path_frame, textvariable=self.path_var)
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.path_entry.bind('<Return>', lambda e: self.change_directory(self.path_var.get()))
        
        ttk.Button(path_frame, text="刷新", width=8, 
                  command=self.refresh_file_list).pack(side=tk.LEFT)
        
        # 文件树
        self.tree = ttk.Treeview(tree_frame, columns=("size", "type", "modified"), 
                                selectmode="extended")
        
        # 设置列
        self.tree.column("#0", width=300, minwidth=200)
        self.tree.column("size", width=80, minwidth=60)
        self.tree.column("type", width=80, minwidth=60)
        self.tree.column("modified", width=120, minwidth=100)
        
        # 设置列标题
        self.tree.heading("#0", text="名称", anchor=tk.W)
        self.tree.heading("size", text="大小", anchor=tk.W)
        self.tree.heading("type", text="类型", anchor=tk.W)
        self.tree.heading("modified", text="修改时间", anchor=tk.W)
        
        # 添加滚动条
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        
        self.tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_scroll.grid(row=1, column=1, sticky=(tk.N, tk.S))
        
        # 绑定双击事件
        self.tree.bind('<Double-Button-1>', self.on_tree_double_click)
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        
        # 文件操作按钮
        button_frame = ttk.Frame(tree_frame)
        button_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(button_frame, text="下载", command=self.download_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="删除", command=self.delete_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="新建文件夹", command=self.create_directory).pack(side=tk.LEFT, padx=(0, 5))
        
        # 右侧预览框架
        preview_frame = ttk.LabelFrame(content_frame, text="文件预览", padding="5")
        preview_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.rowconfigure(1, weight=1)
        
        # 预览信息标签
        self.preview_info_var = tk.StringVar(value="选择文件以预览")
        ttk.Label(preview_frame, textvariable=self.preview_info_var).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        # 预览文本区域
        self.preview_text = scrolledtext.ScrolledText(preview_frame, wrap=tk.WORD, 
                                                     font=self.font_normal)
        self.preview_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 预览按钮
        preview_button_frame = ttk.Frame(preview_frame)
        preview_button_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(preview_button_frame, text="清空预览", 
                  command=self.clear_preview).pack(side=tk.RIGHT)
    
    def browse_keyfile(self):
        """浏览密钥文件"""
        filename = filedialog.askopenfilename(
            title="选择SSH密钥文件",
            filetypes=[("SSH密钥文件", "*.pem"), ("所有文件", "*.*")]
        )
        if filename:
            self.keyfile_entry.delete(0, tk.END)
            self.keyfile_entry.insert(0, filename)
    
    def load_server_config(self, event=None):
        """加载选中的服务器配置"""
        selected = self.server_combo.get()
        if selected and selected in self.servers_config:
            config = self.servers_config[selected]
            self.host_entry.delete(0, tk.END)
            self.host_entry.insert(0, config.get('host', ''))
            
            self.port_entry.delete(0, tk.END)
            self.port_entry.insert(0, config.get('port', '22'))
            
            self.username_entry.delete(0, tk.END)
            self.username_entry.insert(0, config.get('username', ''))
            
            self.password_entry.delete(0, tk.END)
            self.password_entry.insert(0, config.get('password', ''))
            
            self.keyfile_entry.delete(0, tk.END)
            self.keyfile_entry.insert(0, config.get('keyfile', ''))
            
            self.config_name_entry.delete(0, tk.END)
            self.config_name_entry.insert(0, selected)
    
    def save_server_config(self):
        """保存当前服务器配置"""
        name = self.config_name_entry.get().strip()
        if not name:
            messagebox.showerror("错误", "请输入配置名称")
            return
        
        config = {
            'host': self.host_entry.get().strip(),
            'port': self.port_entry.get().strip(),
            'username': self.username_entry.get().strip(),
            'password': self.password_entry.get(),
            'keyfile': self.keyfile_entry.get().strip()
        }
        
        self.servers_config[name] = config
        self.server_combo['values'] = list(self.servers_config.keys())
        self.save_config()
        messagebox.showinfo("成功", f"配置 '{name}' 已保存")
    
    def delete_server_config(self):
        """删除选中的服务器配置"""
        selected = self.server_combo.get()
        if selected and selected in self.servers_config:
            if messagebox.askyesno("确认", f"确定要删除配置 '{selected}' 吗？"):
                del self.servers_config[selected]
                self.server_combo.set('')
                self.server_combo['values'] = list(self.servers_config.keys())
                self.save_config()
                messagebox.showinfo("成功", "配置已删除")
    
    def toggle_connection(self):
        """切换连接状态"""
        if self.ssh_client and self.ssh_client.get_transport() and self.ssh_client.get_transport().is_active():
            self.disconnect()
        else:
            self.connect()
    
    def connect(self):
        """连接SSH服务器"""
        host = self.host_entry.get().strip()
        port = int(self.port_entry.get().strip() or 22)
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        keyfile = self.keyfile_entry.get().strip()
        
        if not all([host, username]):
            messagebox.showerror("错误", "请填写主机和用户名")
            return
        
        # 在后台线程中连接
        self.status_var.set("正在连接...")
        self.connect_button.config(state='disabled')
        
        thread = threading.Thread(target=self._connect_thread, 
                                 args=(host, port, username, password, keyfile))
        thread.daemon = True
        thread.start()
    
    def _connect_thread(self, host, port, username, password, keyfile):
        """连接线程"""
        try:
            self.ssh_client = paramiko.SSHClient()
            self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            if keyfile and os.path.exists(keyfile):
                # 使用密钥认证
                key = paramiko.RSAKey.from_private_key_file(keyfile)
                self.ssh_client.connect(host, port, username, pkey=key, timeout=10)
            else:
                # 使用密码认证
                self.ssh_client.connect(host, port, username, password, timeout=10)
            
            # 创建SFTP客户端
            self.sftp_client = self.ssh_client.open_sftp()
            
            # 更新UI
            self.root.after(0, self._on_connect_success)
            
        except Exception as e:
            self.root.after(0, self._on_connect_error, str(e))
    
    def _on_connect_success(self):
        """连接成功回调"""
        self.status_var.set(f"已连接到 {self.host_entry.get()}")
        self.connect_button.config(text="断开", state='normal')
        
        # 获取根目录文件列表
        self.change_directory("/")
    
    def _on_connect_error(self, error_msg):
        """连接失败回调"""
        self.status_var.set("连接失败")
        self.connect_button.config(state='normal')
        messagebox.showerror("连接错误", f"连接失败: {error_msg}")
    
    def disconnect(self):
        """断开连接"""
        try:
            if self.sftp_client:
                self.sftp_client.close()
            if self.ssh_client:
                self.ssh_client.close()
        except:
            pass
        
        self.ssh_client = None
        self.sftp_client = None
        
        self.status_var.set("已断开连接")
        self.connect_button.config(text="连接")
        
        # 清空文件树
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        self.preview_info_var.set("选择文件以预览")
        self.preview_text.delete(1.0, tk.END)
    
    def change_directory(self, path):
        """改变当前目录"""
        if not self.sftp_client:
            messagebox.showerror("错误", "未连接到服务器")
            return
        
        try:
            # 检查路径是否存在
            try:
                self.sftp_client.stat(path)
            except:
                messagebox.showerror("错误", f"路径不存在: {path}")
                return
            
            self.current_path = path
            self.path_var.set(path)
            
            # 获取目录内容
            self.refresh_file_list()
            
        except Exception as e:
            messagebox.showerror("错误", f"无法访问目录: {str(e)}")
    
    def go_parent(self):
        """返回上级目录"""
        if self.current_path == "/":
            return
        
        parent = os.path.dirname(self.current_path.rstrip('/'))
        if not parent:
            parent = "/"
        
        self.change_directory(parent)
    
    def refresh_file_list(self):
        """刷新文件列表"""
        if not self.sftp_client:
            return
        
        # 清空当前树
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            # 获取文件列表
            files = self.sftp_client.listdir_attr(self.current_path)
            
            # 先添加目录，再添加文件
            dirs = []
            regular_files = []
            
            for f in files:
                if self.is_directory(f):
                    dirs.append(f)
                else:
                    regular_files.append(f)
            
            # 添加目录
            for f in sorted(dirs, key=lambda x: x.filename.lower()):
                self.add_tree_item(f, "directory")
            
            # 添加文件
            for f in sorted(regular_files, key=lambda x: x.filename.lower()):
                self.add_tree_item(f, "file")
                
        except Exception as e:
            messagebox.showerror("错误", f"无法读取目录: {str(e)}")
    
    def is_directory(self, f):
        """检查是否为目录"""
        return f.st_mode & 0o40000
    
    def add_tree_item(self, f, item_type):
        """添加项目到文件树"""
        size = self.format_size(f.st_size) if item_type == "file" else ""
        
        # 格式化修改时间
        modified = datetime.fromtimestamp(f.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
        
        # 添加项目
        item_id = self.tree.insert("", "end", text=f.filename, 
                                  values=(size, item_type, modified))
        
        # 如果是目录，添加一个虚拟子节点以便显示展开图标
        if item_type == "directory":
            self.tree.insert(item_id, "end", text="加载中...")
    
    def format_size(self, size):
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"
    
    def on_tree_double_click(self, event):
        """树形视图双击事件"""
        item = self.tree.selection()[0] if self.tree.selection() else None
        if not item:
            return
        
        # 获取项目信息
        item_text = self.tree.item(item, "text")
        item_values = self.tree.item(item, "values")
        
        if item_values and item_values[1] == "directory":
            # 如果是目录，进入该目录
            new_path = os.path.join(self.current_path.rstrip('/'), item_text)
            self.change_directory(new_path)
    
    def on_tree_select(self, event):
        """树形视图选择事件"""
        item = self.tree.selection()[0] if self.tree.selection() else None
        if not item:
            return
        
        # 获取项目信息
        item_text = self.tree.item(item, "text")
        item_values = self.tree.item(item, "values")
        
        if item_values and item_values[1] == "file":
            # 如果是文件，预览文件内容
            file_path = os.path.join(self.current_path.rstrip('/'), item_text)
            self.preview_file(file_path)
    
    def preview_file(self, file_path):
        """预览文件内容"""
        if not self.sftp_client:
            return
        
        try:
            # 获取文件信息
            file_stat = self.sftp_client.stat(file_path)
            
            # 检查文件大小（限制预览大小为1MB）
            if file_stat.st_size > 1024 * 1024:
                self.preview_info_var.set(f"文件太大 ({self.format_size(file_stat.st_size)})，不进行预览")
                self.preview_text.delete(1.0, tk.END)
                self.preview_text.insert(1.0, f"文件大小: {self.format_size(file_stat.st_size)}\n")
                self.preview_text.insert(2.0, "文件过大，请下载后查看。")
                return
            
            # 读取文件内容
            with self.sftp_client.open(file_path, 'r') as f:
                content = f.read()
            
            # 更新预览信息
            self.preview_info_var.set(f"预览: {os.path.basename(file_path)}")
            
            # 清空并显示内容
            self.preview_text.delete(1.0, tk.END)
            
            # 尝试按文本显示
            try:
                # 尝试解码为UTF-8
                if isinstance(content, bytes):
                    content = content.decode('utf-8', errors='replace')
                self.preview_text.insert(1.0, content)
            except:
                # 如果是二进制文件，显示十六进制预览
                self.preview_text.insert(1.0, f"二进制文件，大小: {self.format_size(file_stat.st_size)}\n")
                self.preview_text.insert(2.0, "无法以文本形式预览。")
            
        except Exception as e:
            self.preview_info_var.set("预览错误")
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, f"无法预览文件: {str(e)}")
    
    def clear_preview(self):
        """清空预览区域"""
        self.preview_info_var.set("选择文件以预览")
        self.preview_text.delete(1.0, tk.END)
    
    def download_file(self):
        """下载选中的文件"""
        if not self.sftp_client:
            messagebox.showerror("错误", "未连接到服务器")
            return
        
        items = self.tree.selection()
        if not items:
            messagebox.showinfo("提示", "请先选择要下载的文件")
            return
        
        for item in items:
            item_text = self.tree.item(item, "text")
            item_values = self.tree.item(item, "values")
            
            if item_values and item_values[1] == "file":
                remote_path = os.path.join(self.current_path.rstrip('/'), item_text)
                
                # 选择保存位置
                local_path = filedialog.asksaveasfilename(
                    title=f"保存 {item_text}",
                    initialfile=item_text
                )
                
                if local_path:
                    try:
                        self.sftp_client.get(remote_path, local_path)
                        messagebox.showinfo("成功", f"文件已下载到: {local_path}")
                    except Exception as e:
                        messagebox.showerror("错误", f"下载失败: {str(e)}")
    
    def delete_file(self):
        """删除选中的文件或目录"""
        if not self.sftp_client:
            messagebox.showerror("错误", "未连接到服务器")
            return
        
        items = self.tree.selection()
        if not items:
            messagebox.showinfo("提示", "请先选择要删除的项目")
            return
        
        if not messagebox.askyesno("确认删除", "确定要删除选中的项目吗？"):
            return
        
        for item in items:
            item_text = self.tree.item(item, "text")
            item_values = self.tree.item(item, "values")
            
            remote_path = os.path.join(self.current_path.rstrip('/'), item_text)
            
            try:
                if item_values and item_values[1] == "directory":
                    # 删除目录
                    self.delete_directory_recursive(remote_path)
                else:
                    # 删除文件
                    self.sftp_client.remove(remote_path)
                
            except Exception as e:
                messagebox.showerror("错误", f"删除失败: {str(e)}")
        
        # 刷新文件列表
        self.refresh_file_list()
    
    def delete_directory_recursive(self, remote_path):
        """递归删除目录"""
        for f in self.sftp_client.listdir_attr(remote_path):
            filepath = os.path.join(remote_path, f.filename)
            
            if self.is_directory(f):
                self.delete_directory_recursive(filepath)
            else:
                self.sftp_client.remove(filepath)
        
        self.sftp_client.rmdir(remote_path)
    
    def create_directory(self):
        """创建新目录"""
        if not self.sftp_client:
            messagebox.showerror("错误", "未连接到服务器")
            return
        
        dir_name = tk.simpledialog.askstring("新建文件夹", "请输入文件夹名称:")
        if dir_name:
            try:
                remote_path = os.path.join(self.current_path.rstrip('/'), dir_name)
                self.sftp_client.mkdir(remote_path)
                self.refresh_file_list()
            except Exception as e:
                messagebox.showerror("错误", f"创建失败: {str(e)}")
    
    def on_closing(self):
        """窗口关闭事件"""
        self.disconnect()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = SSHFileBrowser(root)
    
    # 设置窗口图标（可选）
    try:
        root.iconbitmap(default='icon.ico')
    except:
        pass
    
    root.mainloop()

if __name__ == "__main__":
    main()