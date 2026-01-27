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

# 设置主题和外观
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class SimpleRemoteEditor(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 窗口设置
        self.title("玄剑公会 - 简易远程编辑器")
        self.geometry("1200x700")
        
        # 初始化变量
        self.remote_root_path = "/var/www/mywebsite"
        self.data = {"decisions": [], "weekly": []}
        self.current_article_id = 0
        
        # SSH/SFTP相关
        self.ssh = None
        self.sftp = None
        self.is_connected = False
        
        # 连接信息
        self.connection_config = {
            "host": "",
            "port": 22,
            "username": "",
            "password": "",
            "remote_path": "/var/www/mywebsite"
        }
        
        # 创建界面
        self.setup_ui()
        
        # 绑定关闭事件
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_ui(self):
        """创建用户界面"""
        # 设置网格布局
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # 顶部工具栏
        toolbar = ctk.CTkFrame(self, height=60)
        toolbar.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        toolbar.grid_columnconfigure(1, weight=1)
        
        # 连接状态
        self.connection_status = ctk.CTkLabel(
            toolbar,
            text="❌ 未连接",
            text_color="#dc3545",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.connection_status.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        # 服务器信息
        server_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        server_frame.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        ctk.CTkLabel(server_frame, text="服务器:").pack(side="left", padx=(0, 5))
        self.server_info = ctk.CTkLabel(server_frame, text="未连接", text_color="gray")
        self.server_info.pack(side="left")
        
        # 连接按钮
        self.connect_btn = ctk.CTkButton(
            toolbar,
            text="连接服务器",
            width=100,
            command=self.show_connection_dialog
        )
        self.connect_btn.grid(row=0, column=2, padx=10, pady=10)
        
        # 同步按钮
        self.sync_btn = ctk.CTkButton(
            toolbar,
            text="🔄 同步",
            width=80,
            state="disabled",
            command=self.sync_data
        )
        self.sync_btn.grid(row=0, column=3, padx=5, pady=10)
        
        # 主内容区域
        main_content = ctk.CTkFrame(self)
        main_content.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        main_content.grid_columnconfigure(0, weight=1)
        main_content.grid_rowconfigure(1, weight=1)
        
        # 文章类型和选择
        type_frame = ctk.CTkFrame(main_content)
        type_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        ctk.CTkLabel(type_frame, text="文章类型:").pack(side="left", padx=10, pady=10)
        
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
        select_frame.pack(side="right", padx=10, pady=10)
        
        ctk.CTkLabel(select_frame, text="选择文章:").pack(side="left", padx=(0, 5))
        
        self.article_var = ctk.StringVar()
        self.article_combo = ctk.CTkComboBox(
            select_frame,
            variable=self.article_var,
            state="readonly",
            width=300,
            command=self.on_article_select
        )
        self.article_combo.pack(side="left", padx=(0, 5))
        
        ctk.CTkButton(
            select_frame,
            text="新建",
            width=60,
            command=self.new_article
        ).pack(side="left")
        
        # 编辑区域
        editor_frame = ctk.CTkFrame(main_content)
        editor_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        editor_frame.grid_columnconfigure(0, weight=1)
        editor_frame.grid_rowconfigure(1, weight=1)
        
        # 文章信息区域
        info_frame = ctk.CTkFrame(editor_frame)
        info_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        info_frame.grid_columnconfigure(1, weight=1)
        
        # 标题
        ctk.CTkLabel(info_frame, text="标题:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.title_entry = ctk.CTkEntry(info_frame)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        # 日期
        ctk.CTkLabel(info_frame, text="日期:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.date_entry = ctk.CTkEntry(info_frame, width=150)
        self.date_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # 发布机构
        ctk.CTkLabel(info_frame, text="发布机构:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.publisher_entry = ctk.CTkEntry(info_frame)
        self.publisher_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
        self.publisher_entry.insert(0, "玄剑公会高层管理组")
        
        # 标签
        ctk.CTkLabel(info_frame, text="标签:").grid(row=3, column=0, padx=5, pady=5, sticky="w")
        self.tags_entry = ctk.CTkEntry(info_frame)
        self.tags_entry.grid(row=3, column=1, padx=5, pady=5, sticky="ew")
        
        # 内容编辑区域
        content_frame = ctk.CTkFrame(editor_frame)
        content_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)
        
        self.content_text = scrolledtext.ScrolledText(
            content_frame,
            wrap=tk.WORD,
            font=('Microsoft YaHei', 12),
            bg=ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1],
            fg=ctk.ThemeManager.theme["CTkLabel"]["text_color"][1],
            height=20
        )
        self.content_text.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # 底部按钮
        button_frame = ctk.CTkFrame(main_content)
        button_frame.grid(row=2, column=0, sticky="ew")
        
        buttons = [
            ("💾 保存", self.save_article, "#28a745"),
            ("📤 上传", self.upload_article, "#007bff"),
            ("🗑️ 删除", self.delete_article, "#dc3545"),
            ("🔄 重置", self.reset_article, "#6c757d")
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = ctk.CTkButton(
                button_frame,
                text=text,
                height=35,
                fg_color=color,
                command=command
            )
            btn.grid(row=0, column=i, padx=5, pady=10)
        
        # 状态栏
        self.status_label = ctk.CTkLabel(
            self,
            text="就绪",
            text_color="gray"
        )
        self.status_label.grid(row=2, column=0, padx=10, pady=5, sticky="w")
    
    def show_connection_dialog(self):
        """显示连接对话框"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("连接服务器")
        dialog.geometry("500x400")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        
        # 居中显示
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - dialog.winfo_width()) // 2
        y = self.winfo_y() + (self.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        # 内容
        ctk.CTkLabel(
            dialog,
            text="连接服务器",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(20, 10))
        
        # 表单
        form_frame = ctk.CTkFrame(dialog)
        form_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        fields = [
            ("主机地址:", "host", "localhost"),
            ("端口:", "port", "22"),
            ("用户名:", "username", ""),
            ("密码:", "password", ""),
            ("远程路径:", "remote_path", "/var/www/mywebsite")
        ]
        
        entries = {}
        for i, (label, key, default) in enumerate(fields):
            ctk.CTkLabel(form_frame, text=label).grid(
                row=i, column=0, padx=10, pady=10, sticky="w"
            )
            
            if label == "密码:":
                entry = ctk.CTkEntry(form_frame, show="*", width=300)
            else:
                entry = ctk.CTkEntry(form_frame, width=300)
                if default:
                    entry.insert(0, default)
            
            entry.grid(row=i, column=1, padx=10, pady=10, sticky="w")
            entries[key] = entry
        
        # 测试连接按钮
        test_btn = ctk.CTkButton(
            dialog,
            text="测试连接",
            command=lambda: self.test_connection_simple(entries, dialog)
        )
        test_btn.pack(pady=(0, 10))
        
        # 连接按钮
        connect_btn = ctk.CTkButton(
            dialog,
            text="连接",
            command=lambda: self.connect_simple(entries, dialog)
        )
        connect_btn.pack(pady=(0, 20))
    
    def test_connection_simple(self, entries, dialog):
        """测试连接"""
        try:
            host = entries["host"].get().strip()
            port = int(entries["port"].get().strip())
            username = entries["username"].get().strip()
            password = entries["password"].get().strip()
            
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(host, port, username, password, timeout=10)
            ssh.close()
            
            messagebox.showinfo("测试成功", "连接测试成功！")
            
        except Exception as e:
            messagebox.showerror("连接失败", f"连接失败：{str(e)}")
    
    def connect_simple(self, entries, dialog):
        """简单连接"""
        self.connection_config = {
            "host": entries["host"].get().strip(),
            "port": int(entries["port"].get().strip()),
            "username": entries["username"].get().strip(),
            "password": entries["password"].get().strip(),
            "remote_path": entries["remote_path"].get().strip()
        }
        
        dialog.destroy()
        
        # 在后台连接
        self.connect_btn.configure(state="disabled", text="连接中...")
        threading.Thread(target=self._connect_simple_thread, daemon=True).start()
    
    def _connect_simple_thread(self):
        """简单连接线程"""
        try:
            # 连接SSH
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            self.ssh.connect(
                hostname=self.connection_config["host"],
                port=self.connection_config["port"],
                username=self.connection_config["username"],
                password=self.connection_config["password"],
                timeout=15,
                banner_timeout=15
            )
            
            # 打开SFTP
            self.sftp = self.ssh.open_sftp()
            self.is_connected = True
            
            # 更新UI
            self.after(0, self._on_connect_success_simple)
            
        except Exception as e:
            self.after(0, self._on_connect_error_simple, str(e))
    
    def _on_connect_success_simple(self):
        """连接成功"""
        self.connect_btn.configure(text="已连接", state="normal")
        self.connection_status.configure(text="✅ 已连接", text_color="#28a745")
        self.server_info.configure(
            text=f"{self.connection_config['username']}@{self.connection_config['host']}"
        )
        self.sync_btn.configure(state="normal")
        
        messagebox.showinfo("连接成功", "已成功连接到服务器！")
        
        # 自动同步数据
        self.sync_data()
    
    def _on_connect_error_simple(self, error_msg):
        """连接失败"""
        self.connect_btn.configure(text="连接服务器", state="normal")
        self.connection_status.configure(text="❌ 连接失败", text_color="#dc3545")
        messagebox.showerror("连接错误", f"连接失败：\n{error_msg}")
    
    def sync_data(self):
        """同步数据"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接服务器")
            return
        
        self.sync_btn.configure(state="disabled", text="同步中...")
        
        threading.Thread(target=self._sync_data_thread, daemon=True).start()
    
    def _sync_data_thread(self):
        """同步数据线程"""
        try:
            # 尝试读取JSON文件
            json_path = f"{self.connection_config['remote_path']}/data/posts.json"
            
            try:
                # 尝试直接读取文件
                with self.sftp.open(json_path, 'r') as f:
                    json_data = f.read().decode('utf-8')
                    self.data = json.loads(json_data)
                    
                # 同步内容文件
                for article_type in ["decisions", "weekly"]:
                    for article in self.data.get(article_type, []):
                        content_file = article.get('contentFile', '')
                        if content_file:
                            try:
                                remote_path = f"{self.connection_config['remote_path']}/{content_file}"
                                with self.sftp.open(remote_path, 'r') as f:
                                    # 这里只是读取，可以保存到本地缓存
                                    pass
                            except:
                                pass  # 忽略单个文件错误
                
                self.after(0, self._on_sync_success)
                
            except FileNotFoundError:
                self.after(0, self._on_sync_no_json)
                
        except Exception as e:
            self.after(0, self._on_sync_error, str(e))
    
    def _on_sync_success(self):
        """同步成功"""
        self.sync_btn.configure(state="normal", text="🔄 同步")
        
        # 更新文章列表
        self.load_articles_list()
        
        messagebox.showinfo("同步成功", f"已同步{len(self.data['decisions'])}篇决策和{len(self.data['weekly'])}篇周报")
    
    def _on_sync_no_json(self):
        """没有JSON文件"""
        self.sync_btn.configure(state="normal", text="🔄 同步")
        self.data = {"decisions": [], "weekly": []}
        self.load_articles_list()
        messagebox.showinfo("提示", "未找到配置文件，已创建空列表")
    
    def _on_sync_error(self, error_msg):
        """同步错误"""
        self.sync_btn.configure(state="normal", text="🔄 同步")
        messagebox.showerror("同步错误", f"同步失败：\n{error_msg}")
    
    def load_articles_list(self):
        """加载文章列表"""
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        # 更新下拉框
        titles = [article.get('title', '无标题') for article in articles]
        self.article_combo.configure(values=titles)
        
        if titles:
            self.article_combo.set(titles[0])
            self.load_article_data(articles[0])
        else:
            self.clear_form()
    
    def load_article_data(self, article):
        """加载文章数据"""
        self.clear_form()
        
        self.title_entry.insert(0, article.get('title', ''))
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, article.get('date', datetime.now().strftime("%Y-%m-%d")))
        self.publisher_entry.delete(0, tk.END)
        self.publisher_entry.insert(0, article.get('publisher', ''))
        
        tags = article.get('tags', [])
        if isinstance(tags, list):
            self.tags_entry.insert(0, ', '.join(tags))
        
        # 获取内容
        content_file = article.get('contentFile', '')
        if content_file and self.is_connected:
            try:
                remote_path = f"{self.connection_config['remote_path']}/{content_file}"
                with self.sftp.open(remote_path, 'r') as f:
                    content = f.read().decode('utf-8')
                    self.content_text.delete(1.0, tk.END)
                    self.content_text.insert(1.0, content)
            except:
                self.content_text.delete(1.0, tk.END)
                self.content_text.insert(1.0, "[无法读取内容文件]")
        
        self.current_article_id = article.get('id', 0)
        self.status_label.configure(text=f"已加载文章 ID: {self.current_article_id}")
    
    def clear_form(self):
        """清空表单"""
        self.title_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.publisher_entry.delete(0, tk.END)
        self.publisher_entry.insert(0, "玄剑公会高层管理组")
        self.tags_entry.delete(0, tk.END)
        self.content_text.delete(1.0, tk.END)
        self.current_article_id = 0
    
    def save_article(self):
        """保存文章"""
        # 验证输入
        title = self.title_entry.get().strip()
        date = self.date_entry.get().strip()
        publisher = self.publisher_entry.get().strip()
        content = self.content_text.get(1.0, tk.END).strip()
        
        if not all([title, date, publisher, content]):
            messagebox.showwarning("警告", "请填写所有必填字段")
            return
        
        # 处理标签
        tags_str = self.tags_entry.get().strip()
        tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()] if tags_str else []
        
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
        
        article_data = {
            "id": self.current_article_id,
            "title": title,
            "date": date,
            "publisher": publisher,
            "tags": tags,
            "images": [],
            "contentFile": content_file,
            "content": content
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
        
        # 更新列表
        self.load_articles_list()
        
        messagebox.showinfo("成功", "文章已保存到本地缓存")
    
    def upload_article(self):
        """上传文章"""
        if not self.is_connected:
            messagebox.showwarning("未连接", "请先连接服务器")
            return
        
        # 先保存
        self.save_article()
        
        threading.Thread(target=self._upload_article_thread, daemon=True).start()
    
    def _upload_article_thread(self):
        """上传文章线程"""
        try:
            article_type = self.article_type.get()
            articles = self.data.get(article_type, [])
            article_data = None
            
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
                remote_path = f"{self.connection_config['remote_path']}/{content_file}"
                
                # 确保目录存在
                remote_dir = os.path.dirname(remote_path)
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
                
                # 上传文件
                with self.sftp.open(remote_path, 'w') as f:
                    f.write(content.encode('utf-8'))
            
            # 上传JSON文件
            json_path = f"{self.connection_config['remote_path']}/data/posts.json"
            
            try:
                self.sftp.stat(os.path.dirname(json_path))
            except FileNotFoundError:
                self.sftp.mkdir(os.path.dirname(json_path))
            
            with self.sftp.open(json_path, 'w') as f:
                json_str = json.dumps(self.data, ensure_ascii=False, indent=2)
                f.write(json_str.encode('utf-8'))
            
            self.after(0, self._on_upload_success)
            
        except Exception as e:
            self.after(0, self._on_upload_error, str(e))
    
    def _on_upload_success(self):
        """上传成功"""
        messagebox.showinfo("成功", "文章已上传到服务器")
        self.status_label.configure(text="文章已上传")
    
    def _on_upload_error(self, error_msg):
        """上传错误"""
        messagebox.showerror("上传错误", f"上传失败：\n{error_msg}")
        self.status_label.configure(text="上传失败")
    
    def delete_article(self):
        """删除文章"""
        if not self.current_article_id:
            messagebox.showwarning("警告", "没有选中任何文章")
            return
        
        response = messagebox.askyesno("确认删除", "确定要删除这篇文章吗？")
        if not response:
            return
        
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        new_articles = [article for article in articles if article.get('id') != self.current_article_id]
        self.data[article_type] = new_articles
        
        self.clear_form()
        self.load_articles_list()
        
        messagebox.showinfo("成功", "文章已删除")
    
    def reset_article(self):
        """重置文章"""
        response = messagebox.askyesno("确认重置", "确定要重置当前文章吗？")
        if response:
            self.clear_form()
    
    def new_article(self):
        """新建文章"""
        if self.content_text.get(1.0, tk.END).strip():
            response = messagebox.askyesnocancel("新建文章", "当前文章尚未保存，是否保存？")
            if response is None:
                return
            elif response:
                self.save_article()
        
        self.clear_form()
        self.article_combo.set("")
        
        article_type = self.article_type.get()
        articles = self.data.get(article_type, [])
        
        if articles:
            max_id = max(article.get('id', 0) for article in articles)
            self.current_article_id = max_id + 1
        else:
            self.current_article_id = 1
        
        self.status_label.configure(text=f"新建文章 ID: {self.current_article_id}")
    
    def on_type_change(self):
        """文章类型改变"""
        self.load_articles_list()
    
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
    
    def on_closing(self):
        """关闭窗口"""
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
    app = SimpleRemoteEditor()
    app.mainloop()

if __name__ == "__main__":
    main()