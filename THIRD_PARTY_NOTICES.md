# Componentes de terceros

El código de PurePlay Audio es MIT (ver `LICENSE`). El paquete de Windows incluye además
estos componentes, cada uno con su propia licencia. Los textos completos están en la
carpeta `licenses/` del paquete.

| Componente | Para qué se usa | Licencia | Código fuente |
| --- | --- | --- | --- |
| Qt y PySide6 (Essentials, shiboken6) | la ventana | LGPL-3.0 | https://code.qt.io/cgit/pyside/pyside-setup.git y https://download.qt.io/official_releases/qt/ |
| lameenc (incluye LAME) | dependencia de Demucs | LGPL-3.0 o posterior | https://github.com/chrisstaite/lameenc |
| libsndfile (dentro de soundfile) | leer y escribir audio | LGPL-2.1 o posterior | https://github.com/libsndfile/libsndfile |
| Demucs | separar las pistas | MIT | https://github.com/adefossez/demucs |
| PyTorch | ejecutar el modelo | BSD-3-Clause y otras | https://github.com/pytorch/pytorch |
| NumPy | cálculo | BSD-3-Clause y otras | https://github.com/numpy/numpy |
| sounddevice y PortAudio | reproducir | MIT | https://github.com/spatialaudio/python-sounddevice |
| soundfile | leer y escribir audio | BSD-3-Clause | https://github.com/bastibe/python-soundfile |
| Inter | tipografía | OFL-1.1 | https://github.com/rsms/inter |
| Python | ejecutar el programa | PSF-2.0 | https://github.com/python/cpython |

`licenses/` trae también los textos de las demás dependencias. Los componentes LGPL
van como archivos separados dentro de `_internal/`, así que se pueden reemplazar por
otra versión compatible.

## Modelos

Los modelos `htdemucs` y `htdemucs_6s` **no** forman parte de PurePlay Audio ni se
distribuyen con él: el programa los baja del servidor de sus autores, una vez y con
aviso. La licencia MIT de PurePlay Audio no los cubre. Sus autores indican que la licencia
de los modelos no está definida.
