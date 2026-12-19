import os
import random
from datetime import date, timedelta
import requests
import flet as ft

START_DATE = date(1978, 6, 19)
SAVE_DIR = "/sdcard/Download/garfield_comics"

LANGS = {
    "en": {
        "title": "🐱 Garfield Archive",
        "prev": "◀ Prev",
        "random": "🎲 Random",
        "next": "Next ▶",
        "today": "Today",
        "download": "⬇ Save Strip",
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
        "lang": "Language",
    },
    "nl": {
        "title": "🐱 Garfield Archief",
        "prev": "◀ Vorige",
        "random": "🎲 Random",
        "next": "Volgende ▶",
        "today": "Vandaag",
        "download": "⬇ Opslaan",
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
    },
}

def main(page: ft.Page):
    page.title = "Garfield Archive"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO

    state = {"date": date.today(), "lang": "en"}
    t = lambda key: LANGS[state["lang"]][key]

    title_txt = ft.Text(size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_400)
    date_text = ft.Text(size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_400)
    status_text = ft.Text(size=13, color=ft.Colors.GREEN_400)
    strip_img = ft.Image(src="", fit=ft.BoxFit.CONTAIN, border_radius=8)

    lang_dd = ft.Dropdown(
        value="en",
        width=130,
        options=[
            ft.dropdown.Option("en", "English"),
            ft.dropdown.Option("nl", "Nederlands"),
        ],
    )

    qual_dd = ft.Dropdown(
        value="sd",
        width=155,
        options=[
            ft.dropdown.Option("sd", "SD (Original)"),
            ft.dropdown.Option("hd", "HD (Upscaled)"),
        ],
    )

    prev_btn = ft.Button(on_click=lambda e: step_day(-1))
    rnd_btn = ft.Button(on_click=lambda e: pick_random(), bgcolor=ft.Colors.ORANGE_700, color=ft.Colors.WHITE)
    next_btn = ft.Button(on_click=lambda e: step_day(1))
    today_btn = ft.OutlinedButton(on_click=lambda e: update_strip(date.today()))
    dl_btn = ft.Button(on_click=lambda e: download_current(), bgcolor=ft.Colors.GREEN_700, color=ft.Colors.WHITE)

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
        qual_dd.label = t("quality")
        qual_dd.options[0].text = t("sd")
        qual_dd.options[1].text = t("hd")
        lang_dd.label = t("lang")
        search_header.value = t("search_header")
        search_input.label = t("search_hint")
        search_btn.content = t("search_btn")

    def update_strip(new_d):
        today = date.today()
        if new_d < START_DATE:
            new_d = START_DATE
        elif new_d > today:
            new_d = today
        state["date"] = new_d
        d_str = new_d.strftime("%Y-%m-%d")
        date_text.value = f"{d_str} ({new_d.strftime('%A')})"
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
                target_dir = os.path.join(SAVE_DIR, year_str)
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
        ft.Row([title_txt, lang_dd], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ft.Row([prev_btn, rnd_btn, next_btn, today_btn], wrap=True),
        ft.Row([qual_dd, dl_btn], wrap=True),
        date_text,
        status_text,
        ft.Container(content=strip_img, bgcolor=ft.Colors.BLACK, padding=10, border_radius=12),
        ft.Divider(),
        search_header,
        ft.Row([search_input, search_btn]),
        results_col,
    )

    update_strip(date.today())

ft.run(main)

