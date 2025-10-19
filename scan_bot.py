#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHIMBITA-RAILWAY-SPOT-FIXED
Telegram-integrated bot for Binance USDT Spot scanning.
Uses /api/v3/exchangeInfo (Spot), compatible with Railway (US region).
"""

import os, sys, json, time, traceback, requests

TELEGRAM_TOKEN = "8364292253:AAE7zlGjDqGV63_0DuILVVJZCFb91igxA8Y"
CHAT_ID = "1982879600"

ENDPOINTS = [
    "https://api.binance.com",
    "https://api1.binance.com",
    "https://api2.binance.com",
    "https://api3.binance.com",
    "https://api4.binance.com"
]

def tg_send(text):
    try:
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
            json={"chat_id": CHAT_ID, "text": text},
            timeout=10
        )
    except Exception:
        pass

def tg_send_file(filename, caption=None):
    try:
        with open(filename, "rb") as f:
            requests.post(
                f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendDocument",
                data={"chat_id": CHAT_ID, "caption": caption or filename},
                files={"document": f},
                timeout=15
            )
    except Exception:
        pass

def fetch_exchange_info():
    """Try multiple Spot endpoints until one works."""
    for ep in ENDPOINTS:
        url = ep.rstrip("/") + "/api/v3/exchangeInfo"
        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200:
                js = r.json()
                if "symbols" in js:
                    return js, ep
        except Exception:
            continue
    return None, None

def extract_usdt_spot_symbols(info):
    """Extract all Spot symbols ending with USDT."""
    out = []
    for s in info.get("symbols", []):
        sym = s.get("symbol", "")
        status = s.get("status", "")
        if sym.endswith("USDT") and status == "TRADING":
            out.append(sym)
    return sorted(set(out))

def main():
    start_time = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    tg_send(f"🟢 Bot CHIMBITA-RAILWAY-SPOT-FIXED started on Railway\nUTC Time: {start_time}")

    while True:
        info, ep = fetch_exchange_info()
        if not info:
            err = "Critical error: Binance Spot unreachable — all endpoints failed."
            tg_send(f"🚨 {err}")
            time.sleep(3600)
            continue

        syms = extract_usdt_spot_symbols(info)
        total = len(syms)
        tg_send(f"✅ Scan completed — {total} USDT Spot pairs found via {ep}")
        print(f"[INFO] Completed scan of {total} symbols via {ep}")

        # Wait 1 hour before next scan
        time.sleep(3600)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        tb = traceback.format_exc()
        tg_send(f"❌ Critical bot exception: {e}")
        with open("/tmp/traceback.txt", "w", encoding="utf8") as f:
            f.write(tb)
        tg_send_file("/tmp/traceback.txt", caption="traceback.txt")
        raise
