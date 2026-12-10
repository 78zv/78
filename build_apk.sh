#!/usr/bin/env bash
# 一键编译 Badiss Pot APK（Linux / WSL / macOS）
set -e
echo "[1/3] 安装依赖…"
pip3 install --user --upgrade buildozer cython==0.29.34 || true
sudo apt-get update || true
sudo apt-get install -y git zip unzip openjdk-17-jdk autoconf libtool pkg-config \
  zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo6 cmake libffi-dev libssl-dev || true
echo "[2/3] 开始编译（首次约 15~25 分钟，遇 Accept 请输 y）…"
buildozer -v android debug
echo "[3/3] 完成！安装包在 bin/BadissPot-1.0-debug.apk"
ls -lh bin/*.apk || true
