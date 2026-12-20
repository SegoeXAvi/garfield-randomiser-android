# 🐱 Garfield Archive Android (`garfield-randomiser-android`)

A lightweight, native Android application built entirely in **Python** using [Flet](https://flet.dev) that brings the entire **Garfield comic strip archive (June 19, 1978 – Present)** straight to your phone.

*(Originally started as a simple random Garfield date generator, and evolved into a full mobile archive browser, semantic search tool, and offline strip downloader!)*

---

## ✨ Features

* **📅 Full Archive Browser:** Step day-by-day (`◀ Prev` / `Next ▶`), jump straight to `Today`, or roll a `🎲 Random` strip from any date since **June 19, 1978**.
* **🗓️ Tappable Calendar Picker:** Tap directly on the displayed date to open a native calendar dialog and jump to any specific day, month, or year.
* **📦 Full-Year Batch Downloader:** Tap `📦 Year` to open a popup selector and download an entire year of comics at once into `/sdcard/Download/garfield_comics/YYYY/` with a live progress bar.
* **⬇️ Single-Strip Saver:** Save individual comics directly to your phone's storage in `.webp` format with one tap.
* **🖼️ SD & HD Quality Toggle:** Switch smoothly between original newspaper scans (`SD`) and upscaled (`HD`) strips.
* **🔍 Semantic Archive Search:** Search across decades of strips by dialogue, characters, or themes and tap any result to load it immediately.
* **🌍 Compact Bilingual UI (`EN` / `NL`):** Switch instantly between **English** and **Dutch** from the compact top-right selector.
---
## 📦 Installation (Android)

1. Go to the [**Releases**] page of this repository.
2. Download the latest `.apk` file under **Assets**.
3. Open the downloaded `.apk` on your Android device (allow *"Install from unknown sources"* if prompted) and install.

---

## 🛠️ Built With

* **Python 3.11**
* **Flet** (Flutter-powered UI framework for Python)
* **Requests** (API & image streaming from `garfield.land`)

---

## 🚀 Building Manually

If you want to build the APK yourself from source:

```bash
pip install -r requirements.txt
flet build apk --yes --project "GarfieldArchief" --org "nl.segoestudio" --permissions photo_library
```

The compiled APK will be generated in `build/apk/`.

---

## 🙏 Credits

* Comic strips and search API powered by [garfield.land](https://garfield.land).
* *Garfield* and all related characters are created by Jim Davis / Paws, Inc.
