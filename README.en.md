# Xuanjian Guild Remote Website Maintenance Tool v3.0

## 📋 Project Overview
The Xuanjian Guild Remote Website Maintenance Tool is a professional website content management and deployment tool, specifically designed for the Xuanjian Guild official website. This tool connects to remote servers via SSH/SFTP protocols, providing visual article editing, file management, website synchronization, and deployment functions.

## ✨ Core Features
### 🔌 Remote Connection Management
- Support for SSH/SFTP protocols to connect to remote servers
- Connection configuration saving and history tracking
- Automatic website structure detection
- Real-time connection status monitoring

### 📝 Intelligent Article Editor
- Visual article editing interface (Decisions/Weekly Reports)
- Real-time word count and format validation
- Tag management and image preview
- Local caching and auto-save functionality

### 🔄 Intelligent Synchronization System
- Bidirectional synchronization (Local ↔ Server)
- Incremental updates, only transferring changed files
- Automatic conflict detection and resolution
- Real-time synchronization status display

### 🚀 One-Click Deployment
- Full site backup and restore
- Batch file upload/download
- Git integration (extensible)
- Deployment history tracking

### 📊 Website Analysis Tools
- Website structure visualization
- File statistics and size analysis
- Content quality checking
- Performance monitoring

### 🛠️ Technology Stack
- Frontend Interface: CustomTkinter (Modern UI Framework)
- Remote Connection: Paramiko (SSH/SFTP Client)
- Data Formats: JSON, TXT
- Local Cache: Temporary file system
- Development Language: Python 3.7+
- Cross-platform: Windows, macOS, Linux

### 📦 Installation Guide
#### System Requirements
- Python 3.7 or higher
- At least 2GB available memory
- 100MB available disk space
- Network connection (for remote access)

#### Installation Steps
1. Clone or download the project

```bash
git clone https://github.com/xuanjian-guild/website-manager.git
cd website-manager
```

2. Install dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install customtkinter paramiko
```

3. Run the program

```bash
python main.py
```

4. Optional: Create desktop shortcut

- **Windows**: Right-click program → Send to → Desktop (create shortcut)
- **macOS**: Drag program to Dock
- **Linux**: Create .desktop file

#### Quick Start (Windows Users)
For Windows users, we provide a pre-compiled executable:

- Download "Xuanjian Guild Website Maintenance Tool.exe"
- Double-click to run
- No Python environment installation required

### 🚀 Usage Guide
#### First-time Use Process
1. Connect to server

```
Server Connection → Enter connection info → Test connection → Connection successful
```

2. Scan website structure

```
Auto scan → Display website structure → Detect config files → Load data
```

3. Start editing

```
Select article type → Edit article → Save locally → Upload to server
```

#### Detailed Feature Instructions
##### 1. Server Connection Management
- **Host Address**: Server IP or domain name
- **Port**: SSH port (default 22)
- **Username**: Server login username
- **Password**: Server login password
- **Remote Path**: Website root directory (e.g., /var/www/html)

##### 2. Article Editing
- **Article Type**: Guild Decision / Xuanjian Weekly Report
- **Title**: Required, supports Chinese characters
- **Publish Date**: YYYY-MM-DD format
- **Publisher**: Default "Xuanjian Guild Senior Management Group"
- **Tags**: Comma-separated, for categorization and search
- **Images**: Comma-separated image filenames
- **Content**: Article body, supports multi-line text

##### 3. File Management
- **Local Cache**: Automatically created temporary workspace
- **Remote Sync**: Bidirectional file synchronization
- **Batch Operations**: Multi-file upload/download
- **Conflict Resolution**: Manual version selection

##### 4. Deployment Features
- **One-Click Deployment**: Full site update to server
- **Incremental Update**: Only update modified files
- **Backup & Restore**: Complete website backup and restore
- **Version Management**: Deployment history tracking

### ⚙️ Configuration Files
#### Connection Configuration File Example
```json
{
  "host": "example.com",
  "port": 22,
  "username": "admin",
  "password": "encrypted_password",
  "remote_path": "/var/www/xuanjian",
  "last_connected": "2024-01-20T10:30:00"
}
```

#### Website Configuration File (posts.json)
```json
{
  "decisions": [
    {
      "id": 1,
      "title": "[Pinned] Xuanjian Guild Recent Tasks",
      "date": "2025-11-16",
      "publisher": "Xuanjian Guild Senior Management Group",
      "contentFile": "data/decisions/20251116_recent_tasks.txt",
      "images": [],
      "tags": ["Important", "Tasks"]
    }
  ],
  "weekly": []
}
```

### 🔧 Advanced Configuration
#### Custom Themes
The program supports dark/light theme switching:

- Click the theme button in the lower left corner
- Select "System", "Dark", or "Light"
- Set auto-save

#### Shortcut Keys
- **Ctrl+S**: Save current article
- **Ctrl+U**: Upload to server
- **Ctrl+N**: New article
- **Ctrl+F**: Search articles
- **F5**: Refresh data
- **Esc**: Back/Cancel

#### Network Proxy Settings
If you need to connect through a proxy:

```python
# Configure proxy in settings
proxy_host = "proxy.example.com"
proxy_port = 8080
```

### 📈 Performance Optimization
#### Network Optimization
- Enable compressed transfer
- Use persistent connections
- Batch operations to reduce requests
- Local cache to reduce network overhead

#### Memory Optimization
- Paginated loading for large file lists
- Timely release of unused resources
- Enable memory monitoring

#### Disk Optimization
- Regular cleanup of temporary files
- Use incremental backups
- Compress transfer data

### 🔒 Security Guidelines
#### Connection Security
- Use SSH key authentication (recommended)
- Regular password changes
- Restrict login IPs
- Enable two-factor authentication

#### Data Security
- Local cache encryption
- Encrypted storage of configuration files
- Operation logging
- Regular backup of important data

#### Permission Management
- Use principle of least privilege
- Separate development and operations accounts
- Regular permission audits
- Timely revocation of unnecessary permissions

### 🤝 Collaboration Guide
#### Multi-user Collaboration Workflow
```
Development Environment → Local Testing → Code Review → Deployment Testing → Production Environment
```

#### Version Control
- Use Git to manage configuration changes
- Submit clear commit messages
- Code review process
- Branch management strategy

#### Conflict Resolution
- Prioritize automatic merging
- Manual resolution for complex conflicts
- Preserve both modification histories
- Test merge results

### 📚 API Reference
#### Internal APIs
```python
# Connection Management
connect(host, port, username, password)
disconnect()
test_connection()

# File Operations
sync_from_server()
upload_file(local_path, remote_path)
download_file(remote_path, local_path)

# Content Management
create_article(data)
update_article(id, data)
delete_article(id)
list_articles(type)
```

#### Webhook Support
The program supports Webhook notifications:

- Deployment completion notification
- Error alerts
- Status updates

### 🧪 Testing Guide
#### Unit Testing
```bash
python -m pytest tests/unit/
```

#### Integration Testing
```bash
python -m pytest tests/integration/
```

#### End-to-End Testing
```bash
python tests/e2e/test_full_workflow.py
```

### 📞 Technical Support
#### Getting Help
- **View Documentation**: Read this README and manual
- **Community Support**: Visit Xuanjian Guild Technical Forum
- **Issue Reporting**: Submit GitHub Issue
- **Emergency Support**: Contact technical lead

#### Contact Information
- **Technical Leads**: faqiu234, Morzane123
- **Issue Reporting**: issues@xuanjian-guild.org

### 📄 License
This project is open source under the MIT License:

- Allows commercial use
- Allows modification and distribution
- Allows private use
- Copyright notice must be retained

### 🔮 Future Plans
#### Short-term Goals
- Integrate Git version control
- Add real-time collaboration features
- Support multi-language interface
- Enhanced data analysis features

#### Long-term Goals
- Cloud synchronization service
- AI-assisted content generation
- Mobile application
- Plugin ecosystem

### 🙏 Contribution Guidelines
We welcome all forms of contributions:

- Report bugs
- Submit feature requests
- Improve documentation
- Submit code
- Translation and localization

#### Development Process
1. Fork the project
2. Create feature branch
3. Submit changes
4. Push to branch
5. Create Pull Request

### 🌟 Acknowledgments
Thanks to the following contributors:

- **Development Team**: faqiu234, Morzane123
- **Testing Team**: Xuanjian Guild Testing Group
- **Design Team**: Beiyu Studio
- **Community Contributors**: All users who participated in improvements

*Last Updated: January 20, 2024*  
*Version: 3.0.0*

© 2024 Xuanjian Guild. All rights reserved.