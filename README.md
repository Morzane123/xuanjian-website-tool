<div align="center">

# ⚔️ 玄剑公会网站维护工具

**Xuanjian Guild Website Maintenance Tool v4.0**

一个功能强大、界面美观的远程网站维护管理工具

[![Version](https://img.shields.io/badge/version-4.0-blue.svg)](https://github.com/morzane123/xuanjian-website-tool)
[![Python](https://img.shields.io/badge/python-3.7%2B-green.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-CC--BY--SA--4.0-orange.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)]()

</div>

---

## 📖 项目简介

玄剑公会网站维护工具是一款专为公会网站管理设计的桌面应用程序。它提供了直观的图形界面，让非技术人员也能轻松管理远程服务器上的网站内容，包括文章编辑、文件管理、数据同步等功能。

### ✨ 核心特性

- 🚀 **稳定连接** - 基于 SSH/SFTP 的安全连接
- 📝 **文章管理** - 支持公会决策和周报编辑
- 📁 **文件管理** - 类似资源管理器的操作体验
- 🔄 **版本控制** - Git 式的本地/服务器版本管理
- 📊 **网站分析** - 实时统计和分析功能
- 💾 **一键备份** - 快速备份重要数据
- 🎨 **现代界面** - 美观的 CustomTkinter 界面
- ⚡ **快速操作** - 侧边栏快速访问常用功能

---

## 🎯 功能亮点

### 1. 服务器连接管理
<div align="center">

| 功能 | 描述 |
|------|------|
| 🔌 **快速连接** | 支持保存连接配置，一键连接 |
| 📂 **路径管理** | 自动记录网站根目录 |
| 🔄 **连接测试** | 连接前测试服务器可达性 |
| 📜 **历史记录** | 自动保存最近10条连接记录 |

</div>

### 2. 文章编辑器
<div align="center">

| 功能 | 描述 |
|------|------|
| 📝 **双模式编辑** | 支持公会决策和玄剑周报 |
| 🔄 **版本控制** | 本地缓存 vs 服务器版本 |
| 📤 **一键上传** | 自动同步到服务器 |
| 👁️ **实时预览** | 所见即所得的预览功能 |
| 📊 **字数统计** | 实时显示字符和词数 |
| 🗑️ **文章管理** | 新建、编辑、删除、导出 |

</div>

### 3. 文件管理器
<div align="center">

| 功能 | 描述 |
|------|------|
| 🗂️ **树形视图** | 清晰的文件层级展示 |
| ⬅️➡️ **导航历史** | 类似资源管理器的前进/后退 |
| 📁 **目录操作** | 新建、删除、重命名文件夹 |
| 📤 **文件传输** | 上传、下载、删除文件 |
| 🔍 **结构检测** | 自动扫描网站目录结构 |
| 📋 **路径复制** | 快速复制文件路径 |

</div>

### 4. 网站分析
<div align="center">

| 功能 | 描述 |
|------|------|
| 📈 **数据统计** | 文章数量、类型分布 |
| 📰 **最近文章** | 展示最新发布的文章 |
| 📅 **时间线** | 按日期排序的文章列表 |
| 📊 **可视化** | 美观的数据卡片展示 |

</div>

---

## 🛠️ 技术栈

<div align="center">

| 技术 | 用途 |
|------|------|
| ![Python](https://img.shields.io/badge/Python-3.7%2B-blue) | 核心编程语言 |
| ![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.0%2B-green) | 现代化UI框架 |
| ![Paramiko](https://img.shields.io/badge/Paramiko-3.0%2B-orange) | SSH/SFTP客户端 |
| ![Tkinter](https://img.shields.io/badge/Tkinter-Python内置-yellow) | GUI基础框架 |

</div>

---

## 📦 安装说明

### 系统要求

- **操作系统**: Windows 10/11, Linux, macOS
- **Python版本**: 3.7 或更高版本
- **网络**: 需要SSH访问权限的服务器

### 快速安装

1. **克隆仓库**
```bash
git clone https://github.com/morzane123/xuanjian-website-tool.git
cd xuanjian-website-tool
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **运行程序**
```bash
python xjwebtool.py
```

### 依赖包

```
customtkinter>=5.0.0
paramiko>=3.0.0
```

---

## 🚀 使用指南

### 快速开始

1. **启动程序**
   - 双击运行 `xjwebtool.py` 或在终端执行 `python xjwebtool.py`

2. **连接服务器**
   - 点击侧边栏 "🔌 服务器连接"
   - 填写服务器信息（主机、端口、用户名、密码）
   - 点击 "🚀 连接服务器"

3. **管理文章**
   - 连接成功后点击 "📝 文章编辑"
   - 选择文章类型（公会决策/玄剑周报）
   - 编辑文章内容并上传到服务器

4. **文件管理**
   - 点击 "📁 文件管理" 浏览服务器文件
   - 支持上传、下载、删除、重命名等操作

### 详细教程

#### 文章编辑流程

```
1. 连接服务器 → 2. 选择文章类型 → 3. 新建/选择文章
   ↓
4. 编辑内容 → 5. 保存到本地 → 6. 上传到服务器
   ↓
7. 预览确认 → 8. 完成发布
```

#### 文件管理技巧

- **导航**: 使用前进/后退按钮快速切换目录
- **上传**: 支持拖拽文件到窗口（待实现）
- **批量操作**: 按住 Ctrl 选择多个文件
- **快捷键**: F5 刷新，Delete 删除选中项

---

## 📸 界面预览

### 主界面
```
┌─────────────────────────────────────────────────────────────┐
│  ⚔️ 玄剑公会 - 网站维护工具 v4.0                           │
├──────────────┬──────────────────────────────────────────────┤
│              │                                              │
│  ❌ 未连接   │                                              │
│              │   欢迎使用玄剑公会网站维护工具                │
│  🏠 欢迎     │                                              │
│  🔌 服务器连接│   ✅ 稳定的SSH/SFTP连接                      │
│  📝 文章编辑 │   ✅ 文章编辑和内容管理                      │
│  📁 文件管理 │   ✅ Git式版本控制                          │
│  📊 网站分析 │   ✅ 文件管理和同步                          │
│  🔧 系统设置 │   ✅ 网站结构检测                            │
│              │   ✅ 实时同步和上传                          │
│  快速操作    │   ✅ 网站分析和统计                          │
│  🔄 同步     │   ✅ 一键备份和恢复                          │
│  📤 上传     │                                              │
│  💾 备份     │                    🚀 快速开始               │
│              │                                              │
│  就绪        │                                              │
└──────────────┴──────────────────────────────────────────────┘
```

### 文章编辑器
<div align="center">

```
┌─────────────────────────────────────────────────────────────┐
│  📝 文章编辑                                    [本地缓存]  │
├─────────────────────────────────────────────────────────────┤
│  🟢 已同步                                   🔄 从服务器拉取│
├──────────────────────┬──────────────────────────────────────┤
│  文章类型:           │  文章信息                            │
│  ⚪ 公会决策         │                                      │
│  ⚪ 玄剑周报         │  标题: _________________________    │
│                      │  日期: _________________________    │
│  选择文章: [下拉菜单]│  发布机构: _____________________    │
│           [📝 新建]  │  标签: _________________________    │
│                      │  图片: _________________________    │
│                      │  文章ID: 0                           │
│                      │  字数: 0 字符                        │
│                      │  版本状态: 已同步                    │
│                      │                                      │
│                      │                                      │
│  文章内容            │                                      │
│  [文本编辑区域]      │                                      │
│                      │                                      │
│                      │                                      │
│                      │                                      │
│                      │                                      │
│                      │                                      │
├──────────────────────┴──────────────────────────────────────┤
│  💾 保存到本地  📤 上传到服务器  🗑️ 删除  👁️ 预览  🔄 重置  │
└─────────────────────────────────────────────────────────────┘
```

</div>

---

## 🔧 高级功能

### Git式版本控制

本工具实现了类似 Git 的版本控制系统：

- **本地缓存**: 所有修改先保存到本地
- **服务器版本**: 远程服务器上的正式版本
- **同步状态**: 实时显示本地与服务器差异
- **冲突处理**: 上传前检查服务器是否有更新

### 自动备份

```python
# 备份文件命名规则
xuanjian_backup_YYYYMMDD_HHMMSS/
├── data.json              # 文章数据
├── server_data.json       # 服务器数据
└── backup_info.txt        # 备份信息
```

### 连接配置管理

支持保存多个服务器配置：
- 本地配置文件存储（JSON格式）
- 连接历史自动记录
- 快速加载历史连接

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 开发环境搭建

```bash
# 克隆仓库
git clone https://github.com/morzane123/xuanjian-website-tool.git

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或
venv\Scripts\activate     # Windows

# 安装开发依赖
pip install -r requirements-dev.txt
```

### 代码规范

- 遵循 PEP 8 编码规范
- 使用有意义的变量名和函数名
- 添加必要的注释说明
- 保持代码整洁和可读性

---

## 📄 开源协议

本项目采用 **Creative Commons Attribution-ShareAlike 4.0 International License** 协议开源。

<div align="center">

<a rel="license" href="http://creativecommons.org/licenses/by-sa/4.0/">
<img alt="Creative Commons License" style="border-width:0" src="https://i.creativecommons.org/l/by-sa/4.0/88x31.png" />
</a>

<br />

本作品采用<a rel="license" href="http://creativecommons.org/licenses/by-sa/4.0/">知识共享署名-相同方式共享 4.0 国际许可协议</a>进行许可。

### 协议要点

- **署名**: 必须给出适当的署名，提供指向本许可协议的链接，同时标明是否做了修改
- **相同方式共享**: 如果您再混合、转换或基于本作品进行创作，必须基于与原先许可协议相同的许可协议分发您的贡献

详细协议内容请查看 [LICENSE](LICENSE) 文件。

</div>

---

## 👥 贡献者

<div align="center">

| 开发者 | 贡献 |
|--------|------|
| **faqiu234** | 核心功能开发 |
| **Morzane123** | 界面优化、功能完善 |

</div>

---

## 📞 联系方式

<div align="center">

| 项目 | 链接 |
|------|------|
| **Gitee 仓库** | [https://gitee.com/morzane123/xuanjian-website-tool](https://gitee.com/morzane123/xuanjian-website-tool) |
| **GitHub 仓库** | [https://github.com/morzane123/xuanjian-website-tool](https://github.com/morzane123/xuanjian-website-tool) |
| **问题反馈** | [Issues](https://gitee.com/morzane123/xuanjian-website-tool/issues) |
| **开发团队** | 北域工作室 |

</div>

---

## 🙏 致谢

- **CustomTkinter** - 提供美观的UI组件
- **Paramiko** - 提供稳定的SSH/SFTP支持
- **玄剑公会** - 提供测试环境和需求支持

---

<div align="center">

### ⭐ 喜欢这个项目？给个 Star 支持一下吧！

[![Star History Chart](https://api.star-history.com/svg?repos=morzane123/xuanjian-website-tool&type=Date)](https://star-history.com/#morzane123/xuanjian-website-tool&Date)

**Made with ❤️ by 玄剑公会技术部**

</div>

---

## 📋 更新日志

### v4.0 (2024)
- ✅ 全新界面设计，采用 CustomTkinter
- ✅ 增加 Git 式版本控制系统
- ✅ 文件管理器增加导航历史功能
- ✅ 优化文章编辑体验
- ✅ 增加网站分析功能
- ✅ 改进连接管理界面
- ✅ 增加快速操作面板

### v3.0 (2023)
- 基础功能实现
- SSH/SFTP 连接支持
- 文章编辑和发布
- 文件管理功能

---

<div align="center">

**⚔️ 玄剑公会 - 北域工作室**

**Copyright © 2024 All Rights Reserved**

</div>
