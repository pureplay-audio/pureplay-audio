# PyInstaller: arma una carpeta con PurePlay.exe. Uso: pyinstaller packaging/pureplay.spec
import sys
from importlib.metadata import distributions
from pathlib import Path

HERE = Path(SPECPATH)

# Archivos de desarrollo de torch: pesan y tienen rutas demasiado largas para Windows.
SKIP = ("torch/include/", "torch/share/", "torch/test/", "caffe2/")

# Licencias de cada componente incluido.
licenses = []
for dist in distributions():
    for file in dist.files or ():
        parts = file.parts
        if parts[0].endswith(".dist-info") and any(
            word in file.name.upper() for word in ("LICENSE", "LICENCE", "COPYING", "NOTICE")
        ):
            licenses.append((str(dist.locate_file(file)), f"licenses/{dist.name}"))
python_license = Path(sys.base_prefix) / "LICENSE.txt"
if python_license.is_file():
    licenses.append((str(python_license), "licenses/Python"))

a = Analysis(
    [str(HERE / "ventana.py")],
    pathex=[str(HERE.parent / "src")],
    datas=licenses,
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

exe = EXE(PYZ(a.pure), a.scripts, exclude_binaries=True, name="PurePlay", console=False, upx=False)
COLLECT(exe, a.binaries, a.datas, name="PurePlay", upx=False)
