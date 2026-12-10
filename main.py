# -*- coding: utf-8 -*-
"""
Badiss Pot 启动器 - 主程序
横屏 + 全屏 + 黑科技外观（霓虹青 / 品红 + 扫描线）。
主页简洁：开始游戏 / 模组 / 皮肤披风 / 账号 / 设置。

依赖：kivy。安卓打包用 buildozer（见 buildozer.spec）。
本启动器不含也不破解《我的世界》本体，只拉起你合法拥有的国际版基岩版。
"""

import os

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Line
from kivy.clock import Clock
from kivy.metrics import dp

import badissutils as bu

# 锁定横屏（桌面预览时给个横屏尺寸）
Window.orientation = "landscape"

# 配色
NEON_CYAN = (0.0, 0.9, 1.0, 1)
NEON_MAGENTA = (1.0, 0.1, 0.7, 1)
BG_DARK = (0.04, 0.05, 0.08, 1)
CARD = (0.08, 0.10, 0.16, 0.85)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DEFAULT_BG = os.path.join(DATA_DIR, "bg.png")


class ScanlineBg(FloatLayout):
    """黑科技背景：壁纸 + 半透明遮罩 + 扫描线。"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(1, 1, 1, 1)
            self.bg_rect = Rectangle(source=self._wallpaper())
            Color(*BG_DARK)
            self.mask = Rectangle()
        self.bind(size=self._redraw, pos=self._redraw)
        Clock.schedule_interval(self._scan, 1 / 30)
        self._scan_y = 0

    def _wallpaper(self):
        wp = bu.get_wallpaper()
        return wp or (DEFAULT_BG if os.path.isfile(DEFAULT_BG) else "")

    def _redraw(self, *a):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size
        self.mask.pos = self.pos
        self.mask.size = self.size

    def _scan(self, dt):
        # 一条缓慢下移的扫描线，营造黑科技感
        self.canvas.after.clear()
        with self.canvas.after:
            Color(*NEON_CYAN)
            self._scan_y = (self._scan_y + 4) % max(self.height, 1)
            Line(
                rectangle=(
                    self.x,
                    self.y + self.height - self._scan_y,
                    self.width,
                    2,
                ),
                width=1,
            )


class NeonButton(Button):
    """霓虹风格按钮。"""

    def __init__(self, accent=NEON_CYAN, **kwargs):
        super().__init__(**kwargs)
        self.accent = accent
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        self.color = accent
        self.font_size = dp(20)
        self.bold = True
        with self.canvas.before:
            self.border_color = Color(*accent)
            self.border = Line(rectangle=(0, 0, 1, 1), width=1.5)
        self.bind(size=self._redraw, pos=self._redraw)

    def _redraw(self, *a):
        self.border.rectangle = (self.x, self.y, self.width, self.height)


class BadissPotApp(App):
    title = "Badiss Pot"

    def build(self):
        bu.ensure_dirs()
        self.root = ScanlineBg()
        self._build_home()
        return self.root

    # ---------------- 主页 ----------------
    def _build_home(self):
        self.root.clear_widgets()
        box = BoxLayout(orientation="vertical", padding=dp(24), spacing=dp(16))

        title = Label(
            text="[b]BADISS  POT[/b]",
            markup=True,
            font_size=dp(40),
            color=NEON_CYAN,
            size_hint_y=0.28,
        )
        box.add_widget(title)

        row1 = BoxLayout(spacing=dp(16), size_hint_y=0.36)
        row1.add_widget(NeonButton(text="开始游戏", accent=NEON_CYAN, on_press=lambda *_: self.play()))
        row1.add_widget(NeonButton(text="模组", accent=NEON_MAGENTA, on_press=lambda *_: self.mods()))
        row1.add_widget(NeonButton(text="皮肤披风", accent=NEON_CYAN, on_press=lambda *_: self.skins()))
        box.add_widget(row1)

        row2 = BoxLayout(spacing=dp(16), size_hint_y=0.36)
        row2.add_widget(NeonButton(text="账号", accent=NEON_MAGENTA, on_press=lambda *_: self.account()))
        row2.add_widget(NeonButton(text="设置", accent=NEON_CYAN, on_press=lambda *_: self.settings()))
        row2.add_widget(NeonButton(text="关于", accent=NEON_MAGENTA, on_press=lambda *_: self.about()))
        box.add_widget(row2)

        self.root.add_widget(box)

    # ---------------- 弹窗工具 ----------------
    def _popup(self, title, content, size=(0.7, 0.6)):
        p = Popup(title=title, content=content, size_hint=size)
        p.open()
        return p

    def _msg(self, title, text):
        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        box.add_widget(Label(text=text, color=NEON_CYAN))
        close = NeonButton(text="关闭", accent=NEON_MAGENTA, size_hint_y=0.3)
        box.add_widget(close)
        p = self._popup(title, box, size=(0.6, 0.4))
        close.bind(on_press=lambda *_: p.dismiss())

    # ---------------- 开始游戏 ----------------
    def play(self):
        bu.boost_game()
        if not bu.is_bedrock_installed():
            self._msg(
                "未检测到正版基岩版",
                "请先安装/导入国际版基岩版（com.mojang.minecraftpe）。\n可在「设置」里导入 APK 或打开官方下载页。",
            )
            return
        ok, info = bu.launch_game()
        self._msg("启动", info)

    # ---------------- 模组 ----------------
    def mods(self):
        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        inp = TextInput(hint_text="输入模组关键词搜索 CurseForge…", multiline=False, size_hint_y=0.2)
        result = Label(text="提示：需在 badissutils.py 填入 CurseForge API Key", color=NEON_CYAN)
        box.add_widget(inp)
        box.add_widget(result)

        btns = BoxLayout(spacing=dp(10), size_hint_y=0.2)
        search_btn = NeonButton(text="搜索", accent=NEON_MAGENTA)
        btns.add_widget(search_btn)
        box.add_widget(btns)

        p = self._popup("模组资源", box)

        def do_search(*_):
            kw = inp.text.strip()
            if not kw:
                return
            data = bu.cf_search(kw)
            if isinstance(data, dict) and data.get("error"):
                result.text = data["error"]
                return
            items = data.get("data", [])[:10]
            if not items:
                result.text = "没有找到模组"
                return
            result.text = "\n".join(f"• {m['name']}" for m in items)
            result.text += "\n（下载请在填入 API Key 后调用 cf_download_and_import 自动导入）"

        search_btn.bind(on_press=do_search)

    # ---------------- 皮肤披风 ----------------
    def skins(self):
        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        box.add_widget(Label(text="选择图片导入为皮肤或披风", color=NEON_CYAN))
        row = BoxLayout(spacing=dp(12), size_hint_y=0.4)
        skin_btn = NeonButton(text="导入皮肤", accent=NEON_CYAN)
        cape_btn = NeonButton(text="导入披风", accent=NEON_MAGENTA)
        row.add_widget(skin_btn)
        row.add_widget(cape_btn)
        box.add_widget(row)
        p = self._popup("皮肤 / 披风", box, size=(0.6, 0.5))

        skin_btn.bind(on_press=lambda *_: self._pick_image(bu.import_skin))
        cape_btn.bind(on_press=lambda *_: self._pick_image(bu.import_cape))

    def _pick_image(self, handler):
        """安卓上用系统文件选择器选图片。"""
        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            activity = PythonActivity.mActivity
            intent = Intent(Intent.ACTION_GET_CONTENT)
            intent.setType("image/*")
            activity.startActivityForResult(intent, 1001)
            self._import_handler = handler
            self._msg("选择图片", "请在系统文件选择器中挑选一张图片。")
        except Exception as e:
            self._msg("提示", f"仅在安卓可用：{e}")

    # ---------------- 账号 ----------------
    def account(self):
        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        status = Label(
            text="已登录微软账号" if bu.is_logged_in() else "未登录",
            color=NEON_CYAN,
        )
        box.add_widget(status)
        row = BoxLayout(spacing=dp(12), size_hint_y=0.4)
        login_btn = NeonButton(text="绑定微软账号", accent=NEON_MAGENTA)
        logout_btn = NeonButton(text="退出登录", accent=NEON_CYAN)
        row.add_widget(login_btn)
        row.add_widget(logout_btn)
        box.add_widget(row)
        p = self._popup("微软账号", box, size=(0.6, 0.5))

        def do_login(*_):
            try:
                code, dev, uri, msg = bu.ms_start_login()
                box.children[-1].text = f"请在浏览器打开 {uri} 输入代码：{code}"
                import threading

                def poll():
                    import time
                    for _ in range(30):
                        tok = bu.ms_poll_token(dev)
                        if tok:
                            Clock.schedule_once(lambda *_: self._msg("成功", "微软账号已绑定"))
                            return
                        time.sleep(5)
                    Clock.schedule_once(lambda *_: self._msg("超时", "未完成授权，请重试"))

                threading.Thread(target=poll, daemon=True).start()
            except Exception as e:
                self._msg("登录失败", str(e))

        login_btn.bind(on_press=do_login)
        logout_btn.bind(on_press=lambda *_: (bu.ms_logout(), status.update(text="已退出")))

    # ---------------- 设置 ----------------
    def settings(self):
        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        row = BoxLayout(spacing=dp(12), size_hint_y=0.3)
        wp_btn = NeonButton(text="自定义桌面壁纸", accent=NEON_CYAN)
        apk_btn = NeonButton(text="导入基岩版 APK", accent=NEON_MAGENTA)
        row.add_widget(wp_btn)
        row.add_widget(apk_btn)
        box.add_widget(row)

        row2 = BoxLayout(spacing=dp(12), size_hint_y=0.3)
        dl_btn = NeonButton(text="打开官方下载页", accent=NEON_CYAN)
        row2.add_widget(dl_btn)
        box.add_widget(row2)
        p = self._popup("设置", box, size=(0.65, 0.5))

        wp_btn.bind(on_press=lambda *_: self._msg("壁纸", "请在文件选择器中挑选图片（安卓可用）。"))
        apk_btn.bind(on_press=lambda *_: self._import_apk())
        dl_btn.bind(on_press=lambda *_: self._open_url(bu.official_download_url()))

    def _import_apk(self):
        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            activity = PythonActivity.mActivity
            intent = Intent(Intent.ACTION_GET_CONTENT)
            intent.setType("application/vnd.android.package-archive")
            activity.startActivityForResult(intent, 1002)
            self._msg("选择 APK", "请选择你自行下载的国际版基岩版 APK。")
        except Exception as e:
            self._msg("提示", f"仅在安卓可用：{e}")

    def _open_url(self, url):
        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            activity = PythonActivity.mActivity
            intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            activity.startActivity(intent)
        except Exception as e:
            self._msg("提示", f"仅在安卓可用：{e}")

    # ---------------- 关于 ----------------
    def about(self):
        self._msg(
            "关于 Badiss Pot",
            "Badiss Pot 基岩版启动器\n"
            "横屏全屏 · 黑科技外观\n\n"
            "本启动器不含也不破解《我的世界》本体，\n"
            "只拉起你合法拥有的国际版基岩版。\n"
            "微软账号走官方 OAuth，不保存密码。\n"
            "开源协议：GPLv3",
        )


if __name__ == "__main__":
    BadissPotApp().run()
