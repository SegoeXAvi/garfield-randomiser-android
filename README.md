# 🐱 Garfield Archive Android (`garfield-randomiser-android`)

A lightweight, native Android application built entirely in **Python** using [Flet](https://flet.dev) that brings the entire **Garfield comic strip archive (June 19, 1978 – Present)** straight to your phone.

*(Originally started as a simple random Garfield date generator, and evolved into a full mobile archive browser, semantic search tool, and offline strip downloader!)*

---

## ✨ Features

* **📅 Complete Archive Browser:** Flip day-by-day (`◀ Prev` / `Next ▶`), jump straight to `Today`, or roll a `🎲 Random` strip from any date since **June 19, 1978**.
* **🖼️ SD & HD Quality Toggle:** Switch seamlessly between **SD (Original)** newspaper scans and **HD (Upscaled)** strips.
* **🔍 Semantic Archive Search:** Search across decades of Garfield strips by dialogue, characters, or themes (e.g. `lasagna`, `odie`, `monday`, `Spider Claus`) and tap any result to view it immediately.
* **⬇️ Direct Local Downloads:** Save any strip directly to your Android device at `/sdcard/Download/garfield_comics/YYYY/YYYY-MM-DD.webp`.
* **🌍 Bilingual UI (English & Dutch):** Instant in-app language switcher supporting **English** (default) and **Nederlands**.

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
