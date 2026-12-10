import flet as ft
highlight=ft.Colors.with_opacity(0.4, ft.Colors.AMBER_800)

def main(page: ft.Page):
    page.navigation_bar = ft.NavigationBar(
        indicator_color=highlight,
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.BOOK_ROUNDED, label="Collection"),
            ft.NavigationBarDestination(icon=ft.Icons.LIBRARY_MUSIC, label="Browse"),
            ft.NavigationBarDestination(icon=ft.Icons.SETTINGS, label="Settings")
        ]
    )
    page.add(
        ft.SafeArea(
            content=ft.Column(
                controls=[
                    ft.Button(content="Local",
                              bgcolor={
                            ft.ControlState.HOVERED: ft.Colors.BLACK,
                            ft.ControlState.DEFAULT: ft.Colors.WHITE
                            }),
                    ft.Button(content="Disabled button", disabled=True),
                ]
            )
        ),
    )


if __name__ == "__main__":
    ft.run(main)