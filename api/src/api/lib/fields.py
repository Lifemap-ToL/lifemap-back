from collections.abc import Callable
from enum import StrEnum
from typing import Annotated, Literal

from fastapi import Body, Query

from api.lib.types import LangType


class TaxoFieldType(StrEnum):
    id = "id"
    sci_name = "sci_name"
    authority = "authority"
    synonyms = "synonyms"
    n_desc = "n_desc"
    zoom = "zoom"
    coordinates = "coordinates"
    lat = "lat"
    lon = "lon"
    rank = "rank"
    common_name = "common_name"


DEFAULT_TAXO_FIELDS = [TaxoFieldType.id, TaxoFieldType.sci_name]


class NcbiAddiFieldType(StrEnum):
    id = "id"
    n_genomes = "n_genomes"
    ascend = "ascend"
    age = "age"


DEFAULT_NCBI_ADDI_FIELDS = [NcbiAddiFieldType.id, NcbiAddiFieldType.n_genomes]

ARRAY_FIELDS = ["ascend"]

# Dictionary of correspondance between Solr and API fields
# The form is {solr_field: api_field}
SOLR_TRANSLATED_FIELDS = {"taxid": "id", "nbdesc": "n_desc", "genomes": "n_genomes"}

TRANSLATED_FIELDS = (TaxoFieldType.rank, TaxoFieldType.common_name)


def taxo_fields_param(
    default: Annotated[list[TaxoFieldType], Query(description="Fields to retrieve")],
    source: Literal["query", "body"] = "query",
) -> Callable[..., list[str]]:

    # source is "query" for GET requests, "body" for POST
    Param = Query if source == "query" else Body

    def dependency(
        field: Annotated[list[TaxoFieldType], Param(description="Fields to retrieve")] = default,
        lang: Annotated[
            LangType, Param(description="Language to use for translated field values")
        ] = LangType.en,
    ) -> list[str]:

        str_fields = [f.value if f not in TRANSLATED_FIELDS else f"{f}:{f}_{lang}" for f in field]

        # API fields / Solr fields translations
        for solr_field, api_field in SOLR_TRANSLATED_FIELDS.items():
            if api_field in str_fields:
                str_fields[str_fields.index(api_field)] = f"{api_field}:{solr_field}"
        if "taxid" not in str_fields:
            str_fields = ["id:taxid"] + str_fields
        return str_fields

    return dependency


def ncbi_addi_fields_param(
    default: Annotated[list[NcbiAddiFieldType], Query(description="Fields to retrieve")],
    source: Literal["query", "body"] = "query",
) -> Callable[..., list[str]]:

    # source is "query" for GET requests, "body" for POST
    Param = Query if source == "query" else Body

    def dependency(
        field: Annotated[list[NcbiAddiFieldType], Param(description="Fields to retrieve")] = default,
    ) -> list[str]:

        str_fields = [f.value for f in field]
        print(str_fields)

        # API fields / Solr fields translations
        for solr_field, api_field in SOLR_TRANSLATED_FIELDS.items():
            if api_field in str_fields:
                str_fields[str_fields.index(api_field)] = f"{api_field}:{solr_field}"
        if "taxid" not in str_fields:
            str_fields = ["id:taxid"] + str_fields
        return str_fields

    return dependency
