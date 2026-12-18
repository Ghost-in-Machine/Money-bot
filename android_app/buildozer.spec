[app]
title = MoneyAI
package.name = moneyai
package.domain = org.moneyai
source.dir = .
source.include_exts = py,png,jpg,kv,json,txt
version = 0.1.0
requirements = python3,kivy,requests,certifi,urllib3,idna,charset-normalizer
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 34
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
