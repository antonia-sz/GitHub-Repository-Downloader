#!/usr/bin/env python3
"""
GitHub Repository Downloader
下载GitHub公开仓库的完整代码到本地
"""

import os
import re
import sys
import zipfile
import argparse
from io import BytesIO

try:
    import requests
except ImportError:
    print("错误: 请先安装 requests 库")
    print("运行: pip install requests")
    sys.exit(1)


def parse_github_url(url: str) -> tuple:
    """
    解析GitHub URL，提取owner和repo名称
    
    支持格式:
    - https://github.com/owner/repo
    - https://github.com/owner/repo.git
    - https://github.com/owner/repo/tree/branch
    - git@github.com:owner/repo.git
    """
    patterns = [
        r'github\.com/([^/]+)/([^/\.]+)',  # HTTPS格式
        r'github\.com:([^/]+)/([^/\.]+)',   # SSH格式
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            owner = match.group(1)
            repo = match.group(2).replace('.git', '')
            return owner, repo
    
    return None, None


def check_repo_exists(owner: str, repo: str) -> bool:
    """检查仓库是否存在且可访问"""
    api_url = f"https://api.github.com/repos/{owner}/{repo}"
    try:
        response = requests.get(api_url, timeout=10)
        # 200 = 存在, 403 = API限流（可能存在，跳过检查）
        return response.status_code in [200, 403]
    except requests.RequestException:
        # 网络问题时也跳过检查，让下载阶段处理
        return True


def get_default_branch(owner: str, repo: str) -> str:
    """获取仓库的默认分支"""
    api_url = f"https://api.github.com/repos/{owner}/{repo}"
    try:
        response = requests.get(api_url, timeout=10)
        if response.status_code == 200:
            return response.json().get('default_branch', 'main')
    except requests.RequestException:
        pass
    # API限流时，尝试检测常见分支名
    for branch in ['main', 'master']:
        zip_url = f"https://github.com/{owner}/{repo}/archive/refs/heads/{branch}.zip"
        try:
            resp = requests.head(zip_url, timeout=10, allow_redirects=True)
            if resp.status_code == 200:
                return branch
        except requests.RequestException:
            pass
    return 'main'


def download_repo(owner: str, repo: str, branch: str = None, output_dir: str = None) -> str:
    """
    下载GitHub仓库
    
    Args:
        owner: 仓库所有者
        repo: 仓库名称
        branch: 分支名称（可选，默认使用仓库默认分支）
        output_dir: 输出目录（可选，默认当前目录）
    
    Returns:
        下载后的目录路径
    """
    if branch is None:
        branch = get_default_branch(owner, repo)
        print(f"使用默认分支: {branch}")
    
    zip_url = f"https://github.com/{owner}/{repo}/archive/refs/heads/{branch}.zip"
    
    print(f"正在下载: {zip_url}")
    
    # 支持重试，应对网络不稳定
    max_retries = 3
    response = None
    for attempt in range(max_retries):
        try:
            response = requests.get(zip_url, stream=True, timeout=120)
            response.raise_for_status()
            break
        except requests.RequestException as e:
            if attempt < max_retries - 1:
                print(f"\n下载失败，正在重试 ({attempt + 2}/{max_retries})...")
            else:
                raise Exception(f"下载失败（已重试{max_retries}次）: {e}")
    
    total_size = int(response.headers.get('content-length', 0))
    downloaded = 0
    content = BytesIO()
    
    for chunk in response.iter_content(chunk_size=8192):
        if chunk:
            content.write(chunk)
            downloaded += len(chunk)
            if total_size > 0:
                percent = (downloaded / total_size) * 100
                print(f"\r下载进度: {percent:.1f}% ({downloaded}/{total_size} bytes)", end='')
    
    print()  # 换行
    
    if output_dir is None:
        output_dir = os.getcwd()
    
    os.makedirs(output_dir, exist_ok=True)
    
    print("正在解压文件...")
    content.seek(0)
    
    with zipfile.ZipFile(content) as zip_ref:
        zip_ref.extractall(output_dir)
        extracted_folder = zip_ref.namelist()[0].split('/')[0]
    
    final_path = os.path.join(output_dir, extracted_folder)
    
    file_count = sum(len(files) for _, _, files in os.walk(final_path))
    print(f"下载完成！共 {file_count} 个文件")
    print(f"保存路径: {final_path}")
    
    return final_path


def main():
    parser = argparse.ArgumentParser(
        description='GitHub Repository Downloader - 下载GitHub公开仓库到本地',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python github_downloader.py https://github.com/owner/repo
  python github_downloader.py https://github.com/owner/repo -b dev
  python github_downloader.py https://github.com/owner/repo -o ./downloads
        '''
    )
    
    parser.add_argument('url', nargs='?', default=None, help='GitHub仓库URL')
    parser.add_argument('-b', '--branch', help='指定分支（默认使用仓库默认分支）')
    parser.add_argument('-o', '--output', help='输出目录（默认当前目录）')
    
    args = parser.parse_args()
    
    # 如果没有提供URL，交互式询问
    if args.url is None:
        print("=" * 50)
        print("GitHub Repository Downloader")
        print("=" * 50)
        args.url = input("请输入GitHub仓库URL: ").strip()
        if not args.url:
            print("错误: URL不能为空")
            sys.exit(1)
        
        # 询问是否指定分支
        branch_input = input("请输入分支名称（直接回车使用默认分支）: ").strip()
        if branch_input:
            args.branch = branch_input
        
        # 询问输出目录
        output_input = input("请输入输出目录（直接回车使用当前目录）: ").strip()
        if output_input:
            args.output = output_input
    
    owner, repo = parse_github_url(args.url)
    
    if not owner or not repo:
        print(f"错误: 无法解析URL '{args.url}'")
        print("支持的格式: https://github.com/owner/repo")
        sys.exit(1)
    
    print(f"仓库: {owner}/{repo}")
    
    print("正在检查仓库...")
    if not check_repo_exists(owner, repo):
        print(f"错误: 仓库 '{owner}/{repo}' 不存在或无法访问")
        print("请确认:")
        print("  1. URL是否正确")
        print("  2. 仓库是否为公开仓库")
        print("  3. 网络连接是否正常")
        sys.exit(1)
    
    try:
        download_repo(owner, repo, args.branch, args.output)
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
