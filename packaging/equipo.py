"""Prueba el programa instalado como si la PC tuviera menos memoria y menos procesador.

Uso (en Windows): python equipo.py PROGRAMA CANCION.wav CARPETA --memoria 8 --hilos 2

Bloquea en la memoria física lo que sobra, así Windows tiene que arreglarse con el resto,
y limita los hilos antes de abrir el programa. No imita un procesador ni un disco más lentos.
"""

import argparse
import ctypes
import subprocess
import time
import wave
from ctypes import wintypes
from pathlib import Path

GB = 2**30
SIZE = ctypes.c_size_t
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetCurrentProcess.restype = wintypes.HANDLE
kernel.SetProcessWorkingSetSizeEx.argtypes = [wintypes.HANDLE, SIZE, SIZE, wintypes.DWORD]
kernel.SetProcessAffinityMask.argtypes = [wintypes.HANDLE, SIZE]
kernel.VirtualAlloc.argtypes = [wintypes.LPVOID, SIZE, wintypes.DWORD, wintypes.DWORD]
kernel.VirtualAlloc.restype = wintypes.LPVOID
kernel.VirtualLock.argtypes = [wintypes.LPVOID, SIZE]


class Memory(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("load", wintypes.DWORD),
                *((n, ctypes.c_ulonglong) for n in (
                    "total", "available", "commit_limit", "commit_free", "a", "b", "c"))]


class Counters(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("faults", wintypes.DWORD),
                *((n, SIZE) for n in ("peak_ram", "ram", "a", "b", "c", "d", "commit",
                                      "peak_commit"))]


kernel.K32GetProcessMemoryInfo.argtypes = [
    wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]


def check(ok):
    if not ok:
        raise ctypes.WinError(ctypes.get_last_error())
    return ok


def memory() -> Memory:
    status = Memory(size=ctypes.sizeof(Memory))
    check(kernel.GlobalMemoryStatusEx(ctypes.byref(status)))
    return status


def lock(amount: int) -> None:
    """Ocupa memoria física que nadie más puede usar ni mandar al disco."""
    me = kernel.GetCurrentProcess()
    hard_minimum, soft_maximum = 1, 8
    check(kernel.SetProcessWorkingSetSizeEx(
        me, amount + GB // 4, amount + GB // 2, hard_minimum | soft_maximum))
    for start in range(0, amount, GB // 4):
        size = min(GB // 4, amount - start)
        block = check(kernel.VirtualAlloc(None, size, 0x3000, 4))
        check(kernel.VirtualLock(block, size))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("program", type=Path)
    parser.add_argument("song", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--memoria", type=float, required=True, help="GB en total")
    parser.add_argument("--ocupado", type=float, default=0, help="GB que usan otros programas")
    parser.add_argument("--hilos", type=int, required=True)
    args = parser.parse_args()

    song = args.out.with_suffix(".wav").resolve()  # 20 s repetidos hasta llegar a 4 minutos
    with wave.open(str(args.song)) as source, wave.open(str(song), "wb") as target:
        target.setparams(source.getparams())
        data = source.readframes(source.getnframes())
        for _ in range(12):
            target.writeframes(data)

    before = memory()
    extra = before.total - int((args.memoria - args.ocupado) * GB)
    if extra > GB // 4:
        lock(extra)
    check(kernel.SetProcessAffinityMask(kernel.GetCurrentProcess(), 2**args.hilos - 1))
    start = memory()
    print(f"Equipo: {args.memoria:g} GB, {args.ocupado:g} ocupados por otros programas, "
          f"{args.hilos} hilos")
    print(f"Memoria libre antes de abrir: {start.available / GB:.1f} GB "
          f"(límite con el archivo de paginación: {start.commit_free / GB:.1f} GB)", flush=True)

    process = subprocess.Popen([str(args.program), "--autoprueba", str(song),
                                str(args.out.resolve())])
    began, least, counters = time.monotonic(), start.available, Counters()
    counters.size = ctypes.sizeof(Counters)
    while process.poll() is None:
        least = min(least, memory().available)
        kernel.K32GetProcessMemoryInfo(int(process._handle), ctypes.byref(counters), counters.size)
        time.sleep(0.5)
    print(f"Terminó con código {process.returncode} en {time.monotonic() - began:.0f} s")
    print(f"PurePlay Audio: {counters.peak_ram / GB:.1f} GB en memoria y "
          f"{counters.peak_commit / GB:.1f} GB pedidos, como máximo")
    print(f"Memoria libre mínima en el equipo: {least / GB:.2f} GB")
    result = args.out / "resultado.txt"
    print(result.read_text("utf-8") if result.exists() else "Se cerró sin dejar resultado")
    raise SystemExit(process.returncode)


if __name__ == "__main__":
    main()
