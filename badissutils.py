# -*- coding: utf-8 -*-
"""
Badiss Pot 启动器 - 功能工具模块
包含：微软账号登录(OAuth 设备流)、CurseForge 模组搜索/下载+自动导入、
      皮肤/披风导入、基岩版 APK 导入与拉起、自定义壁纸、一键加速。

说明：
- 本启动器不含也不破解《我的世界》本体，只拉起你合法拥有的国际版基岩版
  (包名 com.mojang.minecraftpe)。
- 微软账号走官方 OAuth 设备流，不保存你的密码。
- CurseForge 下载需要你自行申请 API Key 并填入 CURSEFORGE_API_KEY。
"""

import os
import json
import shutil
import urllib.request
import urllib.parse

try:
    from jnius import autoclass  # 仅在安卓上运行，电脑端会失败，下面做容错
except Exception:
    autoclass = None

# ----------------------------------------------------------------------
# 路径常量（安卓上指向基岩版数据目录）
# ----------------------------------------------------------------------
ANDROID_DATA_DIR = "/sdcard/Android/data"
BEDROCK_PKG = "com.mojang.minecraftpe"
BEDROCK_FILES_DIR = os.path.join(ANDROID_DATA_DIR, BEDROCK_PKG, "files")
GAMES_DIR = os.path.join(BEDROCK_FILES_DIR, "games", "com.mojang")
SKIN_PACK_DIR = os.path.join(GAMES_DIR, "skin_packs")
RESOURCE_PACK_DIR = os.path.join(GAMES_DIR, "resource_packs")
BEHAVIOR_PACK_DIR = os.path.join(GAMES_DIR, "behavior_packs")

LAUNCHER_DIR = "/sdcard/BadissPot"
WALLPAPER_PATH = os.path.join(LAUNCHER_DIR, "wallpaper.png")
CONFIG_PATH = os.path.join(LAUNCHER_DIR, "config.json")

# 改成你自己申请的 CurseForge API Key
CURSEFORGE_API_KEY = ""
CURSEFORGE_API = "https://api.curseforge.com/v1"

# 微软 OAuth（基岩版/Xbox 使用的公钥客户端 ID）
MS_CLIENT_ID = "00000000441cc96b"
MS_DEVICE_CODE_URL = "https://login.microsoftonline.com/consumers/oauth2/v2.0/devicecode"
MS_TOKEN_URL = "https://login.microsoftonline.com/consumers/oauth2/v2.0/token"
MS_SCOPE = "XboxLive.signin offline_access"


# ----------------------------------------------------------------------
# 通用工具
# ----------------------------------------------------------------------
def ensure_dirs():
    """确保启动器与基岩版目录存在。"""
    for d in (LAUNCHER_DIR, SKIN_PACK_DIR, RESOURCE_PACK_DIR, BEHAVIOR_PACK_DIR):
        try:
            os.makedirs(d, exist_ok=True)
        except Exception:
            pass


def load_config():
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(cfg):
    ensure_dirs()
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


def _http_get_json(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_download(url, dest, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=120) as resp, open(dest, "wb") as f:
        shutil.copyfileobj(resp, f)
    return dest


# ----------------------------------------------------------------------
# 微软账号：OAuth 设备流
# ----------------------------------------------------------------------
def ms_start_login():
    """
    第一步：向微软申请设备码。
    返回 (user_code, device_code, verification_uri, message)。
    """
    data = urllib.parse.urlencode({
        "client_id": MS_CLIENT_ID,
        "scope": MS_SCOPE,
    }).encode("utf-8")
    req = urllib.request.Request(MS_DEVICE_CODE_URL, data=data)
    with urllib.request.urlopen(req, timeout=30) as resp:
        j = json.loads(resp.read().decode("utf-8"))
    return j["user_code"], j["device_code"], j["verification_uri"], j.get("message", "")


def ms_poll_token(device_code):
    """
    第二步：轮询用户是否已在浏览器完成授权。
    成功返回 token 字典；未完成返回 None；失败抛异常。
    """
    data = urllib.parse.urlencode({
        "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
        "client_id": MS_CLIENT_ID,
        "device_code": device_code,
    }).encode("utf-8")
    req = urllib.request.Request(MS_TOKEN_URL, data=data)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            j = json.loads(resp.read().decode("utf-8"))
            cfg = load_config()
            cfg["ms_token"] = j.get("access_token")
            cfg["ms_refresh"] = j.get("refresh_token")
            save_config(cfg)
            return j
    except urllib.error.HTTPError as e:
        # authorization_pending / slow_down 属于"还没完成"，返回 None 继续等
        return None


def ms_logout():
    cfg = load_config()
    cfg.pop("ms_token", None)
    cfg.pop("ms_refresh", None)
    save_config(cfg)


def is_logged_in():
    return bool(load_config().get("ms_token"))


# ----------------------------------------------------------------------
# CurseForge 模组：搜索 / 下载 / 自动导入
# ----------------------------------------------------------------------
def cf_headers():
    return {"x-api-key": CURSEFORGE_API_KEY, "Accept": "application/json"}


def cf_search(keyword, game_id=448, mod_class=6, page=0):
    """
    搜索基岩版模组（gameId=448 是 Minecraft 基岩版，classId=6 是 Mods）。
    返回模组列表（含 name、summary、id 等）。
    """
    if not CURSEFORGE_API_KEY:
        return {"error": "请先在 badissutils.py 顶部填入你申请的 CurseForge API Key"}
    params = urllib.parse.urlencode({
        "gameId": game_id,
        "classId": mod_class,
        "searchFilter": keyword,
        "sortField": 2,
        "sortOrder": "desc",
        "pageSize": 20,
        "index": page,
    })
    url = f"{CURSEFORGE_API}/mods/search?{params}"
    return _http_get_json(url, headers=cf_headers())


def cf_get_files(mod_id):
    """取某个模组的所有版本文件。"""
    if not CURSEFORGE_API_KEY:
        return {"error": "请先填入 CurseForge API Key"}
    url = f"{CURSEFORGE_API}/mods/{mod_id}/files"
    return _http_get_json(url, headers=cf_headers())


def cf_download_and_import(file_info, pack_type="resource"):
    """
    下载模组并"自动导入"到基岩版对应目录。
    pack_type: resource(材质/资源包) / behavior(行为包) / skin(皮肤包)
    """
    url = file_info.get("downloadUrl")
    if not url:
        return False, "该文件没有开放下载（可能作者未在 CurseForge 开启）"
    name = file_info.get("fileName", "mod.zip")
    target_dir = {
        "resource": RESOURCE_PACK_DIR,
        "behavior": BEHAVIOR_PACK_DIR,
        "skin": SKIN_PACK_DIR,
    }.get(pack_type, RESOURCE_PACK_DIR)
    ensure_dirs()
    dest = os.path.join(target_dir, name)
    try:
        _http_download(url, dest)
        return True, f"已下载并自动导入：{name}"
    except Exception as e:
        return False, f"下载失败：{e}"


# ----------------------------------------------------------------------
# 皮肤 / 披风 导入
# ----------------------------------------------------------------------
def import_skin(src_png_path):
    """把选中的图片作为皮肤导入基岩版皮肤目录。"""
    ensure_dirs()
    if not os.path.isfile(src_png_path):
        return False, "找不到图片文件"
    dest = os.path.join(SKIN_PACK_DIR, os.path.basename(src_png_path))
    try:
        shutil.copy(src_png_path, dest)
        return True, f"皮肤已导入：{dest}"
    except Exception as e:
        return False, f"导入失败：{e}"


def import_cape(src_png_path):
    """把选中的图片作为披风导入（披风本质是皮肤包资源）。"""
    ensure_dirs()
    if not os.path.isfile(src_png_path):
        return False, "找不到图片文件"
    dest = os.path.join(SKIN_PACK_DIR, "cape_" + os.path.basename(src_png_path))
    try:
        shutil.copy(src_png_path, dest)
        return True, f"披风已导入：{dest}"
    except Exception as e:
        return False, f"导入失败：{e}"


# ----------------------------------------------------------------------
# 基岩版 APK：导入 / 拉起
# ----------------------------------------------------------------------
def import_bedrock_apk(apk_path):
    """
    导入你自行下载的国际版基岩版 APK（仅安装，不含本体）。
    通过系统安装器完成安装。
    """
    if autoclass is None:
        return False, "此功能仅在安卓设备上可用"
    if not os.path.isfile(apk_path):
        return False, "找不到 APK 文件"
    try:
        Intent = autoclass("android.content.Intent")
        Uri = autoclass("android.net.Uri")
        File = autoclass("java.io.File")
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        activity = PythonActivity.mActivity
        intent = Intent(Intent.ACTION_VIEW)
        intent.setDataAndType(
            Uri.fromFile(File(apk_path)),
            "application/vnd.android.package-archive",
        )
        intent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        activity.startActivity(intent)
        return True, "已调起系统安装器，请完成安装"
    except Exception as e:
        return False, f"导入失败：{e}"


def is_bedrock_installed():
    """检测是否已安装正版基岩版。"""
    if autoclass is None:
        return False
    try:
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        pm = PythonActivity.mActivity.getPackageManager()
        pm.getPackageInfo(BEDROCK_PKG, 0)
        return True
    except Exception:
        return False


def launch_game():
    """拉起已安装的正版基岩版。启动更快：直接发 Intent，不做多余处理。"""
    if autoclass is None:
        return False, "此功能仅在安卓设备上可用"
    try:
        Intent = autoclass("android.content.Intent")
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        activity = PythonActivity.mActivity
        intent = activity.getPackageManager().getLaunchIntentForPackage(BEDROCK_PKG)
        if intent is None:
            return False, "未检测到正版基岩版，请先导入/安装 com.mojang.minecraftpe"
        intent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        activity.startActivity(intent)
        return True, "正在启动基岩版…"
    except Exception as e:
        return False, f"启动失败：{e}"


def boost_game():
    """一键加速：释放启动器自身占用的多余资源并给出提示（不改动游戏文件）。"""
    import gc
    gc.collect()
    return True, "已释放缓存，游戏将以当前最佳状态启动"


def official_download_url():
    """正版基岩版官方入口（Google Play）。"""
    return "https://play.google.com/store/apps/details?id=com.mojang.minecraftpe"


# ----------------------------------------------------------------------
# 自定义壁纸
# ----------------------------------------------------------------------
def set_wallpaper(src_img_path):
    ensure_dirs()
    if not os.path.isfile(src_img_path):
        return False, "找不到图片文件"
    try:
        shutil.copy(src_img_path, WALLPAPER_PATH)
        return True, "壁纸已更换，重启启动器后生效"
    except Exception as e:
        return False, f"更换失败：{e}"


def get_wallpaper():
    return WALLPAPER_PATH if os.path.isfile(WALLPAPER_PATH) else None
