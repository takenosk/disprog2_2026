import flet as ft
import httpx


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#101827"
    page.padding = 20

    url = "https://www.jma.go.jp/bosai/common/const/area.json"

    response = httpx.get(url)
    response.raise_for_status()
    data_json = response.json()

    centers = data_json["centers"]
    offices = data_json["offices"]

    selected_text = ft.Text(
        "地域を選択してください",
        size = 30,
        weight= ft.FontWeight.BOLD,
    )

    weather_text = ft.Text(
        "",
        size = 24,
    )

    weather_image = ft.Image(
        src="",
        width=120,
        height=120,
        visible=False,
    )
    office_text = ft.Text(
        "",
        size= 14,
        color= "#BFDBFE"
    )

    region_list = ft.Column(
        width=260,
        scroll= ft.ScrollMode.AUTO,
    )

    weather_card = ft.Container(
        bgcolor = "#205A91",
        border_radius = 20,
        padding = 25,
        expand = True,
        content=ft.Column(
            controls=[
                selected_text,
                weather_image,
                weather_text,
                office_text,
            ],
            spacing = 15,
        )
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
        wave = areas[0].get("waves",["情報なし"])[0]
        rain_data = forecast_json[0]["timeSeries"][1]
        rain = rain_data["areas"][0]["pops"][0]
        rain_time = rain_data["timeDefines"][0]
        temp_data = forecast_json[0]["timeSeries"][2]
        temps = temp_data["areas"][0]["temps"]
        temp_times = temp_data["timeDefines"] 

        print("風:", wind)
        print("波:", wave)
        print("降水確率:", rain)
        print("降水確率の対象日時:", rain_time)
        print("気温:", temps)
        print("気温の対象日時:", temp_times)

        image_url = f"https://www.jma.go.jp/bosai/forecast/img/{weather_code}.svg"

        selected_text.value = area_name
        weather_text.value = weather
        weather_image.src = image_url
        weather_image.visible = True

        office_text.value = forecast_json[0]["publishingOffice"]

        page.update()


    for code, center in centers.items():

        office_tiles = []

        for office_code in center["children"]:
            office_name = offices[office_code]["name"]

            office_tiles.append(
                ft.ListTile(
                    title=ft.Text(office_name),
                    data=office_code,
                    on_click=select_area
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
                weather_card,
            ],
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )
    )
   

if __name__ == "__main__":
    ft.run(main)