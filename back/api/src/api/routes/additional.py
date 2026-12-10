"""
Taxa additional data related routes.
"""

from typing import Annotated, Any

from fastapi import APIRouter, Body, Depends, Query
from pydantic import ConfigDict

from api.config import Settings
from api.lib.cache import cache_for
from api.lib.fields import ARRAY_FIELDS, DEFAULT_NCBI_ADDI_FIELDS, NcbiAddiFieldType, ncbi_addi_fields_param
from api.lib.lifespan import SolrClient
from api.lib.pagination import ListPage, Pagination, solr_list_page
from api.lib.types import TaxidType
from api.utils import flatten

SETTINGS = Settings()

router = APIRouter(prefix="/v1/additional", tags=["additional"])


class NcbiAdditionalList(ListPage[dict[str, Any]]):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "items": [{"id": "2", "n_genomes": 43448}, {"id": "9443", "n_genomes": 64}],
                    "next_cursor": "string",
                    "total": 2,
                }
            ]
        }
    )


async def get_ids_page(
    solr_client: SolrClient,
    pg: Pagination,
    id: list[TaxidType],
    field: list[NcbiAddiFieldType],
) -> ListPage[dict]:
    params = {
        "q": "*:*",
        "fq": f"taxid:({' '.join(str(i) for i in id)})",
        "fl": ",".join(field),
    }

    def process_doc(doc: dict) -> dict:
        return {k: flatten(v) if k not in ARRAY_FIELDS else v for k, v in doc.items()}

    return await solr_list_page(
        client=solr_client,
        path=SETTINGS.addi_path,
        params=params,
        transform=process_doc,
        pg=pg,
    )


@router.get(
    "/ncbi/ids/",
    response_model=NcbiAdditionalList,
    dependencies=[Depends(cache_for(3600))],
    summary="Additional taxonomic data for a set of ids in the ncbi tree (GET)",
)
async def ids_get(
    solr_client: SolrClient,
    pg: Pagination,
    id: Annotated[list[TaxidType], Query(description="Id values")],
    field: Annotated[
        list[NcbiAddiFieldType],
        Depends(ncbi_addi_fields_param(DEFAULT_NCBI_ADDI_FIELDS)),
    ],
) -> ListPage[dict]:
    """
    Returns a set of additional taxonomic data field values for a set of taxa ids
    in the ncbi tree.

    As it uses GET method, the number of ids is limited by the maximum size of a URL.
    Use the POST route instead if you have a great number of taxids to query.
    """
    return await get_ids_page(solr_client, pg, id, field)


@router.post(
    "/ncbi/ids/",
    response_model=NcbiAdditionalList,
    summary="Additional taxonomic data for a set of ids in the ncbi tree (POST)",
)
async def ids_post(
    solr_client: SolrClient,
    pg: Pagination,
    id: Annotated[list[TaxidType], Body(description="Id values")],
    field: Annotated[
        list[NcbiAddiFieldType], Depends(ncbi_addi_fields_param(DEFAULT_NCBI_ADDI_FIELDS, source="body"))
    ],
) -> ListPage[dict]:
    """
    Returns a set of additional taxonomic data field values for a set of taxa ids
    in the ncbi tree.

    Suitable for a large number of ids.
    """
    return await get_ids_page(solr_client, pg, id, field)
