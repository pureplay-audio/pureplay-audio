# Historial de cambios

**Español** · [English](#english)

## 2.0.0 (sin publicar)

PurePlay Audio se rehízo por completo. El código de la v1.0 quedó en `legacy/`.

### Agregado

- Ventana para abrir una canción, elegir un perfil y mezclar las pistas mientras suenan.
- Modo de 6 pistas, experimental, con guitarra y piano.
- Perfiles de guitarra, piano y trío, y la opción de tocar encima en cada instrumento.
- Repetición de un fragmento y velocidad reducida hasta el 50 % sin cambiar el tono.
- Una guía de escucha o práctica por perfil.
- Español e inglés.
- Exportación a WAV o FLAC de lo que se está escuchando.
- Aviso de versión nueva, que se puede apagar.
- Instalador para Windows que no pide permisos de administrador.

### Cambiado

- La canción se separa una sola vez y se guarda. Antes se procesaba de nuevo con cada perfil.
- Los modelos se bajan la primera vez, con aviso previo, y se verifican antes de usarlos.
- Repetir una separación en el mismo equipo da el mismo resultado.
- El volumen solo se ajusta si la mezcla saturaría.
- El código pasó a licencia MIT, con los avisos de los componentes de terceros.

### Quitado

- ffmpeg ya no viene incluido. WAV, FLAC, MP3 y OGG no lo necesitan.

## 1.0.0

Primera versión: un ejecutable de Windows que genera un perfil por vez con `htdemucs`.

**Corrección:** la documentación original decía que el modelo venía incluido y que el resultado
era siempre idéntico. El paquete no contenía el modelo, así que necesitaba bajarlo, y la
separación usaba un desplazamiento al azar que podía variar el resultado.

---

<a id="english"></a>

# Changelog

[Español](#historial-de-cambios) · **English**

## 2.0.0 (unreleased)

PurePlay Audio was rebuilt from scratch. The v1.0 code is kept in `legacy/`.

### Added

- A window to open a song, choose a profile and mix the tracks while they play.
- An experimental 6-track mode, with guitar and piano.
- Guitar, piano and trio profiles, and a play-along option for every instrument.
- Looping a passage, and slowing down to 50 % without changing the pitch.
- A listening or practice guide for each profile.
- Spanish and English.
- Exporting what you are hearing to WAV or FLAC.
- A notice when there is a new version, which can be turned off.
- A Windows installer that does not ask for administrator rights.

### Changed

- Each song is split only once and saved. Before, it was processed again for every profile.
- Models are downloaded on first use, after asking, and verified before being used.
- Repeating a split on the same computer gives the same result.
- Volume is only adjusted if the mix would clip.
- The code is now under the MIT license, with notices for third-party components.

### Removed

- ffmpeg is no longer bundled. WAV, FLAC, MP3 and OGG do not need it.

## 1.0.0

First version: a Windows executable that produced one profile at a time with `htdemucs`.

**Correction:** the original documentation said that the model was included and that the output
was always identical. The package did not contain the model, so it had to download it, and the
split used a random shift that could change the result.
