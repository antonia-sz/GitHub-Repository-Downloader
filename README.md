# GitHub Repository Downloader

[中文](#中文说明) | [English](#english)

---

## 中文说明

一个简单的命令行工具，用于下载 GitHub 公开仓库的完整代码到本地。

### 功能特点

- 支持多种 GitHub URL 格式（HTTPS、SSH、带分支路径等）
- 自动检测仓库默认分支
- 显示下载进度
- 支持指定分支和输出目录
- 网络不稳定时自动重试
- 支持命令行参数和交互式两种模式

### 安装

1. 确保已安装 Python 3.6+
2. 安装依赖：

```bash
pip install requests
```

### 使用方法

#### 命令行模式

```bash
# 基本用法
python github_downloader.py https://github.com/owner/repo

# 指定分支
python github_downloader.py https://github.com/owner/repo -b dev

# 指定输出目录
python github_downloader.py https://github.com/owner/repo -o ./downloads

# 同时指定分支和输出目录
python github_downloader.py https://github.com/owner/repo -b main -o ./downloads
```

#### 交互式模式

直接运行脚本，按提示输入：

```bash
python github_downloader.py
```

### 支持的 URL 格式

- `https://github.com/owner/repo`
- `https://github.com/owner/repo.git`
- `https://github.com/owner/repo/tree/branch`
- `git@github.com:owner/repo.git`

### 参数说明

| 参数 | 说明 |
|------|------|
| `url` | GitHub 仓库 URL |
| `-b, --branch` | 指定分支（默认使用仓库默认分支） |
| `-o, --output` | 输出目录（默认当前目录） |

---

## English

A simple command-line tool to download complete GitHub public repositories to your local machine.

### Features

- Supports multiple GitHub URL formats (HTTPS, SSH, with branch path, etc.)
- Automatically detects the default branch
- Displays download progress
- Supports specifying branch and output directory
- Auto-retry on network instability
- Supports both command-line arguments and interactive modes

### Installation

1. Make sure Python 3.6+ is installed
2. Install dependencies:

```bash
pip install requests
```

### Usage

#### Command-line Mode

```bash
# Basic usage
python github_downloader.py https://github.com/owner/repo

# Specify branch
python github_downloader.py https://github.com/owner/repo -b dev

# Specify output directory
python github_downloader.py https://github.com/owner/repo -o ./downloads

# Specify both branch and output directory
python github_downloader.py https://github.com/owner/repo -b main -o ./downloads
```

#### Interactive Mode

Run the script directly and follow the prompts:

```bash
python github_downloader.py
```

### Supported URL Formats

- `https://github.com/owner/repo`
- `https://github.com/owner/repo.git`
- `https://github.com/owner/repo/tree/branch`
- `git@github.com:owner/repo.git`

### Arguments

| Argument | Description |
|----------|-------------|
| `url` | GitHub repository URL |
| `-b, --branch` | Specify branch (defaults to repository's default branch) |
| `-o, --output` | Output directory (defaults to current directory) |

---

## License

MIT License
