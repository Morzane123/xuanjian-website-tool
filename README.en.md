<div align="center">

# ⚔️ Xuanjian Guild Website Maintenance Tool

**Xuanjian Guild Website Maintenance Tool v4.0**

A powerful and beautifully designed remote website maintenance and management tool

[![Version](https://img.shields.io/badge/version-4.0-blue.svg)](https://github.com/morzane123/xuanjian-website-tool)
[![Python](https://img.shields.io/badge/python-3.7%2B-green.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-CC--BY--SA--4.0-orange.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)]()

</div>

---

## 📖 Project Overview

The Xuanjian Guild Website Maintenance Tool is a desktop application specifically designed for guild website management. It provides an intuitive graphical interface that allows non-technical users to easily manage website content on remote servers, including article editing, file management, data synchronization, and other functions.

### ✨ Core Features

- 🚀 **Stable Connection** - Secure connection based on SSH/SFTP
- 📝 **Article Management** - Supports guild decision and weekly report editing
- 📁 **File Management** - Explorer-like operation experience
- 🔄 **Version Control** - Git-style local/server version management
- 📊 **Website Analytics** - Real-time statistics and analysis functions
- 💾 **One-click Backup** - Quickly backup important data
- 🎨 **Modern Interface** - Beautiful CustomTkinter interface
- ⚡ **Quick Operations** - Sidebar quick access to frequently used functions

---

## 🎯 Feature Highlights

### 1. Server Connection Management
<div align="center">

| Feature | Description |
|------|------|
| 🔌 **Quick Connect** | Supports saving connection configurations, one-click connection |
| 📂 **Path Management** | Automatically records website root directory |
| 🔄 **Connection Test** | Test server reachability before connecting |
| 📜 **History Records** | Automatically saves the 10 most recent connection records |

</div>

### 2. Article Editor
<div align="center">

| Feature | Description |
|------|------|
| 📝 **Dual-mode Editing** | Supports Guild Decision and Xuanjian Weekly Report |
| 🔄 **Version Control** | Local cache vs server version |
| 📤 **One-click Upload** | Automatically sync to server |
| 👁️ **Real-time Preview** | What-you-see-is-what-you-get preview function |
| 📊 **Word Count** | Real-time display of characters and word count |
| 🗑️ **Article Management** | Create, edit, delete, export |

</div>

### 3. File Manager
<div align="center">

| Feature | Description |
|------|------|
| 🗂️ **Tree View** | Clear file hierarchy display |
| ⬅️➡️ **Navigation History** | Explorer-like forward/backward navigation |
| 📁 **Directory Operations** | Create, delete, rename folders |
| 📤 **File Transfer** | Upload, download, delete files |
| 🔍 **Structure Detection** | Automatically scan website directory structure |
| 📋 **Path Copy** | Quickly copy file paths |

</div>

### 4. Website Analytics
<div align="center">

| Feature | Description |
|------|------|
| 📈 **Data Statistics** | Article count, type distribution |
| 📰 **Recent Articles** | Display the latest published articles |
| 📅 **Timeline** | Article list sorted by date |
| 📊 **Visualization** | Beautiful data card display |

</div>

---

## 🛠️ Technology Stack

<div align="center">

| Technology | Purpose |
|------|------|
| ![Python](https://img.shields.io/badge/Python-3.7%2B-blue) | Core programming language |
| ![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.0%2B-green) | Modern UI framework |
| ![Paramiko](https://img.shields.io/badge/Paramiko-3.0%2B-orange) | SSH/SFTP client |
| ![Tkinter](https://img.shields.io/badge/Tkinter-Python%20Built-in-yellow) | GUI basic framework |

</div>

---

## 📦 Installation Instructions

### System Requirements

- **Operating System**: Windows 10/11, Linux, macOS
- **Python Version**: 3.7 or higher
- **Network**: Server requiring SSH access

### Quick Install

1. **Clone Repository**
```bash
git clone https://github.com/morzane123/xuanjian-website-tool.git
cd xuanjian-website-tool
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Run Program**
```bash
python xjwebtool.py
```

### Dependency Packages

```
customtkinter>=5.0.0
paramiko>=3.0.0
```

---

## 🚀 Usage Guide

### Quick Start

1. **Launch Program**
   - Double-click to run `xjwebtool.py` or execute `python xjwebtool.py` in terminal

2. **Connect to Server**
   - Click "🔌 Server Connection" in sidebar
   - Fill in server information (host, port, username, password)
   - Click "🚀 Connect to Server"

3. **Manage Articles**
   - After successful connection, click "📝 Article Editor"
   - Select article type (Guild Decision/Xuanjian Weekly Report)
   - Edit article content and upload to server

4. **File Management**
   - Click "📁 File Manager" to browse server files
   - Supports upload, download, delete, rename and other operations

### Detailed Tutorial

#### Article Editing Process

```
1. Connect to Server → 2. Select Article Type → 3. Create/Select Article
   ↓
4. Edit Content → 5. Save to Local → 6. Upload to Server
   ↓
7. Preview Confirmation → 8. Complete Publishing
```

#### File Management Tips

- **Navigation**: Use forward/backward buttons to quickly switch directories
- **Upload**: Supports dragging files to window (to be implemented)
- **Batch Operations**: Hold Ctrl to select multiple files
- **Shortcuts**: F5 to refresh, Delete to delete selected items

---

## 📸 Interface Preview

### Main Interface
```
┌─────────────────────────────────────────────────────────────┐
│  ⚔️ Xuanjian Guild - Website Maintenance Tool v4.0        │
├──────────────┬──────────────────────────────────────────────┤
│              │                                              │
│  ❌ Not Connected                                          │
│              │   Welcome to Xuanjian Guild Website         │
│  🏠 Welcome  │   Maintenance Tool                          │
│  🔌 Server   │                                              │
│    Connection│   ✅ Stable SSH/SFTP Connection              │
│  📝 Article  │   ✅ Article Editing and Content Management  │
│    Editor    │   ✅ Git-style Version Control              │
│  📁 File     │   ✅ File Management and Synchronization    │
│    Manager   │   ✅ Website Structure Detection            │
│  📊 Website  │   ✅ Real-time Synchronization and Upload   │
│    Analytics │   ✅ Website Analytics and Statistics       │
│  🔧 System   │   ✅ One-click Backup and Restore           │
│    Settings  │                                              │
│              │                    🚀 Quick Start           │
│  Quick       │                                              │
│  Operations  │                                              │
│  🔄 Sync     │                                              │
│  📤 Upload   │                                              │
│  💾 Backup   │                                              │
│              │                                              │
│  Ready       │                                              │
└──────────────┴──────────────────────────────────────────────┘
```

### Article Editor
<div align="center">

```
┌─────────────────────────────────────────────────────────────┐
│  📝 Article Editor                          [Local Cache]  │
├─────────────────────────────────────────────────────────────┤
│  🟢 Synced                                   🔄 Pull from Server│
├──────────────────────┬──────────────────────────────────────┤
│  Article Type:       │  Article Information                 │
│  ⚪ Guild Decision   │                                      │
│  ⚪ Xuanjian Weekly  │  Title: _________________________   │
│                      │  Date: _________________________    │
│  Select Article:     │  Publisher: _____________________   │
│  [Dropdown]          │  Tags: _________________________    │
│  [📝 New]            │  Images: _________________________  │
│                      │  Article ID: 0                       │
│                      │  Word Count: 0 characters            │
│                      │  Version Status: Synced              │
│                      │                                      │
│                      │                                      │
│  Article Content     │                                      │
│  [Text Edit Area]    │                                      │
│                      │                                      │
│                      │                                      │
│                      │                                      │
│                      │                                      │
│                      │                                      │
├──────────────────────┴──────────────────────────────────────┤
│  💾 Save to Local  📤 Upload to Server  🗑️ Delete  👁️ Preview  🔄 Reset  │
└─────────────────────────────────────────────────────────────┘
```

</div>

---

## 🔧 Advanced Features

### Git-style Version Control

This tool implements a version control system similar to Git:

- **Local Cache**: All modifications are first saved locally
- **Server Version**: The official version on the remote server
- **Sync Status**: Real-time display of differences between local and server
- **Conflict Handling**: Check for server updates before uploading

### Automatic Backup

```python
# Backup file naming convention
xuanjian_backup_YYYYMMDD_HHMMSS/
├── data.json              # Article data
├── server_data.json       # Server data
└── backup_info.txt        # Backup information
```

### Connection Configuration Management

Supports saving multiple server configurations:
- Local configuration file storage (JSON format)
- Automatic connection history recording
- Quick loading of historical connections

---

## 🤝 Contribution Guide

Welcome to submit Issues and Pull Requests!

### Development Environment Setup

```bash
# Clone repository
git clone https://github.com/morzane123/xuanjian-website-tool.git

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows

# Install development dependencies
pip install -r requirements-dev.txt
```

### Code Standards

- Follow PEP 8 coding standards
- Use meaningful variable and function names
- Add necessary comments and explanations
- Keep code clean and readable

---

## 📄 Open Source License

This project is open source under the **Creative Commons Attribution-ShareAlike 4.0 International License**.

<div align="center">

<a rel="license" href="http://creativecommons.org/licenses/by-sa/4.0/">
<img alt="Creative Commons License" style="border-width:0" src="https://i.creativecommons.org/l/by-sa/4.0/88x31.png" />
</a>

<br />

This work is licensed under a <a rel="license" href="http://creativecommons.org/licenses/by-sa/4.0/">Creative Commons Attribution-ShareAlike 4.0 International License</a>.

### License Key Points

- **Attribution**: You must give appropriate credit, provide a link to the license, and indicate if changes were made
- **ShareAlike**: If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original

For detailed license content, please see the [LICENSE](LICENSE) file.

</div>

---

## 👥 Contributors

<div align="center">

| Developer | Contribution |
|--------|------|
| **faqiu234** | Core feature development |
| **Morzane123** | UI optimization, feature improvement |

</div>

---

## 📞 Contact Information

<div align="center">

| Item | Link |
|------|------|
| **Gitee Repository** | [https://gitee.com/morzane123/xuanjian-website-tool](https://gitee.com/morzane123/xuanjian-website-tool) |
| **GitHub Repository** | [https://github.com/morzane123/xuanjian-website-tool](https://github.com/morzane123/xuanjian-website-tool) |
| **Issue Feedback** | [Issues](https://gitee.com/morzane123/xuanjian-website-tool/issues) |
| **Development Team** | Beiyu Studio |

</div>

---

## 🙏 Acknowledgments

- **CustomTkinter** - Provides beautiful UI components
- **Paramiko** - Provides stable SSH/SFTP support
- **Xuanjian Guild** - Provides testing environment and requirement support

---

<div align="center">

### ⭐ Like this project? Give it a Star for support!

[![Star History Chart](https://api.star-history.com/svg?repos=morzane123/xuanjian-website-tool&type=Date)](https://star-history.com/#morzane123/xuanjian-website-tool&Date)

**Made with ❤️ by Xuanjian Guild Technical Department**

</div>

---

## 📋 Changelog

### v4.0 (2024)
- ✅ Brand new interface design using CustomTkinter
- ✅ Added Git-style version control system
- ✅ File manager added navigation history feature
- ✅ Optimized article editing experience
- ✅ Added website analytics features
- ✅ Improved connection management interface
- ✅ Added quick operation panel

### v3.0 (2023)
- Basic function implementation
- SSH/SFTP connection support
- Article editing and publishing
- File management functions

---

<div align="center">

**⚔️ Xuanjian Guild - Beiyu Studio**

**Copyright © 2024 All Rights Reserved**

</div>
