import flet as ft
import httpx
from datetime import datetime, timedelta


def main(page: ft.Page):

    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#101827"
    page.padding = 20

    area_url = "https://www.jma.go.jp/bosai/common/const/area.json"

    response = httpx.get(area_url)
    response.raise_for_status()
    data_json = response.json()

    centers = data_json["centers"]
    offices = data_json["offices"]

    selected_text = ft.Text(
        "地域を選択してください",
        size=30,
        weight=ft.FontWeight.BOLD,
    )

    weather_text = ft.Text("", size=24)

    weather_image = ft.Image(
        src="",
        width=120,
        height=120,
        visible=False,
    )

    office_text = ft.Text(
        "",
        size=14,
        color="#BFDBFE",
    )

    rain_text = ft.Text("--", size=30)
    wind_text = ft.Text("--", size=18)
    wave_text = ft.Text("--", size=18)

    max_temp_text = ft.Text("--", size=26, color="#F87171")
    min_temp_text = ft.Text("--", size=26, color="#60A5FA")

    temp_text = ft.Row(
        controls=[
            ft.Column(
                controls=[
                    ft.Text("最高気温", size=14),
                    max_temp_text,
                ],
                expand=True,
            ),
            ft.Column(
                controls=[
                    ft.Text("最低気温", size=14),
                    min_temp_text,
                ],
                expand=True,
            ),
        ]
    )

    weather_card = ft.Container(
        bgcolor="#205A91",
        border_radius=20,
        padding=25,
        content=ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        selected_text,
                        weather_text,
                        office_text,
                    ],
                    spacing=15,
                    expand=True,
                ),
                weather_image,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    def create_card(title, icon, value):
        return ft.Container(
            bgcolor="#1E293B",
            border_radius=15,
            padding=20,
            height=160,
            expand=True,
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(icon, color="#7DD3FC"),
                            ft.Text(title, size=14),
                        ]
                    ),
                    value,
                ],
                spacing=10,
                scroll=ft.ScrollMode.AUTO,
            ),
        )

    detail_cards = ft.Column(
        controls=[
            ft.Row(
                controls=[
                    create_card(
                        "降水確率",
                        ft.Icons.WATER_DROP,
                        rain_text,
                    ),
                    create_card(
                        "風",
                        ft.Icons.AIR,
                        wind_text,
                    ),
                ],
                spacing=15,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            ft.Row(
                controls=[
                    create_card(
                        "波の高さ",
                        ft.Icons.WAVES,
                        wave_text,
                    ),
                    create_card(
                        "明日の気温",
                        ft.Icons.THERMOSTAT,
                        temp_text,
                    ),
                ],
                spacing=15,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
        ],
        spacing=15,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    weekly_row = ft.Row(
        scroll=ft.ScrollMode.AUTO,
        spacing=10,
    )

    weekly_card = ft.Container(
        bgcolor="#1E293B",
        border_radius=20,
        padding=20,
        content=ft.Column(
            controls=[
                ft.Text(
                    "週間天気予報",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                ),
                weekly_row,
            ],
            spacing=15,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )

    def create_weekly_card(date, code, high, low, pop):

        forecast_date = datetime.fromisoformat(date)

        weekdays = ["月", "火", "水", "木", "金", "土", "日"]

        day = forecast_date.strftime("%m/%d")
        weekday = weekdays[forecast_date.weekday()]

        icons = {
            "1": ft.Icons.WB_SUNNY,
            "2": ft.Icons.CLOUD,
            "3": ft.Icons.WATER_DROP,
            "4": ft.Icons.AC_UNIT,
        }

        weather_icon = icons.get(code[:1], ft.Icons.CLOUD)

        return ft.Container(
            width=100,
            bgcolor="#101827",
            border_radius=15,
            padding=15,
            content=ft.Column(
                controls=[
                    ft.Text(day, size=16),
                    ft.Text(weekday, size=14),
                    ft.Icon(weather_icon, size=40),
                    ft.Text(high, size=20, color="#F87171"),
                    ft.Text(low, size=20, color="#60A5FA"),
                    ft.Divider(),
                    ft.Text(pop, size=16),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
            ),
        )

    region_list = ft.Column(
        width=260,
        scroll=ft.ScrollMode.AUTO,
    )

    def select_area(e):

        area_code = e.control.data
        area_name = offices[area_code]["name"]

        forecast_url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{area_code}.json"

        try:
            forecast_response = httpx.get(
                forecast_url,
                timeout=10,
            )
            forecast_response.raise_for_status()
            forecast_json = forecast_response.json()

        except httpx.HTTPError:
            page.show_dialog(
                ft.SnackBar(
                    content=ft.Text(
                        f"{area_name}の天気予報を取得できませんでした"
                    ),
                    bgcolor="#DC2626",
                )
            )
            return

        weekly_data = forecast_json[1]["timeSeries"]

        weekly_weather = weekly_data[0]["areas"][0]
        weekly_temp = weekly_data[1]["areas"][0]

        weekly_dates = weekly_data[0]["timeDefines"]
        weekly_codes = weekly_weather["weatherCodes"]
        weekly_pops = weekly_weather["pops"]

        weekly_temp_dates = weekly_data[1]["timeDefines"]
        weekly_max = weekly_temp["tempsMax"]
        weekly_min = weekly_temp["tempsMin"]

        weather_data = forecast_json[0]["timeSeries"][0]
        areas = weather_data["areas"]

        weather = areas[0]["weathers"][0]
        weather_code = areas[0]["weatherCodes"][0]

        wind = areas[0]["winds"][0]
        wave = areas[0].get("waves", ["情報なし"])[0]

        rain_data = forecast_json[0]["timeSeries"][1]
        rain = rain_data["areas"][0]["pops"][0]

        temp_data = forecast_json[0]["timeSeries"][2]
        temps = temp_data["areas"][0]["temps"]
        temp_times = temp_data["timeDefines"]

        tomorrow = (
            datetime.fromisoformat(forecast_json[0]["reportDatetime"])
            + timedelta(days=1)
        ).date()

        max_temp = "情報なし"
        min_temp = "情報なし"

        for time, temp in zip(temp_times, temps):
            forecast_time = datetime.fromisoformat(time)

            if forecast_time.date() == tomorrow and temp:
                if forecast_time.hour == 0:
                    min_temp = f"{temp}℃"
                elif forecast_time.hour == 9:
                    max_temp = f"{temp}℃"

        image_url = f"https://www.jma.go.jp/bosai/forecast/img/{weather_code}.svg"

        selected_text.value = area_name
        weather_text.value = weather
        weather_image.src = image_url
        weather_image.visible = True

        office_text.value = forecast_json[0]["publishingOffice"]

        rain_text.value = f"{rain}%" if rain else "情報なし"
        wind_text.value = wind
        wave_text.value = wave

        max_temp_text.value = max_temp
        min_temp_text.value = min_temp

        weekly_row.controls.clear()

        weekly_temperatures = {
            datetime.fromisoformat(date).date(): (high, low)
            for date, high, low in zip(
                weekly_temp_dates,
                weekly_max,
                weekly_min,
            )
        }

        for date, code, pop in zip(
            weekly_dates,
            weekly_codes,
            weekly_pops,
        ):

            forecast_date = datetime.fromisoformat(date).date()

            high, low = weekly_temperatures.get(
                forecast_date, ("", "")
            )

            high = f"{high}℃" if high else "--"
            low = f"{low}℃" if low else "--"
            pop = f"{pop}%" if pop else "--"

            if forecast_date == tomorrow:
                if high == "--":
                    high = max_temp

                if low == "--":
                    low = min_temp

            weekly_row.controls.append(
                create_weekly_card(
                    date,
                    code,
                    high,
                    low,
                    pop,
                )
            )

        page.update()

    for center_code, center in centers.items():

        office_tiles = []

        for office_code in center["children"]:

            office_name = offices[office_code]["name"]

            office_tiles.append(
                ft.ListTile(
                    title=ft.Text(office_name),
                    data=office_code,
                    on_click=select_area,
                )
            )

        region_list.controls.append(
            ft.ExpansionTile(
                title=ft.Text(center["name"]),
                controls=office_tiles,
            )
        )

    page.add(
        ft.Row(
            controls=[
                region_list,
                ft.VerticalDivider(width=1),
                ft.Column(
                    controls=[
                        weather_card,
                        detail_cards,
                        weekly_card,
                    ],
                    expand=True,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=15,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
            ],
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )
    )


ft.run(main)
