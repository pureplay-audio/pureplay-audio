"""Perfiles: atajos que acomodan la mezcla. Cambiar de perfil no vuelve a separar."""

from collections.abc import Iterable
from dataclasses import dataclass

from .errors import MixError
from .mixer import Mix

ONLY = "solo"
PLAYALONG = "acompañar"


@dataclass(frozen=True)
class Profile:
    id: str
    title: str
    description: str
    stems: tuple[str, ...]  # las pistas protagonistas
    views: tuple[str, ...] = (ONLY, PLAYALONG)

    def mix(self, view: str | None = None) -> Mix:
        """`solo` deja únicamente las protagonistas; `acompañar` las silencia."""
        view = view or self.views[0]
        if view not in self.views:
            raise MixError(f"El perfil {self.id} no tiene la vista {view}.")
        return Mix(solo=set(self.stems)) if view == ONLY else Mix(muted=set(self.stems))


PROFILES = {
    p.id: p
    for p in (
        Profile("vocals", "Voz", "La voz sola, o la canción sin voz.", ("vocals",)),
        Profile("bass", "Bajo", "El bajo solo, o la canción sin bajo.", ("bass",)),
        Profile("drums", "Batería", "La batería sola, o la canción sin batería.", ("drums",)),
        Profile("guitar", "Guitarra", "La guitarra sola, o la canción sin guitarra.", ("guitar",)),
        Profile("piano", "Piano", "El piano solo, o la canción sin piano.", ("piano",)),
        Profile("other", "Otros", "Lo que no entra en las demás pistas, o la canción sin eso.",
                ("other",)),
        Profile("groove", "Groove", "Batería y bajo.", ("drums", "bass"), (ONLY,)),
        Profile("karaoke", "Karaoke", "La canción sin voz, para cantar.", ("vocals",), (PLAYALONG,)),
        Profile("trio", "Trío", "Guitarra, bajo y batería.", ("guitar", "bass", "drums"), (ONLY,)),
    )
}


def get(profile_id: str) -> Profile:
    try:
        return PROFILES[profile_id]
    except KeyError:
        raise MixError(f"Perfil desconocido: {profile_id}. Hay: {', '.join(PROFILES)}.") from None


def available(stems: Iterable[str]) -> list[Profile]:
    """Los perfiles que se pueden usar con estas pistas."""
    stems = set(stems)
    return [p for p in PROFILES.values() if stems.issuperset(p.stems)]
