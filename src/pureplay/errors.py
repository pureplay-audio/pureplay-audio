"""Errores que se le pueden mostrar al usuario tal cual."""


class PurePlayError(Exception):
    """Base de los errores esperables."""


class AudioError(PurePlayError):
    """El audio no se pudo leer o no sirve."""


class ModelError(PurePlayError):
    """Falta un modelo o el archivo no es el esperado."""


class MixError(PurePlayError):
    """La mezcla pide algo que no existe."""


class Cancelled(PurePlayError):
    """El usuario canceló la separación."""
