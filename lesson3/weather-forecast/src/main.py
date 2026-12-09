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
        content=ft.Column(
            controls=[
                selected_text,
                weather_image,
                weather_text,
                office_text,
            ],
            spacing=15,
        ),
    )

    def create_card(title, icon, value):
        return ft.Container(
            bgcolor="#1E293B",
            border_radius=15,
            padding=20,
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
                ]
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
                ]
            ),
        ],
        spacing=15,
    )

    region_list = ft.Column(
        width=260,
        scroll=ft.ScrollMode.AUTO,
    )

    def select_area(e):

        area_code = e.control.data
        area_name = offices[area_code]["name"]

        forecast_url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{area_code}.json"

        forecast_response = httpx.get(forecast_url)
        forecast_response.raise_for_status()
        forecast_json = forecast_response.json()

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

        print("風:", wind)
        print("波:", wave)
        print("降水確率:", rain)
        print("最高気温:", max_temp)
        print("最低気温:", min_temp)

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
                    ],
                    expand=True,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=15,
                ),
            ],
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )
    )


ft.run(main)
