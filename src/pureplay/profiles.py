"""Perfiles: atajos que acomodan la mezcla. Cambiar de perfil no vuelve a separar."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from .errors import MixError
from .i18n import Text, tr
from .mixer import Mix

ONLY = "solo"
PLAYALONG = "acompañar"


@dataclass(frozen=True)
class Profile:
    id: str
    title: Text
    stems: tuple[str, ...]  # las pistas protagonistas
    guide: Mapping[str, Text]  # por cada vista, qué escuchar o cómo practicar

    @property
    def views(self) -> tuple[str, ...]:
        return tuple(self.guide)

    def mix(self, view: str | None = None) -> Mix:
        """`solo` deja únicamente las protagonistas; `acompañar` las silencia."""
        view = view or self.views[0]
        if view not in self.views:
            raise MixError(tr(f"El perfil {self.id} no tiene la vista {view}.",
                              f"Profile {self.id} has no {view} view."))
        return Mix(solo=set(self.stems)) if view == ONLY else Mix(muted=set(self.stems))


FULL_SONG = Text(
    "Escuchá el tema entero antes de separarlo. Ubicá las partes (intro, estrofa, estribillo) "
    "y elegí el fragmento que más te cuesta: ese es el que conviene repetir.",
    "Listen to the whole song before taking it apart. Find the sections (intro, verse, chorus) "
    "and pick the passage you find hardest: that is the one worth looping.",
)

PROFILES = {
    p.id: p
    for p in (
        Profile("vocals", Text("Voz", "Vocals"), ("vocals",), {
            ONLY: Text(
                "Fijate dónde respira, qué notas sostiene y cuáles apenas toca. Prestá atención "
                "a si canta justo sobre el pulso, un poco antes o un poco después.",
                "Notice where the singer breathes, which notes are held and which are barely "
                "touched. Listen for whether the phrasing sits on, ahead of or behind the beat."),
            PLAYALONG: Text(
                "Cantá o tocá la melodía sobre la canción sin voz. Repetí una frase corta hasta "
                "que salga de memoria y después sumá la siguiente.",
                "Sing or play the melody over the track without vocals. Loop one short phrase "
                "until you know it by heart, then add the next one."),
        }),
        Profile("bass", Text("Bajo", "Bass"), ("bass",), {
            ONLY: Text(
                "Buscá la nota que cae al empezar cada compás: suele marcar el acorde. Después "
                "escuchá los silencios, porque el largo de cada nota también hace al ritmo.",
                "Find the note that lands at the start of each bar: it usually outlines the "
                "chord. Then listen to the rests, because note length is part of the rhythm too."),
            PLAYALONG: Text(
                "Tocá la línea apoyándote en la batería. Empezá solo con la primera nota de cada "
                "compás y agregá las demás cuando el pulso esté firme.",
                "Play the line leaning on the drums. Start with only the first note of each bar "
                "and add the rest once your pulse is steady."),
        }),
        Profile("drums", Text("Batería", "Drums"), ("drums",), {
            ONLY: Text(
                "Seguí un solo sonido por vez: primero el más grave, después el que marca el "
                "contratiempo y al final los más agudos. Congas, bongó y otras percusiones suelen "
                "caer en esta pista.",
                "Follow one sound at a time: first the lowest, then the backbeat, then the "
                "highest ones. Congas, bongos and other percussion usually end up in this track."),
            PLAYALONG: Text(
                "Llevá vos el ritmo sobre la canción sin batería. Si te adelantás o te atrasás, "
                "se nota enseguida: bajá la velocidad y subila de a poco.",
                "Carry the rhythm yourself over the track without drums. Rushing or dragging "
                "shows right away: slow it down, then bring the speed back up gradually."),
        }),
        Profile("guitar", Text("Guitarra", "Guitar"), ("guitar",), {
            ONLY: Text(
                "Distinguí si acompaña con acordes o toca una melodía, y en qué momento cambia. "
                "Esta pista es experimental: puede faltar una parte o colarse otro instrumento.",
                "Work out whether it is strumming chords or playing a melody, and when it "
                "switches. This track is experimental: parts may be missing or bleed in."),
            PLAYALONG: Text(
                "Practicá primero los cambios de acorde sin rasguido, justo a tiempo. Cuando "
                "salgan sin mirar, sumá el ritmo de la mano derecha.",
                "Practise the chord changes first, without strumming and right on time. Once "
                "they feel automatic, add the strumming pattern."),
        }),
        Profile("piano", Text("Piano", "Piano"), ("piano",), {
            ONLY: Text(
                "Separá de oído los graves de los agudos: muchas veces hacen cosas distintas. "
                "Esta pista es la más experimental y suele traer ruidos de la separación.",
                "Pick apart the low and high registers by ear: they often do different things. "
                "This is the most experimental track and often has separation noise."),
            PLAYALONG: Text(
                "Tocá solo los acordes, uno por compás. Después agregá el ritmo y dejá los "
                "adornos para el final.",
                "Play just the chords, one per bar. Then add the rhythm, and leave the "
                "embellishments for last."),
        }),
        Profile("other", Text("Otros", "Other"), ("other",), {
            ONLY: Text(
                "Acá queda lo que no entró en las demás pistas, como teclados, vientos o cuerdas. "
                "Elegí un solo instrumento y seguilo de principio a fin.",
                "This holds whatever did not fit the other tracks, such as keys, horns or "
                "strings. Choose a single instrument and follow it from start to end."),
            PLAYALONG: Text(
                "Quedan las pistas que dan ritmo y voz, con lugar para vos. Probá armar tu propio "
                "acompañamiento con pocas notas.",
                "What remains is mostly rhythm and vocals, with room for you. Try building your "
                "own accompaniment with just a few notes."),
        }),
        Profile("groove", Text("Groove", "Groove"), ("drums", "bass"), {
            ONLY: Text(
                "Batería y bajo. Escuchá en qué golpes coinciden y en cuáles se responden. Es una "
                "buena base para improvisar o practicar tu parte con pulso firme.",
                "Drums and bass. Listen for where they hit together and where they answer each "
                "other. It is a good base for improvising or practising with a steady pulse."),
        }),
        Profile("karaoke", Text("Karaoke", "Karaoke"), ("vocals",), {
            PLAYALONG: Text(
                "La canción sin voz, para cantar vos. Si te perdés en una entrada, poné la voz "
                "bajita como guía y bajala del todo cuando ya no la necesites.",
                "The song without vocals, for you to sing. If you miss an entry, keep the vocals "
                "on low as a guide and turn them off once you no longer need them."),
        }),
        Profile("trio", Text("Trío", "Trio"), ("guitar", "bass", "drums"), {
            ONLY: Text(
                "Guitarra, bajo y batería. Escuchá cómo se reparten el espacio: cuando uno se "
                "mueve mucho, los otros suelen sostener.",
                "Guitar, bass and drums. Listen to how they share the space: when one gets busy, "
                "the others tend to hold steady."),
        }),
    )
}


def get(profile_id: str) -> Profile:
    try:
        return PROFILES[profile_id]
    except KeyError:
        raise MixError(tr(f"Perfil desconocido: {profile_id}. Hay: {', '.join(PROFILES)}.",
                          f"Unknown profile: {profile_id}. Available: {', '.join(PROFILES)}.")
                       ) from None


def available(stems: Iterable[str]) -> list[Profile]:
    """Los perfiles que se pueden usar con estas pistas."""
    stems = set(stems)
    return [p for p in PROFILES.values() if stems.issuperset(p.stems)]
