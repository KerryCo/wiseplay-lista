
import json
import os
import tempfile
import urllib.request
from pathlib import Path

# Lista original
SOURCE_URL = (
    "https://gist.githubusercontent.com/"
    "josepimba/042fb622544317bf2a8f82efc7cdc315/raw/eventos.w3u"
)

# URL pública de tu propia lista
OWN_URL = (
    "https://raw.githubusercontent.com/"
    "KerryCo/wiseplay-lista/main/eventos.w3u"
)

OUTPUT_FILE = Path("eventos.w3u")


def main():
    request = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "Wiseplay-List-Sync/1.0"}
    )

    # Descargar la lista original
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(
                f"Error HTTP al descargar la lista: {response.status}"
            )
        content = response.read().decode("utf-8-sig")

    # Validar JSON
    playlist = json.loads(content)

    if not isinstance(playlist, dict):
        raise ValueError("El contenido descargado no es un objeto JSON.")

    stations = playlist.get("stations")

    if not isinstance(stations, list) or not stations:
        raise ValueError("La lista no contiene estaciones válidas.")

    if not all(isinstance(station, dict) for station in stations):
        raise ValueError("La lista contiene estaciones con formato incorrecto.")

    # Cambiar la URL principal por la URL de tu propia lista
    playlist["url"] = OWN_URL

    # Eliminar completamente el campo telegram
    playlist.pop("telegram", None)

    # Preparar el JSON antes de sustituir el archivo existente
    new_content = (
        json.dumps(playlist, ensure_ascii=False, indent=2) + "\n"
    )

    # Escritura temporal y sustitución atómica:
    # si algo falla, se conserva el archivo anterior.
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=OUTPUT_FILE.parent,
            delete=False
        ) as temp_file:
            temp_file.write(new_content)
            temp_file.flush()
            os.fsync(temp_file.fileno())
            temp_path = Path(temp_file.name)

        os.replace(temp_path, OUTPUT_FILE)
        temp_path = None

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()

    print(
        f"Lista actualizada correctamente. "
        f"Estaciones: {len(stations)}"
    )


if __name__ == "__main__":
    main()
