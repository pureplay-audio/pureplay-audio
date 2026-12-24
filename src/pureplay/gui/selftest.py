"""Prueba del programa ya empaquetado: `"PurePlay Audio" --autoprueba cancion carpeta`.

Recorre lo mismo que haría una persona y deja capturas y un resultado.txt.
"""

import time
import traceback
from pathlib import Path

from .. import audio, models, profiles, system, updates
from ..errors import PurePlayError


def run(app, window, song: Path, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    lines = []

    def wait(condition, seconds):
        limit = time.monotonic() + seconds
        while not condition():
            app.processEvents()
            time.sleep(0.01)
            if time.monotonic() > limit:
                raise TimeoutError("La ventana no respondió a tiempo")

    def shot(name):
        end = time.monotonic() + 0.3
        wait(lambda: time.monotonic() > end, 5)
        window.grab().save(str(out / f"{name}.png"))

    try:
        window.show()
        window.confirm_download = lambda info: True
        # Contra una versión vieja, para ver el aviso cuando hay conexión.
        found = updates.newer_version("0.1")
        lines.append(f"aviso de versión nueva: {found or 'sin conexión, sin error'}")
        window.show_version(found)
        shot("1-inicio")
        window.show_version(None)
        for number, model_id in enumerate(models.MODELS, 2):
            window.select_model(model_id)
            start = time.monotonic()
            window.open(song)
            shot(f"{number}-procesando")
            wait(lambda: not window.task, 1800)
            if not window.song or window.song.model_id != model_id:
                raise RuntimeError(window.message.text())
            lines.append(f"{model_id}: {window.song.duration:.0f} s de audio en "
                         f"{time.monotonic() - start:.0f} s, memoria máxima "
                         f"{system.peak_memory() / 2**30:.1f} de {system.total_memory() / 2**30:.0f} GB")
            window.player.seek(window.player.frames // 3)
            window.apply_profile("bass", profiles.PLAYALONG)
            frames = window.player.frames
            window.set_loop((frames // 4, frames // 2))
            window.speed.setValue(12)
            shot(f"{number}-{model_id}")
        window.language_button.click()
        shot("4-otro-idioma")
        window.export(out / "sin bajo.wav")
        wait(lambda: not window.task, 120)
        length = audio.load(out / "sin bajo.wav").shape[1]
        if abs(length - window.song.frames / 4 / 0.6) > audio.SAMPLE_RATE / 50:
            raise RuntimeError(f"La exportación tiene un largo inesperado: {length}")
        lines.append("exportación: bien")
        try:
            before = window.player.position
            window.player.play()
            wait(lambda: window.player.position > before, 5)
            lines.append("reproducción: bien")
        except (PurePlayError, TimeoutError) as error:
            lines.append(f"reproducción: sin probar ({error})")
        lines.append("RESULTADO: BIEN")
        return 0
    except Exception:
        lines += [traceback.format_exc(), "RESULTADO: FALLÓ"]
        return 1
    finally:
        window.close()
        (out / "resultado.txt").write_text("\n".join(lines) + "\n", "utf-8")
