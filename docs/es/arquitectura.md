# Arquitectura

[English](../en/architecture.md) · [Volver al inicio](../../README.md)

La decisión central es **separar una vez y mezclar muchas**. Separar es lo caro: lleva minutos y
mucha memoria. Por eso el resultado se guarda, y todo lo demás (perfiles, volúmenes, velocidad,
repetición y exportación) trabaja sobre las pistas ya separadas.

## Recorrido de una canción

```mermaid
flowchart LR
    A[Archivo de audio] --> B[audio<br>estéreo, 44,1 kHz]
    B --> C[separator<br>Demucs en CPU]
    M[(models<br>verificados)] --> C
    C --> L[(library<br>pistas en FLAC)]
    L --> X[mixer y stretch]
    P[profiles] --> X
    X --> R[Reproducción en vivo]
    X --> E[Exportación]
```

## Módulos

Todo está en `src/pureplay/`.

| Módulo | Responsabilidad |
| --- | --- |
| `audio.py` | leer cualquier entrada como estéreo a 44,1 kHz y guardar en 24 bits |
| `models.py` | catálogo de modelos, verificación y carga desde disco; nunca usa la red |
| `downloads.py` | bajar los modelos |
| `updates.py` | consultar a GitHub el número de la última versión; no descarga nada |
| `separator.py` | ejecutar Demucs, con avance y cancelación |
| `library.py` | guardar y recuperar las canciones separadas |
| `mixer.py` | calcular la ganancia de cada pista: volumen, silenciar y solo |
| `profiles.py` | perfiles y guías didácticas; son datos, no procesamiento |
| `stretch.py` | bajar la velocidad sin cambiar el tono |
| `gui/player.py` | mezclar en vivo dentro del hilo de audio |
| `gui/window.py`, `gui/widgets.py` | la ventana y sus piezas |
| `gui/task.py` | trabajos largos en otro hilo, para que la ventana no se congele |
| `cli.py` | línea de comandos sobre el mismo motor |
| `i18n.py` | textos en español e inglés, juntos en el código |

El motor no depende de la ventana. La única biblioteca de interfaz, PySide6, se usa solo dentro
de `gui/`.

## Decisiones

### Modelos fuera del instalador

Los autores de Demucs no definieron la licencia de los modelos entrenados, así que PurePlay
Audio no los distribuye. Se bajan una vez del servidor original, con aviso previo en la ventana.

Cargar un archivo `.th` de PyTorch puede ejecutar código. Por eso cada modelo se compara con un
SHA-256 fijo en el código, al bajarlo y cada vez que se carga. Si no coincide, no se usa.

### Mismo archivo, mismo resultado

Demucs puede desplazar la entrada al azar para mejorar un poco la calidad. PurePlay Audio lo
desactiva (`shifts=0`), así que repetir la separación en el mismo equipo da el mismo resultado.
No se garantiza que sea idéntico bit a bit entre procesadores distintos.

### Biblioteca por contenido

Cada carpeta de la biblioteca se nombra con el SHA-256 del archivo, el modelo y una versión de
formato. Así, cambiarle el nombre a una canción no obliga a separarla de nuevo, y subir
`library.FORMAT` descarta resultados viejos cuando cambia la separación.

Las pistas se guardan en FLAC de 24 bits. Una pista sola puede superar el máximo aunque la
canción no lo haga; en ese caso todas se escalan igual y el factor queda en `cancion.json`.

### Nada a medias

Las descargas, las canciones y las exportaciones se escriben en un temporal y se renombran al
final. Si algo falla o se cancela, no queda un archivo incompleto que parezca válido. Al abrir
una canción guardada también se comprueba que estén todas las pistas y con el largo correcto.

### Velocidad sin repetir golpes

El cambio de velocidad usa WSOLA: arma la salida con ventanas cortas que se empalman entre sí.
Al bajar la velocidad, ese método tiende a duplicar los golpes. Para evitarlo, `stretch.py`
detecta cada ataque, lo reproduce a velocidad normal y estira solo lo que hay en el medio.

Si dos golpes están demasiado juntos para proteger ambos, gana el más fuerte.

### Exportar es lo mismo que escuchar

La reproducción y la exportación de la ventana usan el mismo código (`Stretcher`), con las
mismas ganancias y el mismo fragmento. La diferencia es el control de saturación: en vivo se
recorta la señal y al exportar se baja el volumen de toda la mezcla.

### Errores que se entienden

Los errores esperables heredan de `PurePlayError` y llevan un mensaje listo para mostrar. Los
inesperados se registran en `pureplay.log`. En los dos casos, si había una canción abierta,
sigue abierta.

### Dos usos de la red, y ninguno más

Solo `downloads.py` y `updates.py` se conectan a internet. La consulta de versión la hace la
ventana al abrirse, en segundo plano, y se puede apagar. No envía datos de la persona ni de sus
canciones. Si falla, no muestra nada: nunca impide usar la app. La línea de comandos no consulta.

## Límites conocidos

- **Memoria:** todas las pistas de la canción abierta se cargan en memoria. No hay un límite de
  duración, así que una grabación muy larga puede agotarla. En una
  simulación de Windows con 8 GB, una canción de 4 minutos usó hasta 2 GB; falta confirmarlo en
  una computadora real.
- **Solo CPU:** no se aprovecha la placa de video.
- **6 pistas:** la suma de las pistas no reconstruye exactamente la canción original.
- **Percusión:** ningún modelo de los incluidos en el catálogo separa sus instrumentos.
- **Biblioteca:** crece sin límite y todavía no se administra desde la ventana.
- **Plataformas:** el instalador es para Windows. En Linux se corrieron las pruebas automáticas,
  pero no se usó la ventana en un escritorio real. En macOS no se probó nada.
