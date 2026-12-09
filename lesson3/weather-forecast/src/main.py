import flet as ft
import httpx


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.thema_mode = ft.ThemeMode.DARK
    page.scroll = ft.ScrollMode.AUTO

    url = "https://www.jma.go.jp/bosai/common/const/area.json"

    response = httpx.get(url)
    response.raise_for_status()
    data_json = response.json()

    centers = data_json["centers"]
    offices = data_json["offices"]

    for code, center in centers.items():

        office_tiles = []

        for office_code in center["children"]:
            office_name = offices[office_code]["name"]

            office_tiles.append(
                ft.Listtile(
                    title=ft.Text(office_name)
                )
            )
        
        page.add(
            ft.ExpansionTile(
                title=ft.Text(center["name"]),
                controls=office_tiles,
            )
        )
    print(data_json.keys())


if __name__ == "__main__":
    ft.run(main)