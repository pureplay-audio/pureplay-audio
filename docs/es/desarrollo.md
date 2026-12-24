# Desarrollo

[English](../en/development.md) · [Volver al inicio](../../README.md)

## Preparar el entorno

Hace falta Python de 64 bits, versión 3.12 o posterior. Las pruebas automáticas usan 3.12.

```
git clone https://github.com/pureplay-audio/pureplay-audio
cd pureplay-audio
python -m venv .venv
```

Activá el entorno con `.venv\Scripts\activate` en Windows o `source .venv/bin/activate` en Linux
y macOS. Después:

```
pip install -e .[dev]
pureplay-ventana
```

En Linux también hacen falta PortAudio y las bibliotecas gráficas de Qt. En Ubuntu 24.04:

```
sudo apt install libportaudio2 libegl1 libgl1 libxkbcommon0 libdbus-1-3 libfontconfig1 libxcb-cursor0
```

Las dependencias tienen versión exacta en `pyproject.toml`: son las que se usaron para validar
el motor. Cambiar una exige repetir las pruebas, incluidas las de los modelos reales.

## Línea de comandos

Usa el mismo motor y la misma biblioteca que la ventana.

| Comando | Qué hace |
| --- | --- |
| `pureplay perfiles` | lista los modelos y los perfiles de cada uno |
| `pureplay bajar-modelos` | muestra las condiciones de uso y baja los dos modelos, **sin pedir confirmación** |
| `pureplay separar tema.mp3` | separa la canción y la guarda en la biblioteca |
| `pureplay exportar tema.mp3 --perfil bass` | exporta un perfil a WAV |

A diferencia de la ventana, `separar` y `exportar` no bajan los modelos: corré antes
`bajar-modelos`. Al usarlos aceptás las mismas condiciones, que están en el
[README](../../README.md#licencia).

`exportar` pide un perfil o una mezcla propia, no las dos cosas:

```
pureplay exportar tema.mp3 --perfil todos
pureplay exportar tema.mp3 --perfil trio --modelo htdemucs_6s
pureplay exportar tema.mp3 --silenciar vocals bass --volumen other=0.5
```

| Opción | Valores |
| --- | --- |
| `--modelo` | `htdemucs` (4 pistas, por defecto) o `htdemucs_6s` (6 pistas) |
| `--perfil` | `vocals`, `bass`, `drums`, `other`, `guitar`, `piano`, `groove`, `karaoke`, `trio` o `todos` |
| `--silenciar`, `--solo` | una o más pistas |
| `--volumen` | `pista=valor`, de 0 a 2; 1 es el volumen original |
| `--salida` | carpeta de destino; por defecto, `output` |
| `--biblioteca` | otra carpeta para las canciones separadas |

`guitar`, `piano` y `trio` necesitan `--modelo htdemucs_6s`. Los perfiles de un instrumento
generan dos archivos: la pista sola y la canción sin ella.

El programa devuelve 0 si salió bien, 1 si hubo un error esperable, 2 si los argumentos no son
válidos y 130 si se canceló.

### Variables de entorno

| Variable | Para qué |
| --- | --- |
| `PUREPLAY_DATA` | usar otra carpeta de datos, por ejemplo para no mezclar pruebas con tus canciones |
| `PUREPLAY_FFMPEG` | ruta de ffmpeg, si no está en el `PATH` |

Sin `PUREPLAY_DATA`, los datos van a `%LOCALAPPDATA%\PurePlay` en Windows,
`~/Library/Application Support/PurePlay` en macOS y `~/.local/share/PurePlay` en Linux.

## Pruebas

```
pytest
```

- La mayoría usa un modelo chico sin entrenar. Comprueba el recorrido completo, no la calidad
  del sonido.
- La red está bloqueada: si el código intenta conectarse, la prueba falla.
- Las pruebas marcadas `model` usan los modelos reales y se saltean si no están descargados.
  Para incluirlas, corré antes `pureplay bajar-modelos`.
- La de M4A se saltea si no hay ffmpeg.

La calidad de la separación y el sonido de la reproducción no tienen prueba automática. Hay que
escucharlos.

## Armar el instalador

Hace falta Windows y [Inno Setup 6](https://jrsoftware.org/isinfo.php), con `ISCC` en el `PATH`.

```
pip install -e .[dev,package]
pyinstaller --noconfirm packaging/pureplay.spec
ISCC /DVersion=2.0.0.dev4 packaging\instalador.iss
```

PyInstaller arma la carpeta `dist\PurePlay Audio` e Inno Setup la convierte en
`dist\PurePlay-Audio-Setup.exe`. Reemplazá la versión por la de `pyproject.toml`.

Se distribuye como carpeta y no como un único `.exe` para que las bibliotecas LGPL queden como
archivos reemplazables. El detalle está en
[THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

### Qué se comprueba en GitHub Actions

`.github/workflows/windows.yml` corre en cada pull request y en cada push a
`main` o a una rama `etapa-*`. Primero corre las pruebas y arma el instalador. Después, en otra
máquina:

1. instala sin permisos de administrador;
2. separa una canción sintética, bajando los modelos;
3. repite la separación con la red bloqueada para el programa;
4. instala encima y desinstala, y comprueba que las canciones sigan.

Para hacer la prueba del paquete a mano:

```
"PurePlay Audio.exe" --autoprueba cancion.wav carpeta-de-resultados
```

Deja capturas y un `resultado.txt`. Baja los modelos sin preguntar.

## Publicar una versión

1. Actualizá la versión en `pyproject.toml` y en `src/pureplay/__init__.py`. Tienen que coincidir.
2. Completá [CHANGELOG.md](../../CHANGELOG.md), en los dos idiomas.
3. Comprobá que GitHub Actions haya terminado bien.
4. Instalá el resultado en una computadora real y escuchá una canción de principio a fin.
5. Creá la versión en GitHub con el instalador adjunto, sin cambiarle el nombre porque la web lo
   enlaza, y su SHA-256
   (`certutil -hashfile PurePlay-Audio-Setup.exe SHA256`). La etiqueta tiene que ser `v` y el
   número, como `v2.0.0`, y no puede ser un borrador ni una versión preliminar: si no, la app no
   avisa.

Para la 2.0 se fijaron además estas condiciones: una canción de 4 minutos se separa en menos de
10 en un equipo de 8 GB, la app funciona sin internet después de bajar los modelos, tres músicos
logran practicar sin ayuda y no falla ninguna prueba.

## Código de la v1.0

`legacy/` conserva el script y la configuración de PyInstaller de la v1.0 como referencia. No se
usan ni se mantienen.
