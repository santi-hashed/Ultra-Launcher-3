import os
import json
import glob
import subprocess
import winreg


def scan_all_games():
    return scan_steam() + scan_epic() + scan_gog()


def launch_game(cmd):
    try:
        subprocess.Popen(f'start "" "{cmd}"', shell=True)
    except Exception as e:
        print(f"Error al iniciar {cmd}: {e}")


def scan_steam():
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


def scan_epic():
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


def scan_gog():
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
