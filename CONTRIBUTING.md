# Cómo colaborar

**Español** · [English](#english)

No hace falta programar para ayudar. Si sos músico, contar qué te trabó o qué consejo de una
guía cambiarías es tan útil como el código.

## Avisar de un error o proponer una idea

[Abrí un aviso](https://github.com/pureplay-audio/pureplay-audio/issues/new/choose) y completá el
formulario. Los avisos son públicos: no adjuntes canciones con derechos de autor ni datos
personales.

## Proponer un cambio en el código

1. Para algo grande, abrí primero un aviso y contá la idea.
2. Prepará el entorno con la [guía de desarrollo](docs/es/desarrollo.md).
3. Hacé un cambio por pull request y explicá qué problema resuelve.
4. Corré `pytest`. Si cambia el comportamiento, agregá una prueba.
5. Si tocás la separación o la reproducción, escuchá el resultado y contá con qué lo probaste.

Tené en cuenta estas reglas del proyecto:

- Todo texto visible va en español y en inglés, juntos en el código.
- La canción no sale de la computadora. Solo `downloads.py` y `updates.py` pueden
  usar la red.
- No se suben canciones ni modelos al repositorio.
- Si cambia lo que ve el usuario, actualizá la documentación en los dos idiomas.

Al enviar un cambio aceptás que se publique con la [licencia MIT](LICENSE) del proyecto.

---

<a id="english"></a>

# Contributing

[Español](#cómo-colaborar) · **English**

You do not need to write code to help. If you are a musician, telling us what got in your way or
which advice you would change is just as useful.

## Report a bug or suggest an idea

[Open an issue](https://github.com/pureplay-audio/pureplay-audio/issues/new/choose) and fill in
the form. Issues are public: do not attach copyrighted songs or personal data.

## Suggest a code change

1. For anything large, open an issue first and describe the idea.
2. Set up your environment with the [development guide](docs/en/development.md).
3. Make one change per pull request and explain the problem it solves.
4. Run `pytest`. If behaviour changes, add a test.
5. If you touch splitting or playback, listen to the result and say what you tested it with.

Keep these project rules in mind:

- Every visible text exists in Spanish and English, side by side in the code.
- The song never leaves the computer. Only `downloads.py` and `updates.py` may use the
  network.
- No songs or models are committed to the repository.
- If what the user sees changes, update the documentation in both languages.

By submitting a change you agree to publish it under the project's [MIT license](LICENSE).
