# Badiss Pot · 我的世界基岩版启动器

横屏 + 全屏 + 黑科技外观（霓虹青 / 品红 + 扫描线）的安卓基岩版启动器，纯 Python（Kivy）开发。

## 功能
- 简洁主页：开始游戏 / 模组 / 皮肤披风 / 账号 / 设置
- 模组资源：内置 CurseForge 搜索下载，下载完自动导入基岩版目录
- 皮肤披风：导入自己的图片作为皮肤或披风
- 微软账号：官方 OAuth 设备流绑定，不保存密码
- 自定义桌面：导入任意图片作为启动器壁纸
- 快速启动：直接拉起正版基岩版，一键加速
- 提供官方下载入口，也可导入你自行下载的国际版基岩版 APK

## 目录结构
```
main.py                    # 主程序（UI）
badissutils.py             # 功能模块（登录/模组/皮肤/APK/壁纸）
buildozer.spec             # 安卓打包配置（已锁横屏全屏）
.github/workflows/build.yml# GitHub 自动编译配置
website/index.html         # 官网首页
data/bg.png                # 默认壁纸
scripts/build_apk.sh       # 一键编译
scripts/push_github.sh     # 一键推送 GitHub
```

## 使用前置
1. 自备正版基岩版：Google Play 购买 `com.mojang.minecraftpe`（本启动器不含也不破解游戏本体）。
2. CurseForge 下载需自行申请 API Key：https://support.curseforge.com ，填到 `badissutils.py` 顶部 `CURSEFORGE_API_KEY`。

## 编译 APK（两种方式）

### 方式 A：GitHub Actions 云端编译（无需电脑，推荐）
1. 用手机浏览器在 GitHub 建仓库，把这些文件全部上传（含 `.github/workflows/build.yml`）。
2. 点仓库 **Actions** 标签，等待任务变绿勾（首次约 15~25 分钟）。
3. 点进任务 → 底部 **Artifacts** → 下载解压即得 `.apk`。

### 方式 B：本地编译（Linux / WSL / macOS）
```bash
bash scripts/build_apk.sh
# 产物：bin/BadissPot-1.0-debug.apk
```

## 发布
- 推到 GitHub：`bash scripts/push_github.sh 你的用户名 badisspot`
- 官网：把 `website/` 挂到 GitHub Pages；APK 传到仓库 Releases。

## 声明
本启动器不含也不破解《我的世界》本体，只拉起你合法拥有的国际版基岩版。
微软账号走官方 OAuth，不存储密码。开源协议：GPLv3。
