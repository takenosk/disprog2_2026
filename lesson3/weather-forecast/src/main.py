import flet as ft
import httpx


def main(page: ft.Page):
    url = "https://www.jma.go.jp/bosai/common/const/area.json"

    response = httpx.get(url)
    data_json = response.json()

    print(data_json)


if __name__ == "__main__":
    ft.run(main)