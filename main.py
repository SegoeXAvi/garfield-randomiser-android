import os
import time
import random
import threading
from datetime import date, datetime, timedelta
import requests
import flet as ft

START_DATE = date(1978, 6, 19)

def get_save_dir():
    for candidate in ["/sdcard/DCIM/garfield_comics", "/sdcard/Pictures/garfield_comics"]:
        try:
            os.makedirs(candidate, exist_ok=True)
            test_file = os.path.join(candidate, ".write_test")
            with open(test_file, "w") as f:
                f.write("ok")
            os.remove(test_file)
            return candidate
        except Exception:
            continue
    return "/sdcard/DCIM/garfield_comics"

LANGS = {
    "en": {
        "title": "🐱 Garfield Archive",
        "prev": "◀ Prev",
        "random": "🎲 Random",
        "next": "Next ▶",
        "today": "Today",
        "download": "⬇ Save",
        "year_dl_btn": "📦 Download Year",
        "quality": "Quality",
        "sd": "SD (Original)",
        "hd": "HD (Upscaled)",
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
        "prev": "◀ Vorige",
        "random": "🎲 Random",
        "next": "Volgende ▶",
        "today": "Vandaag",
        "download": "⬇ Opslaan",
        "year_dl_btn": "📦 Jaar Downloaden",
        "quality": "Kwaliteit",
        "sd": "SD (Origineel)",
        "hd": "HD (Opgeschaald)",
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

def main(page: ft.Page):
    page.title = "Garfield Archive"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0

    state = {"date": date.today(), "lang": "en", "cancel_year": False, "downloading": False}
    t = lambda key: LANGS[state["lang"]][key]

    title_txt = ft.Text(size=21, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_400)
    date_text = ft.Text(size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_400)
    tap_hint_text = ft.Text(size=11, color=ft.Colors.GREY_400)
    status_text = ft.Text(size=13, color=ft.Colors.GREEN_400)
    strip_img = ft.Image(src="", fit=ft.BoxFit.CONTAIN, border_radius=8)

    lang_dd = ft.Dropdown(
        value="en",
        width=105,
        dense=True,
        options=[
            ft.dropdown.Option("en", "EN"),
            ft.dropdown.Option("nl", "NL"),
        ],
    )

    qual_dd = ft.Dropdown(
        value="sd",
        width=185,
        options=[
            ft.dropdown.Option("sd", "SD (Original)"),
            ft.dropdown.Option("hd", "HD (Upscaled)"),
        ],
    )
    def on_date_picked(e):
        if e.control.value:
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
            base_dir = get_save_dir()
            target_dir = os.path.join(base_dir, str(sel_year))
            try:
                os.makedirs(target_dir, exist_ok=True)
            except Exception as ex:
                state["downloading"] = False
                year_start_btn.disabled = False
                year_dd.disabled = False
                year_cancel_btn.visible = False
                year_status.value = f"{t('save_err')}: {ex}"
                page.update()
                return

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
        content=ft.Column(
            [
                year_dd,
                year_progress,
                year_status,
            ],
            tight=True,
            spacing=12,
        ),
        actions=[
            year_cancel_btn,
            year_start_btn,
            year_close_btn,
        ],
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
    today_btn = ft.OutlinedButton(on_click=lambda e: update_strip(date.today()))
    dl_btn = ft.Button(on_click=lambda e: download_current(), bgcolor=ft.Colors.GREEN_700, color=ft.Colors.WHITE)
    year_btn = ft.OutlinedButton(on_click=open_year_dialog)

    search_header = ft.Text(size=18, weight=ft.FontWeight.BOLD)
    search_input = ft.TextField(expand=True)
    search_btn = ft.Button(on_click=lambda e: do_search())
    results_col = ft.Column(spacing=4)

    def apply_language():
        title_txt.value = t("title")
        prev_btn.content = t("prev")
        rnd_btn.content = t("random")
        next_btn.content = t("next")
        today_btn.content = t("today")
        dl_btn.content = t("download")
        year_btn.content = t("year_dl_btn")
        qual_dd.label = t("quality")
        qual_dd.options[0].text = t("sd")
        qual_dd.options[1].text = t("hd")
        lang_dd.label = t("lang")
        tap_hint_text.value = t("tap_date_hint")
        search_header.value = t("search_header")
        search_input.label = t("search_hint")
        search_btn.content = t("search_btn")
        year_dialog.title.value = t("year_dlg_title")
        year_dd.label = t("year_label")
        year_start_btn.content = t("start_dl")
        year_cancel_btn.content = t("cancel")
        year_close_btn.content = t("close")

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
        status_text.value = ""
        page.update()

    def step_day(delta):
        update_strip(state["date"] + timedelta(days=delta))

    def pick_random():
        today = date.today()
        offset = random.randint(0, (today - START_DATE).days)
        update_strip(START_DATE + timedelta(days=offset))

    def download_current():
        d_str = state["date"].strftime("%Y-%m-%d")
        year_str = state["date"].strftime("%Y")
        qual = qual_dd.value
        url = f"https://garfield.land/{qual}/{d_str}"
        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200:
                base_dir = get_save_dir()
                target_dir = os.path.join(base_dir, year_str)
                os.makedirs(target_dir, exist_ok=True)
                file_path = os.path.join(target_dir, f"{d_str}.webp")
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

    lang_dd.on_select = on_lang_change
    qual_dd.on_select = lambda e: update_strip(state["date"])
    search_input.on_submit = lambda e: do_search()

    apply_language()

    page.add(
        ft.SafeArea(
            content=ft.Container(
                padding=ft.Padding.symmetric(horizontal=16, vertical=12),
                content=ft.Column(
                    [
                        ft.Row([title_txt, lang_dd], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Row([prev_btn, rnd_btn, next_btn, today_btn], wrap=True),
                        ft.Row([qual_dd, dl_btn, year_btn], wrap=True),
                        date_btn,
                        status_text,
                        ft.Container(content=strip_img, bgcolor=ft.Colors.BLACK, padding=10, border_radius=12),
                        ft.Divider(),
                        search_header,
                        ft.Row([search_input, search_btn]),
                        results_col,
                    ],
                    scroll=ft.ScrollMode.AUTO,
                ),
            ),
            expand=True,
        )
    )

    update_strip(date.today())

ft.run(main)
