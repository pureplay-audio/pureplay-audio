# PurePlay Audio

Herramienta para escuchar en detalle cada instrumento de una canción, hecha para
músicos. Separa la canción en pistas y después permite silenciarlas, dejarlas
solas o cambiarles el volumen. La canción nunca sale de la computadora.

> **Estado: 2.0 en desarrollo.** Está hecho el motor (etapa 1). Faltan la ventana,
> la parte didáctica y el paquete de Windows. El código de la v1.0 está en `legacy/`
> y `docs/` todavía describe esa versión.

## Cómo funciona

1. [Demucs](https://github.com/adefossez/demucs) separa la canción **una sola vez** y
   las pistas quedan guardadas en una biblioteca.
2. Cada perfil es una forma de mezclar esas pistas, así que cambiar de perfil no
   vuelve a procesar la canción.

| Modelo | Pistas |
| --- | --- |
| `htdemucs` | voz, bajo, batería, otros |
| `htdemucs_6s` (experimental) | las anteriores, más guitarra y piano |

| Perfil | Qué se escucha |
| --- | --- |
| `vocals` `bass` `drums` `other` `guitar` `piano` | esa pista sola, o la canción sin ella |
| `groove` | batería y bajo |
| `karaoke` | todo menos la voz |
| `trio` | guitarra, bajo y batería |

`guitar`, `piano` y `trio` necesitan el modelo de 6 pistas.

## Preparación

Hace falta Python 3.11 o posterior.

```
pip install -e .[dev]
python tools/fetch_models.py
```

El segundo comando descarga los modelos a `models/` y es el único paso que usa
internet. El programa nunca descarga nada: si falta un modelo, avisa y se detiene.

Lee WAV, FLAC, MP3 y OGG. Para otros formatos, como M4A, usa ffmpeg si está instalado.

## Uso

```
pureplay perfiles
pureplay separar tema.mp3 --modelo htdemucs_6s
pureplay exportar tema.mp3 --perfil bass
pureplay exportar tema.mp3 --silenciar vocals bass --volumen other=0.5
```

## Pruebas

```
pytest
```

Las pruebas bloquean la red. Las marcadas `model` usan los modelos reales y se
saltean si no están descargados.

## Modelos y licencias

El código de Demucs es MIT, pero su autor aclara que la licencia de los modelos
entrenados no está definida. Por eso este repositorio no los incluye: se bajan una
sola vez desde el servidor oficial. ffmpeg tampoco se distribuye.
