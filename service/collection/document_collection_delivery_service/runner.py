import time
import logging

from service.collection.document_collection_delivery_service.collect_document_collection_delivery import (
    collect_document_collection_delivery,
)

logger = logging.getLogger(__name__)


def run_once():
    result = collect_document_collection_delivery()
    logger.info("Document collection delivery result: %s", result)
    return result


def run_every_30_minutes():
    while True:
        run_once()
        time.sleep(30 * 60)


if __name__ == "__main__":
    run_every_30_minutes()