"""Standalone Kivy Android monitor for the MoneyAI MT5 backend."""
from kivy.app import App
from moneyai_mobile.monitor import MoneyAIMonitor

class MoneyAIAndroidApp(App):
    title = "MoneyAI"
    def build(self):
        return MoneyAIMonitor()

if __name__ == "__main__":
    MoneyAIAndroidApp().run()
