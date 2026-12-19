import random
from datetime import date, timedelta
import requests
import flet as ft

START_DATE = date(1978, 6, 19)

def main(page: ft.Page):
    page.title = "Garfield Archief"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO

    current_date = [date.today()]
    qual_dd = ft.Dropdown(
        label="Kwaliteit",
        value="sd",
        width=150,
        options=[
            ft.dropdown.Option("sd", "SD (Origineel)"),
            ft.dropdown.Option("hd", "HD (Opgeschaald)"),
        ],
    )

    date_text = ft.Text(size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_400)
    strip_img = ft.Image(src="", fit=ft.BoxFit.CONTAIN, border_radius=8)
    search_input = ft.TextField(label="Zoeken (bijv. lasagna, odie, monday...)", expand=True)
    results_col = ft.Column(spacing=4)

    def update_strip(new_d):
        today = date.today()
        if new_d < START_DATE:
            new_d = START_DATE
        elif new_d > today:
            new_d = today
        current_date[0] = new_d
        d_str = new_d.strftime("%Y-%m-%d")
        date_text.value = f"{d_str} ({new_d.strftime('%A')})"
        strip_img.src = f"https://garfield.land/{qual_dd.value}/{d_str}"
        page.update()

    def step_day(delta):
        update_strip(current_date[0] + timedelta(days=delta))

    def pick_random(e):
        today = date.today()
        offset = random.randint(0, (today - START_DATE).days)
        update_strip(START_DATE + timedelta(days=offset))

    def do_search(e):
        q = (search_input.value or "").strip()
        if not q:
            return
        results_col.controls = [ft.Text("Zoeken...", color=ft.Colors.GREY_400)]
        page.update()
        try:
            r = requests.get(
                "https://garfield.land",
                params={"q": q, "limit": 15},
                timeout=10,
            )
            data = r.json().get("results", [])
            if not data:
                results_col.controls = [ft.Text("Geen strips gevonden.")]
            else:
                results_col.controls = [
                    ft.TextButton(
                        f"{item['date']} — match: {round(item.get('similarity', 0) * 100, 1)}%",
                        on_click=lambda _, d=item["date"]: update_strip(date.fromisoformat(d)),
                    )
                    for item in data
                ]
        except Exception as ex:
            results_col.controls = [ft.Text(f"Fout: {ex}", color=ft.Colors.RED_400)]
        page.update()

    qual_dd.on_select = lambda e: update_strip(current_date[0])
    search_input.on_submit = do_search

    page.add(
        ft.Text("🐱 Garfield Archief", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.ORANGE_400),
        ft.Row(
            [
                ft.Button("◀ Vorige", on_click=lambda e: step_day(-1)),
                ft.Button("🎲 Random", on_click=pick_random, bgcolor=ft.Colors.ORANGE_700, color=ft.Colors.WHITE),
                ft.Button("Volgende ▶", on_click=lambda e: step_day(1)),
                ft.OutlinedButton("Vandaag", on_click=lambda e: update_strip(date.today())),
                qual_dd,
            ],
            wrap=True,
        ),
        date_text,
        ft.Container(content=strip_img, bgcolor=ft.Colors.BLACK, padding=10, border_radius=12),
        ft.Divider(),
        ft.Text("🔍 Zoeken in Archief", size=18, weight=ft.FontWeight.BOLD),
        ft.Row([search_input, ft.Button("Zoeken", on_click=do_search)]),
        results_col,
    )

    update_strip(date.today())

ft.run(main)
