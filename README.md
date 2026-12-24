# PurePlay Audio

Herramienta para escuchar en detalle cada instrumento de una canción, hecha para
músicos. Separa la canción en pistas y después permite silenciarlas, dejarlas
solas o cambiarles el volumen. La canción nunca sale de la computadora.

> **Estado: 2.0 en desarrollo.** Están el motor, la ventana, la parte didáctica
> y el instalador de Windows (etapas 1 a 4). Falta la publicación. El código de la v1.0 está en `legacy/`
> y `docs/` todavía describe esa versión.

## Cómo funciona

1. [Demucs](https://github.com/adefossez/demucs) separa la canción **una sola vez** y
   las pistas quedan guardadas en una biblioteca.
2. Cada perfil es una forma de mezclar esas pistas, así que cambiar de perfil no
   vuelve a procesar la canción.
3. Para practicar se puede repetir un fragmento y bajar la velocidad hasta el 50 % sin
   cambiar el tono. Cada perfil explica qué escuchar y cómo practicarlo.

La ventana está en español e inglés.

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
pureplay-ventana
```

La primera vez, la ventana pide permiso para bajar el modelo. Es el único momento en
que usa internet. Los modelos y las canciones separadas quedan en la carpeta de datos
del usuario (`%LOCALAPPDATA%\PurePlay` en Windows).

Lee WAV, FLAC, MP3 y OGG. Para otros formatos, como M4A, usa ffmpeg si está instalado.

## Línea de comandos

```
pureplay bajar-modelos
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

El instalador de Windows (`packaging/instalador.iss`) se arma y se prueba en GitHub Actions
(`.github/workflows/windows.yml`). Instala solo para el usuario, sin permisos de administrador.

## Licencia

El código de PurePlay Audio es [MIT](LICENSE). Los componentes incluidos en el paquete de
Windows están en [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

La licencia no cubre los modelos entrenados de Demucs: sus autores aclaran que esa
licencia no está definida. Por eso no se incluyen y se bajan una sola vez desde el
servidor oficial. ffmpeg tampoco se distribuye.
