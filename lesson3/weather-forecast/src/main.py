import flet as ft
import httpx
from datetime import datetime, timedelta


def main(page: ft.Page):

    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#101827"
    page.padding = 20

    area_url = "https://www.jma.go.jp/bosai/common/const/area.json"

    response = httpx.get(area_url, timeout=10)
    response.raise_for_status()
    data_json = response.json()

    centers = data_json["centers"]
    offices = data_json["offices"]

    forecast_codes = {
        "014030": "014100",
        "460040": "460100",
    }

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

    error_text = ft.Text(
        "",
        color="#F87171",
        visible=False,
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

    def get_weather_icon(code):

        icons = {
            "1": ft.Icons.WB_SUNNY,
            "2": ft.Icons.CLOUD,
            "3": ft.Icons.WATER_DROP,
            "4": ft.Icons.AC_UNIT,
        }

        return icons.get(code[:1], ft.Icons.HELP_OUTLINE)

    def create_weekly_card(date, code, high, low, pop):

        forecast_date = datetime.fromisoformat(date)

        weekdays = ["月", "火", "水", "木", "金", "土", "日"]

        day = forecast_date.strftime("%m/%d")
        weekday = weekdays[forecast_date.weekday()]

        return ft.Container(
            width=100,
            bgcolor="#101827",
            border_radius=15,
            padding=15,
            content=ft.Column(
                controls=[
                    ft.Text(day, size=16),
                    ft.Text(weekday, size=14),
                    ft.Icon(
                        get_weather_icon(code),
                        size=40,
                        color="#BFDBFE",
                    ),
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

    def find_series(series_list, key):

        for series in series_list:
            for area in series.get("areas", []):
                if key in area:
                    return series

        return {}

    def find_area(areas, codes, station_name=None, fallback=False):

        for area in areas:
            if area["area"]["code"] in codes:
                return area

        if station_name:
            for area in areas:
                if station_name == area["area"]["name"]:
                    return area

        if fallback and areas:
            return areas[0]

        return {}

    def first_value(data, key, default="情報なし"):

        values = data.get(key, [])

        if values and values[0] != "":
            return values[0]

        return default

    def select_area(e):

        area_code = e.control.data
        area_name = offices[area_code]["name"]

        forecast_code = forecast_codes.get(
            area_code,
            area_code,
        )

        forecast_url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{forecast_code}.json"

        error_text.visible = False

        try:

            forecast_response = httpx.get(
                forecast_url,
                timeout=10,
            )

            forecast_response.raise_for_status()
            forecast_json = forecast_response.json()

            short_series = forecast_json[0]["timeSeries"]

            weekly_series = []

            if len(forecast_json) > 1:
                weekly_series = forecast_json[1].get(
                    "timeSeries", []
                )

            target_codes = [
                area_code,
                *offices[area_code].get("children", []),
            ]

            weather_data = find_series(
                short_series,
                "weathers",
            )

            areas = weather_data.get("areas", [])

            selected_area = find_area(
                areas,
                target_codes,
            )

            if not selected_area:
                raise ValueError("対象地域の予報がありません")

            selected_code = selected_area["area"]["code"]

            weather = first_value(
                selected_area,
                "weathers",
            )

            weather_code = first_value(
                selected_area,
                "weatherCodes",
                "",
            )

            wind = first_value(
                selected_area,
                "winds",
            )

            wave = first_value(
                selected_area,
                "waves",
            )

            rain_data = find_series(
                short_series,
                "pops",
            )

            rain_area = find_area(
                rain_data.get("areas", []),
                [selected_code],
            )

            if not rain_area:
                rain_area = find_area(
                    rain_data.get("areas", []),
                    target_codes,
                )

            rain = first_value(
                rain_area,
                "pops",
                "",
            )

            station_names = {
                "014030": "帯広",
                "014100": "釧路",
                "460040": "名瀬",
                "460100": "鹿児島",
            }

            station_name = station_names.get(area_code)

            temp_data = find_series(
                short_series,
                "temps",
            )

            temp_area = find_area(
                temp_data.get("areas", []),
                target_codes,
                station_name=station_name,
                fallback=station_name is None,
            )

            temps = temp_area.get("temps", [])
            temp_times = temp_data.get("timeDefines", [])

            tomorrow = (
                datetime.fromisoformat(
                    forecast_json[0]["reportDatetime"]
                )
                + timedelta(days=1)
            ).date()

            max_temp = "--"
            min_temp = "--"

            for time, temp in zip(temp_times, temps):

                forecast_time = datetime.fromisoformat(time)

                if forecast_time.date() == tomorrow and temp:

                    if forecast_time.hour == 0:
                        min_temp = f"{temp}℃"

                    elif forecast_time.hour == 9:
                        max_temp = f"{temp}℃"

            weekly_weather_data = find_series(
                weekly_series,
                "weatherCodes",
            )

            weekly_weather = find_area(
                weekly_weather_data.get("areas", []),
                [selected_code, *target_codes],
            )

            weekly_temp_data = find_series(
                weekly_series,
                "tempsMax",
            )

            weekly_temp = find_area(
                weekly_temp_data.get("areas", []),
                target_codes,
                station_name=station_name,
                fallback=station_name is None,
            )

            weekly_dates = weekly_weather_data.get(
                "timeDefines", []
            )

            weekly_codes = weekly_weather.get(
                "weatherCodes", []
            )

            weekly_pops = weekly_weather.get(
                "pops", []
            )

            weekly_temp_dates = weekly_temp_data.get(
                "timeDefines", []
            )

            weekly_max = weekly_temp.get(
                "tempsMax", []
            )

            weekly_min = weekly_temp.get(
                "tempsMin", []
            )

            weekly_temperatures = {
                datetime.fromisoformat(date).date(): (high, low)
                for date, high, low in zip(
                    weekly_temp_dates,
                    weekly_max,
                    weekly_min,
                )
            }

            selected_text.value = area_name
            weather_text.value = weather

            weather_image.src = (
                f"https://www.jma.go.jp/bosai/forecast/img/{weather_code}.svg"
            )

            weather_image.visible = bool(weather_code)

            office_text.value = (
                f'{forecast_json[0]["publishingOffice"]}'
                f' / {selected_area["area"]["name"]}'
            )

            rain_text.value = (
                f"{rain}%" if rain else "情報なし"
            )

            wind_text.value = wind
            wave_text.value = wave

            max_temp_text.value = max_temp
            min_temp_text.value = min_temp

            weekly_row.controls.clear()

            for i, date in enumerate(weekly_dates):

                if i >= len(weekly_codes):
                    break

                code = weekly_codes[i]

                pop = (
                    weekly_pops[i]
                    if i < len(weekly_pops)
                    else ""
                )

                forecast_date = datetime.fromisoformat(
                    date
                ).date()

                high, low = weekly_temperatures.get(
                    forecast_date,
                    ("", ""),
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

            if not weekly_row.controls:

                weekly_row.controls.append(
                    ft.Text("週間天気予報の情報がありません")
                )

        except (
            httpx.HTTPError,
            KeyError,
            IndexError,
            ValueError,
            TypeError,
        ) as error:

            error_text.value = (
                f"{area_name}の天気予報を取得できませんでした"
            )

            error_text.visible = True

            print(error)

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
                        error_text,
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
