import threading
from datetime import datetime
from urllib.parse import urlparse

import requests
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.storage.jsonstore import JsonStore
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView


class MoneyAIMonitor(BoxLayout):
    """Android-friendly, read-only monitor for GET /status on MoneyAI API."""
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(12), spacing=dp(8), **kwargs)
        self.store = JsonStore("moneyai_mobile.json")
        saved = self.store.get("connection") if self.store.exists("connection") else {}
        self.url = TextInput(text=saved.get("url", "https://YOUR-VPS-DOMAIN"),
                             hint_text="MoneyAI HTTPS API URL", multiline=False, size_hint_y=None, height=dp(46))
        self.token = TextInput(text=saved.get("token", ""), hint_text="API token", password=True,
                               multiline=False, size_hint_y=None, height=dp(46))
        self.add_widget(Label(text="MONEYAI LIVE MONITOR", bold=True, size_hint_y=None, height=dp(32)))
        self.add_widget(self.url)
        self.add_widget(self.token)
        buttons = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        save = Button(text="Save connection")
        refresh = Button(text="Refresh")
        save.bind(on_release=self.save_connection)
        refresh.bind(on_release=self.refresh)
        buttons.add_widget(save)
        buttons.add_widget(refresh)
        self.add_widget(buttons)
        self.status = Label(text="Enter your secured HTTPS API address and token.",
                            size_hint_y=None, height=dp(48), halign="left", valign="middle")
        self.status.bind(size=lambda inst, val: setattr(inst, "text_size", val))
        self.add_widget(self.status)
        scroll = ScrollView()
        self.content = GridLayout(cols=1, spacing=dp(8), size_hint_y=None, padding=(0, dp(4)))
        self.content.bind(minimum_height=self.content.setter("height"))
        scroll.add_widget(self.content)
        self.add_widget(scroll)

    def save_connection(self, *_):
        url = self.url.text.strip().rstrip("/")
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc:
            self.status.text = "Use a valid HTTPS address. Plain HTTP is blocked."
            return
        if not self.token.text.strip():
            self.status.text = "Enter the API token configured on your VPS."
            return
        self.store.put("connection", url=url, token=self.token.text.strip())
        self.status.text = "Connection settings saved on this device."

    def refresh(self, *_):
        url = self.url.text.strip().rstrip("/")
        token = self.token.text.strip()
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc or not token:
            self.status.text = "Configure a valid HTTPS URL and API token first."
            return
        self.status.text = "Connecting to MoneyAI..."
        threading.Thread(target=self._fetch, args=(url, token), daemon=True).start()

    def _fetch(self, url, token):
        try:
            response = requests.get(url + "/status", headers={"X-API-Token": token}, timeout=12)
            response.raise_for_status()
            payload = response.json()
            Clock.schedule_once(lambda _dt: self._render(payload), 0)
        except Exception as exc:
            message = str(exc)
            Clock.schedule_once(lambda _dt: setattr(self.status, "text", "Connection error: " + message), 0)

    def _render(self, payload):
        self.content.clear_widgets()
        brokers = payload.get("brokers", [])
        events = payload.get("events", [])
        self.status.text = "Last update: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if not brokers:
            self._line("No broker snapshots yet. Confirm that both workers are running.", bold=True)
        for broker in brokers:
            self._line(broker.get("broker", "Broker").upper(), bold=True)
            self._line("Mode: {mode} | Server: {server}".format(
                mode=broker.get("mode", "unknown"), server=broker.get("server", "unknown")))
            self._line("Balance: {balance} {currency} | Equity: {equity}".format(
                balance=broker.get("balance", "—"), currency=broker.get("currency", ""),
                equity=broker.get("equity", "—")))
            self._line("Floating P/L: {pnl} | Daily realized loss: {loss}".format(
                pnl=broker.get("floating_profit", broker.get("profit", "—")),
                loss=broker.get("daily_realized_loss", "—")))
            self._line("Trading blocked: {blocked}".format(blocked=broker.get("trading_blocked", False)))
            positions = broker.get("positions", broker.get("open_positions", []))
            self._line("Open positions: " + str(len(positions)))
            for p in positions:
                self._line("#{ticket} {symbol} {side} vol={volume} P/L={profit}".format(
                    ticket=p.get("ticket", "?"), symbol=p.get("symbol", "?"),
                    side=p.get("side", p.get("type", "?")), volume=p.get("volume", "?"),
                    profit=p.get("profit", p.get("current_profit", "—"))))
        self._line("RECENT EVENTS", bold=True)
        for event in events[:25]:
            self._line("{ts} | {broker} | {symbol} | {name}: {details}".format(
                ts=event.get("ts", ""), broker=event.get("broker", ""),
                symbol=event.get("symbol", ""), name=event.get("event", ""),
                details=event.get("details", "")))

    def _line(self, text, bold=False):
        label = Label(text=text, bold=bold, size_hint_y=None, height=dp(32 if len(text) < 75 else 54),
                      halign="left", valign="middle")
        label.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], None)))
        self.content.add_widget(label)
