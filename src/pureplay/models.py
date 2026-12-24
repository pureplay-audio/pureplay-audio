"""Modelos disponibles y su carga desde disco. Este módulo nunca usa la red."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

from . import paths
from .errors import ModelError
from .i18n import Text, tr


@dataclass(frozen=True)
class ModelInfo:
    id: str
    title: Text
    filename: str
    stems: tuple[str, ...]  # en el orden en que los devuelve el modelo
    note: Text
    sha256: str  # cargar un .th ejecuta código: solo se acepta el archivo original
    size: int

    @property
    def url(self) -> str:
        """La usa solamente downloads.py."""
        return f"https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/{self.filename}"


MODELS = {
    m.id: m
    for m in (
        ModelInfo(
            "htdemucs", Text("4 pistas", "4 tracks"), "955717e8-8726e21a.th",
            ("drums", "bass", "other", "vocals"),
            Text("Voz, bajo, batería y otros. Es la separación más precisa.",
                 "Vocals, bass, drums and other. The most accurate split."),
            "8726e21a993978c7ba086d3872e7608d7d5bfca646ca4aca459ffda844faa8b4",
            84141911,
        ),
        ModelInfo(
            "htdemucs_6s", Text("6 pistas", "6 tracks"), "5c90dfd2-34c22ccb.th",
            ("drums", "bass", "other", "vocals", "guitar", "piano"),
            Text("Suma guitarra y piano. Es experimental: el piano suele salir con ruidos.",
                 "Adds guitar and piano. Experimental: the piano often comes out noisy."),
            "34c22ccb381c6f9fdbf324f04e1e2fe21aaaf293f5ded163a162697ff9a02ddd",
            54996327,
        ),
    )
}

TERMS = Text(
    "Sus autores no definieron la licencia del modelo: usalo para estudiar y practicar, no con "
    "fines comerciales.",
    "Its authors have not defined a license for the model: use it to study and practise, not "
    "commercially.",
)


def get_info(model_id: str) -> ModelInfo:
    try:
        return MODELS[model_id]
    except KeyError:
        raise ModelError(tr(f"Modelo desconocido: {model_id}. Hay: {', '.join(MODELS)}.",
                            f"Unknown model: {model_id}. Available: {', '.join(MODELS)}.")) from None


def is_installed(model_id: str) -> bool:
    return _path(get_info(model_id)).is_file()


def _path(info: ModelInfo) -> Path:
    return paths.models_dir() / info.filename


def file_matches(path: Path, info: ModelInfo) -> bool:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == info.sha256


def load(model_id: str):
    """Carga un modelo ya presente en disco, después de verificar que sea el original."""
    info = get_info(model_id)
    path = _path(info)
    if not path.is_file():
        raise ModelError(tr(f"Falta el modelo de {info.title}: {path}",
                            f"The {info.title} model is missing: {path}"))
    if not file_matches(path, info):
        raise ModelError(tr(f"El modelo de {info.title} está dañado o fue modificado: {path}",
                            f"The {info.title} model is damaged or was modified: {path}"))

    from demucs.states import load_model

    model = load_model(path)
    if tuple(model.sources) != info.stems:
        raise ModelError(tr(f"El modelo de {info.title} no tiene las pistas esperadas.",
                            f"The {info.title} model does not have the expected tracks."))
    return model.eval()
