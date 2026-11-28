
import json
import urllib.request
from pathlib import Path

SOURCE_URL = (
    "https://gist.githubusercontent.com/"
    "josepimba/042fb622544317bf2a8f82efc7cdc315/raw/eventos.w3u"
)

OUTPUT_FILE = Path("eventos.w3u")


def main():
    request = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "Wiseplay-List-Sync/1.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        content = response.read().decode("utf-8-sig")

    playlist = json.loads(content)

    if not isinstance(playlist, dict):
        raise ValueError("El contenido no es un objeto JSON.")

    if not isinstance(playlist.get("stations"), list):
        raise ValueError("No se encuentra el array stations.")

    # Sustituir únicamente el campo URL de la raíz.
    playlist["url"] = SOURCE_URL

    OUTPUT_FILE.write_text(
        json.dumps(playlist, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    print(f"Lista actualizada: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
