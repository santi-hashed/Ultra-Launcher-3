import os
import json
import glob
import subprocess
import webbrowser
import winreg
import customtkinter as ctk

# Configuración visual global
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class UltraLauncher(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Ultra Launcher")
        self.geometry("1200x720")
        self.minsize(950, 600)
        self.configure(fg_color="#09090b")

        self.all_games = []
        self.current_filter = "Todos"

        self._build_ui()
        self.refresh_library()

    def _build_ui(self):
        # Configurar cuadrícula principal (Barra lateral + Área principal)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- BARRA LATERAL ---
        self.sidebar = ctk.CTkFrame(self, width=230, corner_radius=0, fg_color="#121215")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="ULTRA LAUNCHER",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#818cf8"
        )
        self.logo_label.pack(pady=(28, 24), padx=20, anchor="w")

        # Sección Biblioteca
        ctk.CTkLabel(
            self.sidebar,
            text="BIBLIOTECA",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#71717a"
        ).pack(padx=20, pady=(0, 6), anchor="w")

        self.nav_buttons = {}
        for platform in ["Todos", "Steam", "Epic", "GOG"]:
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"  {platform}" if platform != "Todos" else "  Todos los juegos",
                anchor="w",
                height=38,
                corner_radius=8,
                fg_color="transparent",
                hover_color="#1f1f23",
                text_color="#d4d4d8",
                font=ctk.CTkFont(size=14),
                command=lambda p=platform: self.set_filter(p)
            )
            btn.pack(fill="x", padx=14, pady=3)
            self.nav_buttons[platform] = btn

        # Sección Tiendas
        ctk.CTkLabel(
            self.sidebar,
            text="TIENDAS OFICIALES",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#71717a"
        ).pack(padx=20, pady=(28, 6), anchor="w")

        stores = [
            ("Tienda Steam", "https://steampowered.com"),
            ("Tienda Epic Games", "https://epicgames.com"),
            ("Tienda GOG", "https://gog.com")
        ]
        for label, url in stores:
            ctk.CTkButton(
                self.sidebar,
                text=f"  ↗ {label}",
                anchor="w",
                height=36,
                corner_radius=8,
                fg_color="transparent",
                hover_color="#1f1f23",
                text_color="#38bdf8",
                font=ctk.CTkFont(size=13),
                command=lambda u=url: webbrowser.open(u)
            ).pack(fill="x", padx=14, pady=3)

        # --- ÁREA PRINCIPAL ---
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        self.main_area.grid_rowconfigure(1, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)

        # Barra superior (Título + Buscador)
        top_bar = ctk.CTkFrame(self.main_area, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        top_bar.grid_columnconfigure(0, weight=1)

        self.header_title = ctk.CTkLabel(
            top_bar,
            text="Todos los juegos",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#f4f4f5"
        )
        self.header_title.grid(row=0, column=0, sticky="w")

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.render_games())
        self.search_entry = ctk.CTkEntry(
            top_bar,
            placeholder_text="Buscar juego...",
            textvariable=self.search_var,
            width=260,
            height=36,
            corner_radius=18,
            fg_color="#18181b",
            border_color="#27272a"
        )
        self.search_entry.grid(row=0, column=1, sticky="e")

        # Cuadrícula desplazable de juegos
        self.scroll_frame = ctk.CTkScrollableFrame(
            self.main_area,
            fg_color="transparent",
            scrollbar_button_color="#27272a",
            scrollbar_button_hover_color="#3f3f46"
        )
        self.scroll_frame.grid(row=1, column=0, sticky="nsew")

    def set_filter(self, platform):
        self.current_filter = platform
        self.header_title.configure(
            text="Todos los juegos" if platform == "Todos" else f"Biblioteca {platform}"
        )
        for p, btn in self.nav_buttons.items():
            btn.configure(fg_color="#4f46e5" if p == platform else "transparent")
        self.render_games()

    def refresh_library(self):
        self.all_games = (
            self._scan_steam() +
            self._scan_epic() +
            self._scan_gog()
        )
        self.set_filter("Todos")

    def render_games(self):
        # Limpiar tarjetas actuales
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        query = self.search_var.get().lower()
        filtered = [
            g for g in self.all_games
            if (self.current_filter == "Todos" or g["platform"] == self.current_filter)
            and query in g["title"].lower()
        ]

        if not filtered:
            ctk.CTkLabel(
                self.scroll_frame,
                text="No se encontraron juegos instalados en esta sección.",
                text_color="#71717a",
                font=ctk.CTkFont(size=15)
            ).pack(pady=40)
            return

        # Distribuir en 4 columnas
        columns = 4
        for col in range(columns):
            self.scroll_frame.grid_columnconfigure(col, weight=1, uniform="cards")

        for idx, game in enumerate(filtered):
            row, col = divmod(idx, columns)
            self._create_game_card(game, row, col)

    def _create_game_card(self, game, row, col):
        card = ctk.CTkFrame(
            self.scroll_frame,
            fg_color="#141417",
            border_width=1,
            border_color="#27272a",
            corner_radius=12,
            height=175
        )
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
        card.grid_propagate(False)

        badge_colors = {"Steam": "#60a5fa", "Epic": "#a78bfa", "GOG": "#f472b6"}
        ctk.CTkLabel(
            card,
            text=game["platform"].upper(),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=badge_colors.get(game["platform"], "#818cf8")
        ).pack(anchor="w", padx=16, pady=(14, 4))

        ctk.CTkLabel(
            card,
            text=game["title"],
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#f4f4f5",
            wraplength=190,
            justify="left"
        ).pack(anchor="w", padx=16, pady=(0, 10))

        play_btn = ctk.CTkButton(
            card,
            text="▶ Jugar",
            height=32,
            corner_radius=8,
            fg_color="#27272a",
            hover_color="#4f46e5",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda cmd=game["launch_cmd"]: self.launch_game(cmd)
        )
        play_btn.pack(side="bottom", fill="x", padx=16, pady=14)

    def launch_game(self, cmd):
        try:
            subprocess.Popen(f'start "" "{cmd}"', shell=True)
        except Exception as e:
            print(f"Error al ejecutar {cmd}: {e}")

    # --- ESCÁNERES DE PLATAFORMAS ---
    def _scan_steam(self):
        games = []
        steam_path = r"C:\Program Files (x86)\Steam\steamapps"
        if not os.path.exists(steam_path):
            return games
        for acf in glob.glob(os.path.join(steam_path, "appmanifest_*.acf")):
            try:
                with open(acf, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                    appid = [l.split('"')[3] for l in content.splitlines() if '"appid"' in l][0]
                    name = [l.split('"')[3] for l in content.splitlines() if '"name"' in l][0]
                    games.append({
                        "title": name,
                        "platform": "Steam",
                        "launch_cmd": f"steam://rungameid/{appid}"
                    })
            except Exception:
                continue
        return games

    def _scan_epic(self):
        games = []
        manifests = r"C:\ProgramData\Epic\EpicGamesLauncher\Data\Manifests"
        if not os.path.exists(manifests):
            return games
        for item in glob.glob(os.path.join(manifests, "*.item")):
            try:
                with open(item, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if data.get("bIsApplication", False):
                        exe = os.path.join(data["InstallLocation"], data["LaunchExecutable"])
                        games.append({
                            "title": data["DisplayName"],
                            "platform": "Epic",
                            "launch_cmd": exe
                        })
            except Exception:
                continue
        return games
    def _scan_gog(self):
        games = []
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\GOG.com\Games")
            for i in range(winreg.QueryInfoKey(key)[0]):
                sub_name = winreg.EnumKey(key, i)
                sub = winreg.OpenKey(key, sub_name)
                name, _ = winreg.QueryValueEx(sub, "gameName")
                exe, _ = winreg.QueryValueEx(sub, "exe")
                games.append({
                    "title": name,
                    "platform": "GOG",
                    "launch_cmd": exe
                })
        except Exception:
            pass
        return games


if __name__ == "__main__":
    app = UltraLauncher()
    app.mainloop()
