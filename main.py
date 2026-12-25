import os
import time
import random
import threading
from datetime import date, datetime, timedelta
import requests
import flet as ft

START_DATE = date(1978, 6, 19)
SAVE_DIR = "/sdcard/DCIM/garfield_comics"
FALLBACK_DIR = "/sdcard/Pictures/garfield_comics"

LANGS = {
    "en": {
        "title": "🐱 Garfield Archive",
        "proto_toggle": "📰 Proto Jon (1976–1978)",
        "prev": "◀ Prev",
        "random": "🎲 Random",
        "next": "Next ▶",
        "today": "Today",
        "latest_proto": "Latest",
        "download": "⬇ Save",
        "year_dl_btn": "📦 Year",
        "quality": "Quality",
        "sd": "SD (Original)",
        "hd": "HD (Upscaled)",
        "proto_orig": "Original Scan",
        "proto_restored": "Restored / Alt (if available)",
        "search_header": "🔍 Search Archive",
        "search_hint": "Search (e.g. lasagna, odie, monday...)",
        "search_btn": "Search",
        "searching": "Searching...",
        "no_results": "No strips found.",
        "match": "match",
        "saved_ok": "Saved to",
        "save_err": "Download failed",
        "lang": "Lang",
        "tap_date_hint": "Tap date to pick from calendar",
        "proto_hint": "Prototype 'Jon' strip (1976–1978)",
        "loading_proto": "Loading Proto Jon catalog...",
        "year_dlg_title": "Download Full Year",
        "year_label": "Select Year",
        "start_dl": "Start Download",
        "cancel": "Cancel",
        "close": "Close",
        "downloading_year": "Downloading",
        "year_done": "Finished year",
        "year_cancelled": "Cancelled",
    },
    "nl": {
        "title": "🐱 Garfield Archief",
        "proto_toggle": "📰 Proto Jon (1976–1978)",
        "prev": "◀ Vorige",
        "random": "🎲 Random",
        "next": "Volgende ▶",
        "today": "Vandaag",
        "latest_proto": "Laatste",
        "download": "⬇ Opslaan",
        "year_dl_btn": "📦 Jaar",
        "quality": "Kwaliteit",
        "sd": "SD (Origineel)",
        "hd": "HD (Opgeschaald)",
        "proto_orig": "Originele Scan",
        "proto_restored": "Gerestaureerd / Alt (indien beschikbaar)",
        "search_header": "🔍 Zoeken in Archief",
        "search_hint": "Zoeken (bijv. lasagna, odie, monday...)",
        "search_btn": "Zoeken",
        "searching": "Zoeken...",
        "no_results": "Geen strips gevonden.",
        "match": "match",
        "saved_ok": "Opgeslagen in",
        "save_err": "Download mislukt",
        "lang": "Taal",
        "tap_date_hint": "Tik op datum om kalender te openen",
        "proto_hint": "Prototype 'Jon'-strip (1976–1978)",
        "loading_proto": "Proto Jon-catalogus laden...",
        "year_dlg_title": "Volledig Jaar Downloaden",
        "year_label": "Kies Jaar",
        "start_dl": "Start Download",
        "cancel": "Annuleren",
        "close": "Sluiten",
        "downloading_year": "Bezig met",
        "year_done": "Jaar voltooid",
        "year_cancelled": "Geannuleerd",
    },
}

FALLBACK_PROTO_IDS = [
    ("1976-01-08", [{"id": "1976-01-08", "image": "/proto/1976-01-08.webp", "note": "First published appearance of Garfield and Jon Arbuckle. The strip was originally published under the title Jon."}]),
    ("1976-01-15", [{"id": "1976-01-15", "image": "/proto/1976-01-15.webp", "note": "Earliest surviving lasagna gag: Jon offers Garfield lasagna, establishing the association almost immediately."}]),
    ("1976-01-22", [{"id": "1976-01-22", "image": "/proto/1976-01-22.webp", "note": "First appearance of Lyman in the surviving prototype run."}]),
    ("1976-01-29", [{"id": "1976-01-29", "image": "/proto/1976-01-29.webp", "note": "First appearance of Lyman's dog in the surviving prototype run; he is not named yet."}]),
    ("1976-02-05", [{"id": "1976-02-05", "image": "/proto/1976-02-05.webp", "note": "Lyman's dog is first named Spot."}]),
    ("1976-02-12", [{"id": "1976-02-12", "image": "/proto/1976-02-12.webp"}]),
    ("1976-02-19", [{"id": "1976-02-19", "image": "/proto/1976-02-19.webp"}, {"id": "1976-02-19_2", "image": "/proto/1976-02-19_2.webp", "note": "Undated extra strip grouped with the February 19 material in the source."}]),
    ("1976-03-04", [{"id": "1976-03-04", "image": "/proto/1976-03-04.webp"}]),
    ("1976-03-11", [{"id": "1976-03-11", "image": "/proto/1976-03-11.webp"}]),
    ("1976-03-18", [{"id": "1976-03-18", "image": "/proto/1976-03-18.webp"}]),
    ("1976-03-25", [{"id": "1976-03-25", "image": "/proto/1976-03-25.webp"}]),
    ("1976-04-01", [{"id": "1976-04-01", "image": "/proto/1976-04-01.webp"}]),
    ("1976-04-08", [{"id": "1976-04-08", "image": "/proto/1976-04-08.webp"}]),
    ("1976-04-15", [{"id": "1976-04-15", "image": "/proto/1976-04-15.webp", "note": "Special Easter greeting, drawn as a single wide illustration rather than the usual multi-panel strip."}]),
    ("1976-04-22", [{"id": "1976-04-22", "image": "/proto/1976-04-22.webp"}]),
    ("1976-04-29", [{"id": "1976-04-29", "image": "/proto/1976-04-29.webp"}]),
    ("1976-05-06", [{"id": "1976-05-06", "image": "/proto/1976-05-06.webp"}]),
    ("1976-05-13", [{"id": "1976-05-13", "image": "/proto/1976-05-13.webp"}]),
    ("1976-05-20", [{"id": "1976-05-20", "image": "/proto/1976-05-20.webp"}]),
    ("1976-05-27", [{"id": "1976-05-27", "image": "/proto/1976-05-27.webp"}]),
    ("1976-06-03", [{"id": "1976-06-03", "image": "/proto/1976-06-03.webp"}]),
    ("1976-06-10", [{"id": "1976-06-10", "image": "/proto/1976-06-10.webp"}]),
    ("1976-06-17", [{"id": "1976-06-17", "image": "/proto/1976-06-17.webp"}]),
    ("1976-06-24", [{"id": "1976-06-24", "image": "/proto/1976-06-24.webp"}]),
    ("1976-07-01", [{"id": "1976-07-01", "image": "/proto/1976-07-01.webp", "note": "Special Fourth of July strip with an expanded final panel and holiday greeting."}]),
    ("1976-07-08", [{"id": "1976-07-08", "image": "/proto/1976-07-08.webp"}]),
    ("1976-07-15", [{"id": "1976-07-15", "image": "/proto/1976-07-15.webp", "note": "Original damaged newspaper source (misprinted as 1978)."}, {"id": "1976-07-15_restored", "image": "/proto/1976-07-15_restored.webp", "note": "Restored from damaged newspaper source."}]),
    ("1976-07-22", [{"id": "1976-07-22", "image": "/proto/1976-07-22.webp"}]),
    ("1976-07-29", [{"id": "1976-07-29", "image": "/proto/1976-07-29.webp"}]),
    ("1976-08-05", [{"id": "1976-08-05", "image": "/proto/1976-08-05.webp"}]),
    ("1976-08-12", [{"id": "1976-08-12", "image": "/proto/1976-08-12.webp"}]),
    ("1976-08-19", [{"id": "1976-08-19", "image": "/proto/1976-08-19.webp"}]),
    ("1976-08-26", [{"id": "1976-08-26", "image": "/proto/1976-08-26.webp"}]),
    ("1976-09-02", [{"id": "1976-09-02", "image": "/proto/1976-09-02.webp"}]),
    ("1976-09-16", [{"id": "1976-09-16", "image": "/proto/1976-09-16.webp"}]),
    ("1976-09-23", [{"id": "1976-09-23", "image": "/proto/1976-09-23.webp"}]),
    ("1976-09-30", [{"id": "1976-09-30", "image": "/proto/1976-09-30.webp"}]),
    ("1976-10-07", [{"id": "1976-10-07", "image": "/proto/1976-10-07.webp"}]),
    ("1976-10-14", [{"id": "1976-10-14", "image": "/proto/1976-10-14.webp", "note": "Physical-paper source of the pipe gag (redrawn July 27, 1978)."}, {"id": "1976-10-14_digital", "image": "/proto/1976-10-14_digital.webp", "note": "Digital source of the pipe gag."}]),
    ("1976-10-21", [{"id": "1976-10-21", "image": "/proto/1976-10-21.webp"}]),
    ("1976-10-28", [{"id": "1976-10-28", "image": "/proto/1976-10-28.webp"}]),
    ("1976-11-04", [{"id": "1976-11-04", "image": "/proto/1976-11-04.webp"}]),
    ("1976-11-11", [{"id": "1976-11-11", "image": "/proto/1976-11-11.webp", "note": "Early Garfield birthday strip; Jon wishes Garfield a happy birthday."}]),
    ("1976-11-18", [{"id": "1976-11-18", "image": "/proto/1976-11-18.webp"}]),
    ("1976-11-25", [{"id": "1976-11-25", "image": "/proto/1976-11-25.webp"}]),
    ("1976-12-02", [{"id": "1976-12-02", "image": "/proto/1976-12-02.webp"}]),
    ("1976-12-16", [{"id": "1976-12-16", "image": "/proto/1976-12-16.webp"}]),
    ("1976-12-23", [{"id": "1976-12-23", "image": "/proto/1976-12-23.webp", "note": "Original damaged source."}, {"id": "1976-12-23_restored", "image": "/proto/1976-12-23_restored.webp", "note": "Restored from damaged source."}]),
    ("1976-12-30", [{"id": "1976-12-30", "image": "/proto/1976-12-30.webp"}]),
    ("1977-01-06", [{"id": "1977-01-06", "image": "/proto/1977-01-06.webp"}]),
    ("1977-01-13", [{"id": "1977-01-13", "image": "/proto/1977-01-13.webp"}]),
    ("1977-01-27", [{"id": "1977-01-27", "image": "/proto/1977-01-27.webp", "note": "First named appearance of Irma."}]),
    ("1977-02-03", [{"id": "1977-02-03", "image": "/proto/1977-02-03.webp"}]),
    ("1977-02-10", [{"id": "1977-02-10", "image": "/proto/1977-02-10.webp"}]),
    ("1977-02-17", [{"id": "1977-02-17", "image": "/proto/1977-02-17.webp", "note": "Printed without the Jon series title."}]),
    ("1977-02-24", [{"id": "1977-02-24", "image": "/proto/1977-02-24.webp"}]),
    ("1977-03-03", [{"id": "1977-03-03", "image": "/proto/1977-03-03.webp", "note": "Original damaged source."}, {"id": "1977-03-03_restored", "image": "/proto/1977-03-03_restored.webp", "note": "Restored from damaged source."}]),
    ("1977-03-10", [{"id": "1977-03-10", "image": "/proto/1977-03-10.webp", "note": "First named appearance of Liz."}]),
    ("1977-03-17", [{"id": "1977-03-17", "image": "/proto/1977-03-17.webp"}]),
    ("1977-03-24", [{"id": "1977-03-24", "image": "/proto/1977-03-24.webp"}]),
    ("1977-03-31", [{"id": "1977-03-31", "image": "/proto/1977-03-31.webp"}]),
    ("1977-04-07", [{"id": "1977-04-07", "image": "/proto/1977-04-07.webp"}]),
    ("1977-04-14", [{"id": "1977-04-14", "image": "/proto/1977-04-14.webp"}]),
    ("1977-04-21", [{"id": "1977-04-21", "image": "/proto/1977-04-21.webp"}]),
    ("1977-04-28", [{"id": "1977-04-28", "image": "/proto/1977-04-28.webp"}]),
    ("1977-05-05", [{"id": "1977-05-05", "image": "/proto/1977-05-05.webp"}]),
    ("1977-05-12", [{"id": "1977-05-12", "image": "/proto/1977-05-12.webp"}]),
    ("1977-05-26", [{"id": "1977-05-26", "image": "/proto/1977-05-26.webp"}]),
    ("1977-06-02", [{"id": "1977-06-02_1", "image": "/proto/1977-06-02_1.webp", "note": "Source scan 1 of 2."}, {"id": "1977-06-02_2", "image": "/proto/1977-06-02_2.webp", "note": "Source scan 2 of 2."}]),
    ("1977-06-09", [{"id": "1977-06-09", "image": "/proto/1977-06-09.webp"}]),
    ("1977-06-16", [{"id": "1977-06-16", "image": "/proto/1977-06-16.webp"}]),
    ("1977-06-23", [{"id": "1977-06-23", "image": "/proto/1977-06-23.webp"}]),
    ("1977-06-30", [{"id": "1977-06-30", "image": "/proto/1977-06-30.webp"}]),
    ("1977-07-07", [{"id": "1977-07-07", "image": "/proto/1977-07-07.webp"}]),
    ("1977-07-14", [{"id": "1977-07-14", "image": "/proto/1977-07-14.webp"}]),
    ("1977-07-28", [{"id": "1977-07-28", "image": "/proto/1977-07-28.webp"}]),
    ("1977-08-04", [{"id": "1977-08-04", "image": "/proto/1977-08-04.webp"}]),
    ("1977-08-11", [{"id": "1977-08-11", "image": "/proto/1977-08-11.webp"}]),
    ("1977-08-18", [{"id": "1977-08-18", "image": "/proto/1977-08-18.webp"}]),
    ("1977-08-25", [{"id": "1977-08-25", "image": "/proto/1977-08-25.webp", "note": "Last surviving installment under the Jon title before rename to Garfield."}]),
    ("1977-09-01", [{"id": "1977-09-01", "image": "/proto/1977-09-01.webp", "note": "Physical-paper source of first installment under the Garfield title."}, {"id": "1977-09-01_digital", "image": "/proto/1977-09-01_digital.webp", "note": "Digital source of first installment under the Garfield title."}]),
    ("1977-09-08", [{"id": "1977-09-08", "image": "/proto/1977-09-08.webp"}]),
    ("1977-09-15", [{"id": "1977-09-15", "image": "/proto/1977-09-15.webp"}]),
    ("1977-09-22", [{"id": "1977-09-22", "image": "/proto/1977-09-22.webp"}]),
    ("1977-09-29", [{"id": "1977-09-29", "image": "/proto/1977-09-29.webp"}]),
    ("1977-10-06", [{"id": "1977-10-06", "image": "/proto/1977-10-06.webp"}]),
    ("1977-10-13", [{"id": "1977-10-13", "image": "/proto/1977-10-13.webp"}]),
    ("1977-10-20", [{"id": "1977-10-20", "image": "/proto/1977-10-20.webp"}]),
    ("1977-10-27", [{"id": "1977-10-27", "image": "/proto/1977-10-27.webp"}]),
    ("1977-11-03", [{"id": "1977-11-03", "image": "/proto/1977-11-03.webp"}]),
    ("1977-11-10", [{"id": "1977-11-10", "image": "/proto/1977-11-10.webp"}]),
    ("1977-11-17", [{"id": "1977-11-17", "image": "/proto/1977-11-17.webp"}]),
    ("1977-11-24", [{"id": "1977-11-24", "image": "/proto/1977-11-24.webp"}]),
    ("1977-12-01", [{"id": "1977-12-01", "image": "/proto/1977-12-01.webp"}]),
    ("1977-12-15", [{"id": "1977-12-15", "image": "/proto/1977-12-15.webp"}]),
    ("1977-12-22", [{"id": "1977-12-22", "image": "/proto/1977-12-22.webp"}]),
    ("1977-12-29", [{"id": "1977-12-29", "image": "/proto/1977-12-29.webp"}]),
    ("1978-01-05", [{"id": "1978-01-05", "image": "/proto/1978-01-05.webp"}]),
    ("1978-01-12", [{"id": "1978-01-12", "image": "/proto/1978-01-12.webp"}]),
    ("1978-01-26", [{"id": "1978-01-26", "image": "/proto/1978-01-26.webp"}]),
    ("1978-02-02", [{"id": "1978-02-02", "image": "/proto/1978-02-02.webp"}]),
    ("1978-02-09", [{"id": "1978-02-09", "image": "/proto/1978-02-09.webp"}]),
    ("1978-02-16", [{"id": "1978-02-16", "image": "/proto/1978-02-16.webp", "note": "Last dated weekly prototype-era Garfield strip."}]),
    ("1978-10-16", [{"id": "1978-10-16_exclusive", "image": "/proto/1978-10-16_exclusive.webp", "note": "Chicago Sun-Times exclusive created after Garfield was reinstated."}]),
    ("1978 (Bonus)", [{"id": "1978", "image": "/proto/1978.webp", "note": "Undated 1978 United Feature Syndicate material containing two Garfield strips."}]),
]


def get_writable_base_dir():
    for candidate in (SAVE_DIR, FALLBACK_DIR):
        try:
            os.makedirs(candidate, exist_ok=True)
            test_path = os.path.join(candidate, ".write_test")
            with open(test_path, "w") as f:
                f.write("ok")
            os.remove(test_path)
            return candidate
        except Exception:
            continue
    return SAVE_DIR


def main(page: ft.Page):
    page.title = "Garfield Archive"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0

    state = {
        "date": date.today(),
        "lang": "nl",
        "proto_mode": False,
        "proto_catalog": [],
        "proto_index": 0,
        "cancel_year": False,
        "downloading": False,
    }
    t = lambda key: LANGS[state["lang"]][key]

    title_txt = ft.Text(size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_400)
    date_text = ft.Text(size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_400)
    tap_hint_text = ft.Text(size=11, color=ft.Colors.GREY_400)
    proto_note_text = ft.Text(size=12, color=ft.Colors.AMBER_200, visible=False)
    status_text = ft.Text(size=13, color=ft.Colors.GREEN_400)
    strip_img = ft.Image(src="", fit=ft.BoxFit.CONTAIN, border_radius=8)

    lang_dd = ft.Dropdown(
        value="nl",
        width=105,
        dense=True,
        options=[
            ft.dropdown.Option("en", "EN"),
            ft.dropdown.Option("nl", "NL"),
        ],
    )

    proto_switch = ft.Switch(
        value=False,
        active_color=ft.Colors.ORANGE_400,
    )

    qual_dd = ft.Dropdown(
        value="sd",
        width=210,
        options=[
            ft.dropdown.Option("sd", "SD (Origineel)"),
            ft.dropdown.Option("hd", "HD (Opgeschaald)"),
        ],
    )

    def on_date_picked(e):
        if e.control.value and not state["proto_mode"]:
            val = e.control.value
            if isinstance(val, datetime):
                if val.tzinfo is not None:
                    val = val.astimezone()
                picked = val.date()
            else:
                picked = val
            update_strip(picked)

    date_picker = ft.DatePicker(
        first_date=datetime(1978, 6, 19, 12, 0),
        last_date=datetime.now(),
        on_change=on_date_picked,
    )
    page.overlay.append(date_picker)

    def open_date_picker(e):
        if state["proto_mode"]:
            return
        d = state["date"]
        date_picker.value = datetime(d.year, d.month, d.day, 12, 0)
        date_picker.open = True
        page.update()

    date_btn = ft.Container(
        content=ft.Column([date_text, tap_hint_text], spacing=2),
        on_click=open_date_picker,
        padding=ft.Padding.symmetric(vertical=4, horizontal=6),
        border_radius=8,
        ink=True,
    )

    # --- Full Year Download Popup ---
    years_list = [str(y) for y in range(date.today().year, 1977, -1)]
    year_dd = ft.Dropdown(
        value=str(date.today().year),
        width=160,
        options=[ft.dropdown.Option(y, y) for y in years_list],
    )
    year_progress = ft.ProgressBar(value=0, visible=False, color=ft.Colors.ORANGE_400)
    year_status = ft.Text(size=13, color=ft.Colors.GREY_300)
    year_start_btn = ft.Button(bgcolor=ft.Colors.GREEN_700, color=ft.Colors.WHITE)
    year_cancel_btn = ft.OutlinedButton(visible=False)
    year_close_btn = ft.TextButton()

    def close_year_dialog(e=None):
        if state["downloading"]:
            state["cancel_year"] = True
        year_dialog.open = False
        page.update()

    def cancel_year_download(e):
        state["cancel_year"] = True
        year_status.value = t("year_cancelled")
        page.update()

    def run_year_download(e):
        if state["downloading"]:
            return
        sel_year = int(year_dd.value)
        qual = qual_dd.value
        today = date.today()

        y_start = START_DATE if sel_year == 1978 else date(sel_year, 1, 1)
        y_end = today if sel_year == today.year else date(sel_year, 12, 31)

        all_days = []
        cur = y_start
        while cur <= y_end:
            all_days.append(cur)
            cur += timedelta(days=1)

        total = len(all_days)
        if total == 0:
            return

        state["downloading"] = True
        state["cancel_year"] = False
        year_start_btn.disabled = True
        year_dd.disabled = True
        year_cancel_btn.visible = True
        year_progress.visible = True
        year_progress.value = 0
        year_status.value = f"{t('downloading_year')} {sel_year}: 0 / {total}"
        page.update()

        def worker():
            base_dir = get_writable_base_dir()
            target_dir = os.path.join(base_dir, str(sel_year))
            os.makedirs(target_dir, exist_ok=True)
            saved_count = 0

            for idx, d in enumerate(all_days, start=1):
                if state["cancel_year"]:
                    break
                d_str = d.strftime("%Y-%m-%d")
                file_path = os.path.join(target_dir, f"{d_str}.webp")

                if not os.path.exists(file_path):
                    url = f"https://garfield.land/{qual}/{d_str}"
                    try:
                        r = requests.get(url, timeout=15)
                        if r.status_code == 200:
                            with open(file_path, "wb") as f:
                                f.write(r.content)
                            saved_count += 1
                    except Exception:
                        pass
                    time.sleep(0.26)
                else:
                    saved_count += 1

                if idx % 3 == 0 or idx == total:
                    year_progress.value = idx / total
                    year_status.value = f"{t('downloading_year')} {sel_year}: {idx} / {total}"
                    page.update()

            state["downloading"] = False
            year_start_btn.disabled = False
            year_dd.disabled = False
            year_cancel_btn.visible = False
            if not state["cancel_year"]:
                year_progress.value = 1.0
                year_status.value = f"{t('year_done')} {sel_year} ({saved_count}/{total}) -> {target_dir}"
            page.update()

        threading.Thread(target=worker, daemon=True).start()

    year_start_btn.on_click = run_year_download
    year_cancel_btn.on_click = cancel_year_download
    year_close_btn.on_click = close_year_dialog

    year_dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text(weight=ft.FontWeight.BOLD),
        content=ft.Column([year_dd, year_progress, year_status], tight=True, spacing=12),
        actions=[year_cancel_btn, year_start_btn, year_close_btn],
    )
    page.overlay.append(year_dialog)

    def open_year_dialog(e):
        year_dd.value = str(state["date"].year)
        year_progress.visible = False
        year_progress.value = 0
        year_status.value = ""
        year_dialog.open = True
        page.update()

    prev_btn = ft.Button(on_click=lambda e: step_day(-1))
    rnd_btn = ft.Button(on_click=lambda e: pick_random(), bgcolor=ft.Colors.ORANGE_700, color=ft.Colors.WHITE)
    next_btn = ft.Button(on_click=lambda e: step_day(1))
    today_btn = ft.OutlinedButton(on_click=lambda e: jump_today_or_latest())
    dl_btn = ft.Button(on_click=lambda e: download_current(), bgcolor=ft.Colors.GREEN_700, color=ft.Colors.WHITE)
    year_btn = ft.OutlinedButton(on_click=open_year_dialog)

    search_section = ft.Column(spacing=8)
    search_header = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    search_input = ft.TextField(expand=True)
    search_btn = ft.Button(on_click=lambda e: do_search())
    results_col = ft.Column(spacing=4)
    search_section.controls = [search_header, ft.Row([search_input, search_btn]), results_col]

    def apply_language():
        title_txt.value = t("title")
        proto_switch.label = t("proto_toggle")
        prev_btn.content = t("prev")
        rnd_btn.content = t("random")
        next_btn.content = t("next")
        today_btn.content = t("latest_proto") if state["proto_mode"] else t("today")
        dl_btn.content = t("download")
        year_btn.content = t("year_dl_btn")
        qual_dd.label = t("quality")
        if state["proto_mode"]:
            qual_dd.options[0].text = t("proto_orig")
            qual_dd.options[1].text = t("proto_restored")
            tap_hint_text.value = t("proto_hint")
        else:
            qual_dd.options[0].text = t("sd")
            qual_dd.options[1].text = t("hd")
            tap_hint_text.value = t("tap_date_hint")
        lang_dd.label = t("lang")
        search_header.value = t("search_header")
        search_input.label = t("search_hint")
        search_btn.content = t("search_btn")
        year_dialog.title.value = t("year_dlg_title")
        year_dd.label = t("year_label")
        year_start_btn.content = t("start_dl")
        year_cancel_btn.content = t("cancel")
        year_close_btn.content = t("close")

    def parse_proto_catalog(raw_json):
        items = []
        if isinstance(raw_json, list):
            entries = raw_json
        elif isinstance(raw_json, dict):
            entries = raw_json.get("comics") or raw_json.get("items") or raw_json.get("results") or []
            if not entries:
                for _, v in raw_json.items():
                    if isinstance(v, list):
                        entries.extend(v)
                    elif isinstance(v, dict):
                        entries.append(v)
        else:
            entries = []

        for entry in entries:
            if isinstance(entry, str):
                items.append({"id": entry, "date": entry, "variants": [{"id": entry, "image": f"/proto/{entry}.webp"}]})
            elif isinstance(entry, dict):
                item_id = str(entry.get("id") or entry.get("date") or "")
                item_date = str(entry.get("date") or item_id)
                variants = entry.get("variants") or []
                if not variants and item_id:
                    variants = [{"id": item_id, "image": entry.get("image") or f"/proto/{item_id}.webp", "note": entry.get("note", "")}]
                if item_id or variants:
                    items.append({"id": item_id, "date": item_date, "variants": variants, "note": entry.get("note", "")})
        return items

    def load_proto_catalog():
        if state["proto_catalog"]:
            update_proto_strip(state["proto_index"])
            return
        for endpoint in ("https://garfield.land/proto/index.json", "https://garfield.land/proto.json"):
            try:
                r = requests.get(endpoint, timeout=8)
                if r.status_code == 200:
                    parsed = parse_proto_catalog(r.json())
                    if parsed:
                        state["proto_catalog"] = parsed
                        state["proto_index"] = 0
                        update_proto_strip(0)
                        return
            except Exception:
                pass
        state["proto_catalog"] = [{"id": d, "date": d, "variants": v} for d, v in FALLBACK_PROTO_IDS]
        state["proto_index"] = 0
        update_proto_strip(0)

    def update_proto_strip(idx):
        catalog = state["proto_catalog"]
        if not catalog:
            return
        idx = idx % len(catalog)
        state["proto_index"] = idx
        item = catalog[idx]
        variants = item.get("variants", [])

        chosen = variants[0] if variants else {"id": item["id"], "image": f"/proto/{item['id']}.webp"}
        if qual_dd.value == "hd" and len(variants) > 1:
            chosen = variants[-1]

        img_path = chosen.get("image") or f"/proto/{chosen.get('id', item['id'])}.webp"
        if not img_path.startswith("http"):
            img_path = f"https://garfield.land{img_path if img_path.startswith('/') else '/' + img_path}"

        label_date = item.get("date") or item.get("id")
        date_text.value = f"📰 {label_date}  ({idx + 1}/{len(catalog)})"
        strip_img.src = img_path

        note = chosen.get("note") or item.get("note") or ""
        proto_note_text.value = note
        proto_note_text.visible = bool(note)
        status_text.value = ""
        page.update()

    def update_strip(new_d):
        today = date.today()
        if new_d < START_DATE:
            new_d = START_DATE
        elif new_d > today:
            new_d = today
        state["date"] = new_d
        d_str = new_d.strftime("%Y-%m-%d")
        date_text.value = f"{d_str} ({new_d.strftime('%A')}) 📅"
        strip_img.src = f"https://garfield.land/{qual_dd.value}/{d_str}"
        proto_note_text.visible = False
        status_text.value = ""
        page.update()

    def on_proto_toggle(e):
        state["proto_mode"] = bool(proto_switch.value)
        year_btn.visible = not state["proto_mode"]
        search_section.visible = not state["proto_mode"]
        apply_language()
        if state["proto_mode"]:
            load_proto_catalog()
        else:
            update_strip(state["date"])

    proto_switch.on_change = on_proto_toggle

    def step_day(delta):
        if state["proto_mode"]:
            update_proto_strip(state["proto_index"] + delta)
        else:
            update_strip(state["date"] + timedelta(days=delta))

    def pick_random():
        if state["proto_mode"]:
            if state["proto_catalog"]:
                update_proto_strip(random.randint(0, len(state["proto_catalog"]) - 1))
        else:
            today = date.today()
            offset = random.randint(0, (today - START_DATE).days)
            update_strip(START_DATE + timedelta(days=offset))

    def jump_today_or_latest():
        if state["proto_mode"]:
            if state["proto_catalog"]:
                update_proto_strip(len(state["proto_catalog"]) - 1)
        else:
            update_strip(date.today())

    def download_current():
        url = strip_img.src
        if not url:
            return
        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200:
                base_dir = get_writable_base_dir()
                if state["proto_mode"]:
                    target_dir = os.path.join(base_dir, "proto_jon")
                    filename = os.path.basename(url.split("?")[0]) or "proto_jon.webp"
                else:
                    target_dir = os.path.join(base_dir, state["date"].strftime("%Y"))
                    filename = f"{state['date'].strftime('%Y-%m-%d')}.webp"
                os.makedirs(target_dir, exist_ok=True)
                file_path = os.path.join(target_dir, filename)
                with open(file_path, "wb") as f:
                    f.write(r.content)
                status_text.color = ft.Colors.GREEN_400
                status_text.value = f"{t('saved_ok')}: {file_path}"
            else:
                status_text.color = ft.Colors.RED_400
                status_text.value = f"{t('save_err')} (HTTP {r.status_code})"
        except Exception as ex:
            status_text.color = ft.Colors.RED_400
            status_text.value = f"{t('save_err')}: {ex}"
        page.update()

    def do_search():
        q = (search_input.value or "").strip()
        if not q:
            return
        results_col.controls = [ft.Text(t("searching"), color=ft.Colors.GREY_400)]
        page.update()
        try:
            r = requests.get("https://garfield.land/search", params={"q": q, "limit": 15}, timeout=10)
            if r.status_code != 200:
                results_col.controls = [ft.Text(f"HTTP {r.status_code}", color=ft.Colors.RED_400)]
                page.update()
                return
            data = r.json().get("results", [])
            if not data:
                results_col.controls = [ft.Text(t("no_results"))]
            else:
                results_col.controls = [
                    ft.TextButton(
                        f"{item['date']} — {t('match')}: {round(item.get('similarity', 0) * 100, 1)}%",
                        on_click=lambda _, d=item["date"]: update_strip(date.fromisoformat(d)),
                    )
                    for item in data
                ]
        except Exception as ex:
            results_col.controls = [ft.Text(f"Error: {ex}", color=ft.Colors.RED_400)]
        page.update()

    def on_lang_change(e):
        state["lang"] = lang_dd.value
        apply_language()
        page.update()

    def on_qual_change(e):
        if state["proto_mode"]:
            update_proto_strip(state["proto_index"])
        else:
            update_strip(state["date"])

    lang_dd.on_select = on_lang_change
    qual_dd.on_select = on_qual_change
    search_input.on_submit = lambda e: do_search()

    apply_language()

    page.add(
        ft.SafeArea(
            content=ft.Container(
                padding=ft.Padding.symmetric(horizontal=16, vertical=12),
                content=ft.Column(
                    [
                        ft.Row([title_txt, lang_dd], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Row([proto_switch]),
                        ft.Row([prev_btn, rnd_btn, next_btn, today_btn], wrap=True),
                        ft.Row([qual_dd, dl_btn, year_btn], wrap=True),
                        date_btn,
                        proto_note_text,
                        status_text,
                        ft.Container(content=strip_img, bgcolor=ft.Colors.BLACK, padding=10, border_radius=12),
                        ft.Divider(),
                        search_section,
                    ],
                    scroll=ft.ScrollMode.AUTO,
                ),
            ),
            expand=True,
        )
    )

    update_strip(date.today())


ft.run(main)
