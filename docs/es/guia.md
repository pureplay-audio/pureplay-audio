# Guía de uso

[English](../en/guide.md) · [Volver al inicio](../../README.md)

- [Instalar](#instalar)
- [Separar la primera canción](#separar-la-primera-canción)
- [Escuchar y practicar](#escuchar-y-practicar)
- [Exportar](#exportar)
- [Tus archivos y tu privacidad](#tus-archivos-y-tu-privacidad)
- [Problemas frecuentes](#problemas-frecuentes)
- [Actualizar y desinstalar](#actualizar-y-desinstalar)

## Instalar

1. Bajá [`PurePlay-Audio-Setup.exe`](https://github.com/pureplay-audio/pureplay-audio/releases/latest/download/PurePlay-Audio-Setup.exe) y abrilo.
2. Windows puede mostrar un aviso de seguridad, porque el instalador todavía no tiene firma
   digital. Comprobá que lo bajaste de `github.com/pureplay-audio`, tocá **Más información** y
   después **Ejecutar de todas formas**.
3. Seguí los pasos. No hacen falta permisos de administrador.

## Separar la primera canción

1. Elegí arriba **4 pistas** o **6 pistas**. Para empezar conviene 4, que es el modo más
   preciso. El de 6 suma guitarra y piano, pero es experimental.
2. Arrastrá una canción a la ventana, o tocá **Abrir canción**. Tiene que ser una sola.
3. La primera vez que usás cada modo, la app te pide permiso para bajar su modelo: 84 MB el de
   4 pistas y 55 MB el de 6. Se baja una sola vez.
4. Esperá a que termine. La app calcula cuánto falta, y podés cancelar en cualquier momento.

Separar lleva unos minutos y depende de la computadora. Como referencia, una canción de 4:16
tardó unos 2 minutos en una máquina de 4 núcleos sin placa de video.

Si volvés a abrir el mismo archivo, aparece enseguida, aunque le hayas cambiado el nombre. Los
modos de 4 y de 6 pistas se guardan por separado.

**Formatos:** WAV, FLAC, MP3 y OGG, en mono o estéreo. Otros, como M4A, necesitan que
[ffmpeg](https://ffmpeg.org/) esté instalado y disponible en el `PATH` de Windows.

## Escuchar y practicar

### Perfiles

Un perfil acomoda la mezcla con un clic y muestra una guía breve.

| Perfil | Qué suena | Modo |
| --- | --- | --- |
| Todo | la canción completa | 4 y 6 pistas |
| Voz, Bajo, Batería, Otros | esa pista sola, o la canción sin ella | 4 y 6 pistas |
| Guitarra, Piano | esa pista sola, o la canción sin ella | 6 pistas |
| Groove | batería y bajo | 4 y 6 pistas |
| Karaoke | todo menos la voz | 4 y 6 pistas |
| Trío | guitarra, bajo y batería | 6 pistas |

En los perfiles de un instrumento, **Escuchar solo** deja nada más que esa pista y **Tocar
encima** la quita para que la toques vos.

### Tu propia mezcla

Cada pista tiene **Silenciar**, **Solo** y un control de volumen. Podés combinarlos en varias
pistas a la vez. Si una pista está silenciada y en solo al mismo tiempo, queda en silencio.

### Repetir un fragmento

Arrastrá sobre el dibujo de cualquier pista para marcar el fragmento. También podés usar
**Desde acá** y **Hasta acá** mientras suena. El mínimo es medio segundo. Para salir, tocá
**No repetir** o hacé clic fuera del fragmento.

### Bajar la velocidad

El control **Velocidad** va del 100 % al 50 %, de a 5 %, sin cambiar el tono.

### Controles rápidos

| Acción | Cómo |
| --- | --- |
| Reproducir o pausar | barra espaciadora |
| Ir a un punto | clic sobre el dibujo |
| Marcar un fragmento | arrastrar sobre el dibujo |
| Cambiar de idioma | botón **English** o **Español**, arriba |

### Una rutina para empezar

1. Escuchá el tema completo y elegí un fragmento corto.
2. Marcalo para que se repita y elegí el perfil de tu instrumento en **Escuchar solo**.
3. Bajá la velocidad hasta que puedas seguir cada nota.
4. Pasá a **Tocar encima** y subí la velocidad de a poco.

## Exportar

**Exportar lo que escucho** guarda la mezcla tal como suena, con sus volúmenes, su velocidad y
el fragmento marcado. Se puede guardar en WAV o FLAC, a 24 bits y 44,1 kHz.

Si la mezcla saturaría, la app baja el volumen general y te avisa cuánto.

La app no cambia los derechos de la canción original. Tenelo en cuenta antes de publicar o
vender una mezcla.

## Tus archivos y tu privacidad

La canción se procesa en tu computadora y no se sube a ningún lado. La app usa internet solo para
dos cosas:

- **Bajar los modelos**, una vez cada uno y con tu permiso.
- **Saber si hay una versión nueva.** Al abrirse, consulta a GitHub el número de la última versión.
  No descarga ni instala nada. Para apagarlo, desmarcá **Avisarme cuando haya una versión nueva**
  en **Acerca de**.

En ningún caso envía datos tuyos ni de tus canciones. Como en cualquier conexión, el servidor
consultado ve tu dirección IP.

Todo queda en `%LOCALAPPDATA%\PurePlay`. Para abrir esa carpeta, pegá el texto en la barra de
direcciones del Explorador de archivos.

| Dentro de la carpeta | Qué es |
| --- | --- |
| `biblioteca` | las canciones separadas, unos 200 MB cada una |
| `models` | los modelos descargados |
| `preferencias.json` | el idioma y si querés el aviso de versión nueva |
| `pureplay.log` | errores inesperados, para diagnosticar problemas |

La app todavía no tiene un botón para borrar canciones. Para liberar espacio, cerrala y borrá
carpetas dentro de `biblioteca`. El archivo `cancion.json` de cada una dice de qué canción es.
Tu archivo original no se toca.

## Problemas frecuentes

| Qué pasa | Qué hacer |
| --- | --- |
| Windows no deja abrir el instalador | Seguí el paso 2 de [Instalar](#instalar). |
| "No se pudo bajar el modelo" | Revisá la conexión y el espacio en disco. Una red de trabajo o escuela puede bloquear `dl.fbaipublicfiles.com`. |
| "No se pudo leer..." | Convertí la canción a WAV, FLAC o MP3. Si ya está en ese formato, puede estar dañada. |
| "Se aceptan mono y estéreo" | El archivo es multicanal. Exportalo en estéreo desde otro programa. |
| "No alcanza la memoria" | Cerrá otros programas o probá con una canción más corta. Cuanto más larga es, más memoria usa. |
| "No se encontró una salida de audio" | Conectá parlantes o auriculares y volvé a reproducir. |
| "El modelo... está dañado o fue modificado" | Borrá la carpeta `models` y abrí la canción de nuevo para bajarlo otra vez. |
| Se oyen restos de otro instrumento | Es un límite de la separación. Probá el otro modo de pistas. |

Si no se resuelve, [contanos qué pasó](https://github.com/pureplay-audio/pureplay-audio/issues/new/choose).
Con la canción abierta, **Acerca de** muestra la versión, cuánto tardó en separarse y cuánta
memoria usó. Esos datos ayudan mucho.

## Actualizar y desinstalar

**Actualizar:** cuando hay una versión nueva, la app muestra un aviso; **Ver** abre la página de
descarga y **Ahora no** lo oculta hasta la próxima vez. Bajá el instalador, cerrá la app y abrilo.
Se instala encima y conserva tus canciones. Actualizar es opcional.

**Desinstalar:** hacelo desde la configuración de Windows, en la lista de aplicaciones. Al
final te pregunta si también querés borrar las canciones separadas y los modelos.
