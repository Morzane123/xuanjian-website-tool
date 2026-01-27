# 玄剑公会远程网站维护工具 v3.0

## 📋 项目概述
玄剑公会远程网站维护工具是一个专业的网站内容管理和部署工具，专为玄剑公会官网设计。该工具通过SSH/SFTP协议连接到远程服务器，提供可视化的文章编辑、文件管理、网站同步和部署功能。

## ✨ 核心特性
###🔌 远程连接管理
支持SSH/SFTP协议连接远程服务器

连接配置保存和历史记录

自动检测网站结构

实时连接状态监控

###📝 智能文章编辑器
可视化文章编辑界面（决策/周报）

实时字数统计和格式验证

标签管理和图片预览

本地缓存和自动保存

###🔄 智能同步系统
双向同步（本地↔服务器）

增量更新，仅传输更改文件

自动冲突检测和解决

实时同步状态显示

###🚀 一键部署功能
全站备份和恢复

批量文件上传/下载

Git集成（可扩展）

部署历史记录

###📊 网站分析工具
网站结构可视化

文件统计和大小分析

内容质量检查

性能监控

###🛠️ 技术栈
前端界面: CustomTkinter（现代化UI框架）

远程连接: Paramiko（SSH/SFTP客户端）

数据格式: JSON、TXT

本地缓存: 临时文件系统

开发语言: Python 3.7+

跨平台: Windows、macOS、Linux

###📦 安装指南
系统要求
Python 3.7 或更高版本

至少 2GB 可用内存

100MB 可用磁盘空间

网络连接（用于远程访问）

安装步骤
克隆或下载项目



```bash
bash
git clone https://github.com/xuanjian-guild/website-manager.git
cd website-manager
```
安装依赖包


```bash
bash
pip install -r requirements.txt
```
或手动安装：

```bash
bash
pip install customtkinter paramiko
运行程序

```
```bash
bash
python main.py
可选：创建桌面快捷方式
```

Windows: 右键点击程序 → 发送到 → 桌面快捷方式

macOS: 将程序拖到Dock

Linux: 创建.desktop文件

快速启动（Windows用户）
对于Windows用户，我们提供了预编译的可执行文件：

下载 玄剑公会网站维护工具.exe

双击运行

无需安装Python环境

###🚀 使用指南
首次使用流程
连接服务器



    text
    服务器连接 → 输入连接信息 → 测试连接 → 连接成功
    扫描网站结构
    


    text
    自动扫描 → 显示网站结构 → 检测配置文件 → 加载数据
    开始编辑



    text
    选择文章类型 → 编辑文章 → 保存到本地 → 上传到服务器
###详细功能说明
####1. 服务器连接管理
主机地址: 服务器IP或域名

端口: SSH端口（默认22）

用户名: 服务器登录用户名

密码: 服务器登录密码

远程路径: 网站根目录（如：/var/www/html）

####2. 文章编辑
文章类型: 公会决策 / 玄剑周报

标题: 必填，支持中文字符

发布日期: YYYY-MM-DD格式

发布机构: 默认"玄剑公会高层管理组"

标签: 逗号分隔，用于分类和搜索

图片: 逗号分隔的图片文件名

内容: 文章正文，支持多行文本

####3. 文件管理
本地缓存: 自动创建的临时工作区

远程同步: 双向文件同步

批量操作: 多文件上传/下载

冲突解决: 手动选择保留版本

####4. 部署功能
一键部署: 全站更新到服务器

增量更新: 仅更新修改过的文件

备份恢复: 完整网站备份和恢复

版本管理: 部署历史记录

⚙️ 配置文件
连接配置文件示例
```json
json
{
  "host": "example.com",
  "port": 22,
  "username": "admin",
  "password": "encrypted_password",
  "remote_path": "/var/www/xuanjian",
  "last_connected": "2024-01-20T10:30:00"
}
```
网站配置文件（posts.json）
```json
json
{
  "decisions": [
    {
      "id": 1,
      "title": "【置顶】玄剑公会近期任务",
      "date": "2025-11-16",
      "publisher": "玄剑公会高层管理组",
      "contentFile": "data/decisions/20251116_近期任务.txt",
      "images": [],
      "tags": ["重要", "任务"]
    }
  ],
  "weekly": []
}
```
###🔧 高级配置
自定义主题
程序支持深色/浅色主题切换：

点击左下角主题按钮

选择"系统"、"深色"或"浅色"

设置自动保存

快捷键列表
Ctrl+S: 保存当前文章

Ctrl+U: 上传到服务器

Ctrl+N: 新建文章

Ctrl+F: 搜索文章

F5: 刷新数据

Esc: 返回/取消

网络代理设置
如果需要通过代理连接：

```python
python
#在设置中配置代理
proxy_host = "proxy.example.com"
proxy_port = 8080
```
###📈 性能优化
####网络优化
启用压缩传输

使用持久连接

批量操作减少请求

本地缓存减少网络开销

####内存优化
分页加载大文件列表

及时释放不用的资源

启用内存监控

####磁盘优化
定期清理临时文件

使用增量备份

压缩传输数据

###🔒 安全指南
####连接安全
使用SSH密钥认证（推荐）

定期更换密码

限制登录IP

启用双重认证

####数据安全
本地缓存加密

配置文件加密存储

操作日志记录

定期备份重要数据

####权限管理
使用最小权限原则

分离开发和运维账号

定期审计权限

及时撤销不再需要的权限

###🤝 协作指南
####多人协作流程


    text
    开发环境 → 本地测试 → 代码审查 → 部署测试 → 生产环境
    版本控制
    使用Git管理配置更改
    
提交清晰的提交信息

代码审查流程

分支管理策略

####冲突解决
优先使用自动合并

复杂冲突手动解决

保留双方修改历史

测试合并结果

###📚 API参考
内部API
```python
python
# 连接管理
connect(host, port, username, password)
disconnect()
test_connection()

# 文件操作
sync_from_server()
upload_file(local_path, remote_path)
download_file(remote_path, local_path)

# 内容管理
create_article(data)
update_article(id, data)
delete_article(id)
list_articles(type)
Webhook支持
```
程序支持通过Webhook通知：

部署完成通知

错误报警

状态更新

###🧪 测试指南
单元测试
```bash
bash
python -m pytest tests/unit/
集成测试
bash
python -m pytest tests/integration/
端到端测试
bash
python tests/e2e/test_full_workflow.py
```
###📞 技术支持
####获取帮助
查看文档: 阅读本README和手册

社区支持: 访问玄剑公会技术论坛

问题反馈: 提交GitHub Issue

紧急支持: 联系技术负责人

####联系方式
技术负责人: faqiu234, Morzane123

问题反馈: issues@xuanjian-guild.org

###📄 许可证
本项目基于MIT许可证开源：

允许商业使用

允许修改和分发

允许私人使用

保留版权声明

###🔮 未来规划
####短期目标
集成Git版本控制

添加实时协作功能

支持多语言界面

增强数据分析功能

####长期目标
云端同步服务

AI辅助内容生成

移动端应用

插件生态系统

###🙏 贡献指南
我们欢迎各种形式的贡献：

报告Bug

提交功能请求

改进文档

提交代码

翻译本地化

####开发流程
Fork项目

创建特性分支

提交更改

推送到分支

创建Pull Request

###🌟 致谢
感谢以下贡献者：

开发团队: faqiu234, Morzane123

测试团队: 玄剑公会测试组

设计团队: 北域工作室

社区贡献者: 所有参与改进的用户

*最后更新: 2024年1月20日*
*版本: 3.0.0*
© 2024 玄剑公会 版权所有