"""Modelos disponibles y su carga desde disco. Este módulo nunca usa la red."""

import hashlib
import os
import sys
from dataclasses import dataclass
from pathlib import Path

from .errors import ModelError


@dataclass(frozen=True)
class ModelInfo:
    id: str
    title: str
    filename: str
    stems: tuple[str, ...]  # en el orden en que los devuelve el modelo
    note: str
    sha256: str  # cargar un .th ejecuta código: solo se acepta el archivo original

    @property
    def url(self) -> str:
        """Solo la usa tools/fetch_models.py al preparar el paquete."""
        return f"https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/{self.filename}"


MODELS = {
    m.id: m
    for m in (
        ModelInfo(
            "htdemucs", "4 pistas", "955717e8-8726e21a.th",
            ("drums", "bass", "other", "vocals"),
            "Voz, bajo, batería y otros.",
            "8726e21a993978c7ba086d3872e7608d7d5bfca646ca4aca459ffda844faa8b4",
        ),
        ModelInfo(
            "htdemucs_6s", "6 pistas", "5c90dfd2-34c22ccb.th",
            ("drums", "bass", "other", "vocals", "guitar", "piano"),
            "Suma guitarra y piano. Es experimental: el piano suele salir con artefactos.",
            "34c22ccb381c6f9fdbf324f04e1e2fe21aaaf293f5ded163a162697ff9a02ddd",
        ),
    )
}


def get_info(model_id: str) -> ModelInfo:
    try:
        return MODELS[model_id]
    except KeyError:
        raise ModelError(f"Modelo desconocido: {model_id}. Hay: {', '.join(MODELS)}.") from None


def models_dir() -> Path:
    if custom := os.environ.get("PUREPLAY_MODELS"):
        return Path(custom)
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent / "models"
    return Path(__file__).resolve().parents[2] / "models"


def file_matches(path: Path, info: ModelInfo) -> bool:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == info.sha256


def load(model_id: str):
    """Carga un modelo ya presente en disco, después de verificar que sea el original."""
    info = get_info(model_id)
    path = models_dir() / info.filename
    if not path.is_file():
        raise ModelError(f"Falta el modelo de {info.title}: {path}")
    if not file_matches(path, info):
        raise ModelError(f"El modelo de {info.title} está dañado o fue modificado: {path}")

    from demucs.states import load_model

    model = load_model(path)
    if tuple(model.sources) != info.stems:
        raise ModelError(f"El modelo de {info.title} no tiene las pistas esperadas.")
    return model.eval()
