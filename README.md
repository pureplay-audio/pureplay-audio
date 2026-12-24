# PurePlay Audio

**Español** · [English](README.en.md)

PurePlay Audio separa una canción en voz, batería, bajo y otras pistas para que un músico
pueda escuchar y practicar cada parte. Es gratis, de código abierto y procesa todo en tu
computadora: la canción no se sube a ningún lado.

![Ventana de PurePlay Audio con una canción separada en 4 pistas, el bajo silenciado y un fragmento en repetición](docs/img/ventana-es.png)

> **Estado: 2.0 en desarrollo.** Todavía no hay una descarga pública. Falta probarla en una
> computadora con 8 GB de memoria y con músicos que no la conozcan.

## Qué podés hacer

- **Escuchar una parte sola** o tocar encima de la canción sin ella.
- **Armar tu mezcla:** silenciar pistas, dejarlas solas o bajarles el volumen mientras suenan.
- **Repetir un fragmento** y bajar la velocidad hasta el 50 % sin cambiar el tono.
- **Seguir una guía** en cada perfil, con qué escuchar o cómo practicarlo.
- **Exportar lo que escuchás** a WAV o FLAC.

La canción se separa una sola vez y queda guardada. Cambiar de perfil es inmediato.

## Qué necesitás

| | |
| --- | --- |
| Sistema | Windows 10 (versión 1809) o posterior, de 64 bits |
| Disco | unos 700 MB para el programa y los modelos, más unos 200 MB por canción |
| Memoria | 16 GB probados; 8 GB todavía sin probar |
| Placa de video | no hace falta |
| Internet | solo para bajar cada modelo, la primera vez que lo usás |

## Qué esperar de la separación

La separación la hace un modelo de inteligencia artificial, [Demucs](https://github.com/adefossez/demucs),
y no es perfecta: en una pista pueden colarse restos de otra.

| Modo | Pistas | Cuándo conviene |
| --- | --- | --- |
| 4 pistas | voz, batería, bajo, otros | es el más preciso |
| 6 pistas | las anteriores, guitarra y piano | es experimental; el piano suele salir con ruidos |

No separa cada instrumento de percusión. Congas, bongó y otras percusiones suelen quedar
juntas en la pista de batería.

## Documentación

| Si querés | Leé |
| --- | --- |
| instalar y usar la app, o resolver un problema | [Guía de uso](docs/es/guia.md) |
| ejecutarla desde el código, usar la línea de comandos o armar el instalador | [Desarrollo](docs/es/desarrollo.md) |
| entender cómo está hecha y por qué | [Arquitectura](docs/es/arquitectura.md) |
| avisar de un error o proponer un cambio | [Cómo colaborar](CONTRIBUTING.md) |
| ver qué cambió entre versiones | [Historial de cambios](CHANGELOG.md) |

## Licencia

El código es [MIT](LICENSE), de Nico Ludueña. Los componentes de terceros conservan sus
propias licencias, detalladas en [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

**Los modelos de Demucs no están incluidos ni cubiertos por esa licencia.** Sus autores no
definieron una para ellos, así que la app los baja de su servidor y pide usarlos para
estudiar y practicar, no con fines comerciales.
