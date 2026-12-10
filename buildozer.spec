[app]
title = Badiss Pot
package.name = badisspot
package.domain = org.badisspot
source.dir = .
source.include_exts = py,png,jpg,jpeg,json,txt
version = 1.0
requirements = python3,kivy,Pillow,urllib3
orientation = landscape
fullscreen = 1
icon.filename = %(source.dir)s/data/bg.png
presplash.filename = %(source.dir)s/data/bg.png
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,REQUEST_INSTALL_PACKAGES
android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0
