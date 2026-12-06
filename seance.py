from collections.abc import Iterable, Mapping
from typing import Any


def indexer_classes_par_seance(
    associations: Iterable[Mapping[str, Any]],
) -> dict[int, set[str]]:
    classes_par_seance: dict[int, set[str]] = {}
    for association in associations:
        classes_par_seance.setdefault(association["seance_id"], set()).add(
            association["classe"]
        )
    return classes_par_seance
