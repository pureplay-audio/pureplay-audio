# PyInstaller: arma una carpeta con "PurePlay Audio.exe". Uso: pyinstaller packaging/pureplay.spec
import shutil
import sys
from importlib.metadata import distributions
from pathlib import Path

HERE = Path(SPECPATH)
GUI = HERE.parent / "src" / "pureplay" / "gui"

# Archivos de desarrollo de torch: pesan y tienen rutas demasiado largas para Windows.
SKIP = ("torch/include/", "torch/share/", "torch/test/", "caffe2/")

a = Analysis(
    [str(HERE / "ventana.py")],
    pathex=[str(HERE.parent / "src")],
    datas=[(str(GUI / "fonts"), "pureplay/gui/fonts"), (str(GUI / "icon.ico"), "pureplay/gui")],
    # El archivo del modelo los pide por nombre al cargarse.
    hiddenimports=["demucs.htdemucs", "demucs.states", "demucs.apply",
                   "numpy.core.multiarray"],
    excludes=["tkinter", "matplotlib", "pytest", "IPython", "tensorboard"],
)


def wanted(entry):
    name = entry[0].replace("\\", "/")
    return not name.startswith(SKIP) and not name.endswith((".lib", ".h", ".hpp", ".cmake"))


a.datas = [e for e in a.datas if wanted(e)]
a.binaries = [e for e in a.binaries if wanted(e)]

exe = EXE(PYZ(a.pure), a.scripts, exclude_binaries=True, name="PurePlay Audio", console=False, upx=False,
          icon=str(GUI / "icon.ico"))
COLLECT(exe, a.binaries, a.datas, name="PurePlay Audio", upx=False)

# Licencias a la vista, junto al programa: un archivo por componente.
target = Path(DISTPATH) / "PurePlay Audio"
folder = target / "licenses"
shutil.copytree(HERE / "licenses", folder)
for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
    shutil.copy(HERE.parent / name, target)
for dist in distributions():
    texts = [
        f"===== {file} =====\n\n" + Path(dist.locate_file(file)).read_text("utf-8", "replace")
        for file in dist.files or ()
        if file.parts[0].endswith(".dist-info")
        and any(w in file.name.upper() for w in ("LICENSE", "LICENCE", "COPYING", "NOTICE"))
    ]
    if texts and dist.name != "pureplay":
        (folder / f"{dist.name}.txt").write_text("\n\n".join(texts), "utf-8")
shutil.copy(Path(sys.base_prefix) / "LICENSE.txt", folder / "Python.txt")
