import flet as ft
import httpx


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.thema_mode = ft.ThemeMode.DARK

    url = "https://www.jma.go.jp/bosai/common/const/area.json"

    response = httpx.get(url)
    response.raise_for_status()
    data_json = response.json()

    centers = data_json["centers"]
    offices = data_json["offices"]

    selected_text = ft.Text(
        "地域を選択してください",
        size = 30
    )

    region_list = ft.Column(
        width=260,
        scroll= ft.ScrollMode.AUTO,
    )

    def select_area(e):
        area_code = e.control.data
        area_name = offices[area_code]["name"]

        print(area_code)
        print(area_name)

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
                tittle=ft.Text(center["name"]),
                controls=office_tiles,
            )
        )

    page.add(
        ft.Row(
            controls=[
                region_list,
                ft.VeriticalDivider(width=1),
                selected_text,
            ],
            ecpand=True,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )
    )
   

if __name__ == "__main__":
    ft.run(main)