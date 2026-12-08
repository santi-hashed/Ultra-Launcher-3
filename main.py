import webbrowser
import customtkinter as ctk
from scanner import scan_all_games, launch_game
from social import SocialPanel

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class UltraLauncher(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Ultra Launcher")
        self.geometry("1380x780")
        self.minsize(1100, 650)
        self.configure(fg_color="#09090b")

        self.all_games = scan_all_games()
        self.current_filter = "Todos"
        self._build_ui()
        self.set_filter("Todos")

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Barra lateral izquierda
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#121215")
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar, text="ULTRA LAUNCHER", font=ctk.CTkFont(size=19, weight="bold"), text_color="#818cf8"
        ).pack(pady=(26, 22), padx=20, anchor="w")

        ctk.CTkLabel(sidebar, text="BIBLIOTECA", font=ctk.CTkFont(size=11, weight="bold"), text_color="#71717a").pack(padx=20, pady=(0, 6), anchor="w")

        self.nav_buttons = {}
        for plat in ["Todos", "Steam", "Epic", "GOG"]:
            btn = ctk.CTkButton(
                sidebar, text=f"  {plat}" if plat != "Todos" else "  Todos los juegos",
                anchor="w", height=38, corner_radius=8, fg_color="transparent", hover_color="#1f1f23",
                font=ctk.CTkFont(size=14), command=lambda p=plat: self.set_filter(p)
            )
            btn.pack(fill="x", padx=14, pady=3)
            self.nav_buttons[plat] = btn

        ctk.CTkLabel(sidebar, text="TIENDAS OFICIALES", font=ctk.CTkFont(size=11, weight="bold"), text_color="#71717a").pack(padx=20, pady=(26, 6), anchor="w")

        for label, url in [("Tienda Steam", "https://steampowered.com"), ("Tienda Epic", "https://epicgames.com"), ("Tienda GOG", "https://gog.com")]:
            ctk.CTkButton(
                sidebar, text=f"  ↗ {label}", anchor="w", height=36, corner_radius=8,
                fg_color="transparent", hover_color="#1f1f23", text_color="#38bdf8",
                font=ctk.CTkFont(size=13), command=lambda u=url: webbrowser.open(u)
            ).pack(fill="x", padx=14, pady=3)

        # Área central
        main_area = ctk.CTkFrame(self, fg_color="transparent")
        main_area.grid(row=0, column=1, sticky="nsew", padx=24, pady=24)
        main_area.grid_rowconfigure(1, weight=1)
        main_area.grid_columnconfigure(0, weight=1)

        top_bar = ctk.CTkFrame(main_area, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        top_bar.grid_columnconfigure(0, weight=1)

        self.header_title = ctk.CTkLabel(top_bar, text="Todos los juegos", font=ctk.CTkFont(size=24, weight="bold"))
        self.header_title.grid(row=0, column=0, sticky="w")

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.render_games())
        ctk.CTkEntry(
            top_bar, placeholder_text="Buscar juego...", textvariable=self.search_var,
            width=240, height=36, corner_radius=18, fg_color="#18181b", border_color="#27272a"
        ).grid(row=0, column=1, sticky="e")

        self.scroll_frame = ctk.CTkScrollableFrame(main_area, fg_color="transparent")
        self.scroll_frame.grid(row=1, column=0, sticky="nsew")

        # Panel derecho de Amigos y Chat
        self.social_panel = SocialPanel(self)
        self.social_panel.grid(row=0, column=2, sticky="nsew")

    def set_filter(self, platform):
        self.current_filter = platform
        self.header_title.configure(text="Todos los juegos" if platform == "Todos" else f"Biblioteca {platform}")
        for p, btn in self.nav_buttons.items():
            btn.configure(fg_color="#4f46e5" if p == platform else "transparent")
        self.render_games()

    def render_games(self):
        for w in self.scroll_frame.winfo_children():
            w.destroy()

        query = self.search_var.get().lower()
        filtered = [
            g for g in self.all_games
            if (self.current_filter == "Todos" or g["platform"] == self.current_filter) and query in g["title"].lower()
        ]

        if not filtered:
            ctk.CTkLabel(self.scroll_frame, text="No se encontraron juegos instalados.", text_color="#71717a", font=ctk.CTkFont(size=15)).pack(pady=40)
            return

        for col in range(3):
            self.scroll_frame.grid_columnconfigure(col, weight=1, uniform="cards")

        colors = {"Steam": "#60a5fa", "Epic": "#a78bfa", "GOG": "#f472b6"}
        for idx, game in enumerate(filtered):
            r, c = divmod(idx, 3)
            card = ctk.CTkFrame(self.scroll_frame, fg_color="#141417", border_width=1, border_color="#27272a", corner_radius=12, height=175)
            card.grid(row=r, column=c, padx=8, pady=8, sticky="nsew")
            card.grid_propagate(False)

            ctk.CTkLabel(card, text=game["platform"].upper(), font=ctk.CTkFont(size=11, weight="bold"), text_color=colors.get(game["platform"], "#818cf8")).pack(anchor="w", padx=16, pady=(14, 4))
            ctk.CTkLabel(card, text=game["title"], font=ctk.CTkFont(size=15, weight="bold"), wraplength=200, justify="left").pack(anchor="w", padx=16)
            ctk.CTkButton(
                card, text="▶ Jugar", height=32, corner_radius=8, fg_color="#27272a", hover_color="#4f46e5",
                font=ctk.CTkFont(size=13, weight="bold"), command=lambda cmd=game["launch_cmd"]: launch_game(cmd)
            ).pack(side="bottom", fill="x", padx=16, pady=14)


if __name__ == "__main__":
    app = UltraLauncher()
    app.mainloop()
