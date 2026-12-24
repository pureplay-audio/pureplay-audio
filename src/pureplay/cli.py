"""Línea de comandos del motor."""

import argparse
import re
import sys
import time
from pathlib import Path

from . import audio, downloads, mixer, models, paths, profiles
from .errors import MixError, PurePlayError
from .library import Library


def safe_name(name: str) -> str:
    """Quita lo que Windows no acepta en un nombre, sin tocar acentos ni eñes."""
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", name).strip(" .") or "cancion"


def _volume(text: str) -> tuple[str, float]:
    name, _, value = text.partition("=")
    try:
        return name, float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"usá pista=volumen, por ejemplo bass=0.5 (no {text})")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pureplay", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("perfiles", help="lista modelos y perfiles")

    get = sub.add_parser("bajar-modelos", help="baja los modelos (única vez que usa internet)")
    get.add_argument("modelos", nargs="*", default=list(models.MODELS), metavar="MODELO")

    song = argparse.ArgumentParser(add_help=False)
    song.add_argument("cancion", type=Path)
    song.add_argument("--modelo", choices=models.MODELS, default="htdemucs")
    song.add_argument("--biblioteca", type=Path, default=paths.library_dir())
    sub.add_parser("separar", parents=[song], help="separa la canción y la guarda")

    export = sub.add_parser("exportar", parents=[song], help="exporta un perfil o una mezcla")
    export.add_argument("--perfil", help="uno de los perfiles, o 'todos'")
    export.add_argument("--silenciar", nargs="+", default=[], metavar="PISTA")
    export.add_argument("--solo", nargs="+", default=[], metavar="PISTA")
    export.add_argument("--volumen", nargs="+", default=[], type=_volume, metavar="PISTA=N")
    export.add_argument("--salida", type=Path, default=Path("output"))
    return parser


def _get_song(args):
    start = time.monotonic()

    def progress(done):
        print(f"\rSeparando... {done:4.0%}", end="", file=sys.stderr, flush=True)

    song = Library(args.biblioteca).get(args.cancion, args.modelo, on_progress=progress)
    print(file=sys.stderr)
    print(f"{song.title}: {len(song.stem_names)} pistas, {song.duration:.0f} s de audio, "
          f"listas en {time.monotonic() - start:.1f} s")
    return song


def _export(args) -> None:
    custom = args.silenciar or args.solo or args.volumen
    if bool(args.perfil) == bool(custom):
        raise MixError("Indicá un --perfil, o una mezcla con --silenciar, --solo o --volumen.")
    if args.perfil and args.perfil != "todos":
        profiles.get(args.perfil)  # avisa antes de separar

    stem_names = models.get_info(args.modelo).stems
    if custom:
        mixes = {"mezcla": mixer.Mix(dict(args.volumen), set(args.silenciar), set(args.solo))}
    else:
        chosen = (profiles.available(stem_names) if args.perfil == "todos"
                  else [profiles.get(args.perfil)])
        mixes = {f"{p.id}_{view}" if len(p.views) > 1 else p.id: p.mix(view)
                 for p in chosen for view in p.views}
    for mix in mixes.values():
        mix.gains(stem_names)

    song = _get_song(args)
    stems = song.load_stems()
    for label, mix in mixes.items():
        path = args.salida / f"{safe_name(args.cancion.stem)}_{label}.wav"
        gain = audio.save(path, mixer.render(stems, mix))
        print(path if gain == 1.0 else f"{path} (volumen al {gain:.0%} para que no sature)")


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "perfiles":
            for info in models.MODELS.values():
                ids = ", ".join(p.id for p in profiles.available(info.stems))
                print(f"{info.id} ({info.title}). {info.note}\n  Perfiles: {ids}")
        elif args.command == "bajar-modelos":
            print(models.TERMS)
            for model_id in args.modelos:
                if not models.is_installed(model_id):
                    downloads.download(model_id)
                print(f"{model_id}: listo")
        elif args.command == "separar":
            _get_song(args)
        else:
            _export(args)
    except PurePlayError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nCancelado.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
