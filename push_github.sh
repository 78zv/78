#!/usr/bin/env bash
# 一键推送到你的 GitHub 仓库
# 用法：bash push_github.sh 你的用户名 仓库名
set -e
USER=${1:?请传入 GitHub 用户名}
REPO=${2:-badisspot}
cd "$(dirname "$0")/.."
git init
git add -A
git commit -m "Badiss Pot 启动器初始提交" || true
git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/$USER/$REPO.git"
git push -u origin main
echo "已推送。到仓库 Actions 标签等待自动编译，Artifacts 里下载 APK。"
