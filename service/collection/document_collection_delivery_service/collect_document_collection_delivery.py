from collectionApp.models import DocumentCollectionDelivery
from fraUwApp.models import Request

import os
from django.utils import timezone

from service.collection.document_collection_delivery_service.queries import (
    fetch_document_by_request,
)
from service.collection.document_collection_delivery_service.validations import (
    validate_document,
)


def create_run_log_file():
    base_dir = os.path.dirname(__file__)

    logs_dir = os.path.join(base_dir, "logs")
    os.makedirs(logs_dir, exist_ok=True)

    file_name = (
        f"document_collection_delivery_"
        f"{timezone.now().strftime('%Y%m%d_%H%M%S')}.log"
    )

    return os.path.join(logs_dir, file_name)


def write_log(log_file_path, message):
    with open(log_file_path, "a", encoding="utf-8") as file:
        file.write(message + "\n")


def collect_document_collection_delivery():

    log_file = create_run_log_file()

    write_log(log_file, "=" * 100)
    write_log(
        log_file,
        f"RUN STARTED : {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    write_log(log_file, "=" * 100)

    approved_requests = Request.objects.filter(status="approved")

    inserted_count = 0
    skipped_count = 0

    skipped_no_document = 0
    skipped_validation = 0

    errors = []

    write_log(
        log_file,
        f"TOTAL APPROVED REQUESTS : {approved_requests.count()}"
    )

    for request_obj in approved_requests:

        try:

            document = fetch_document_by_request(
                segment_code=request_obj.segment_code,
                segment_id=request_obj.segment_id,
            )

            if not document:

                skipped_count += 1
                skipped_no_document += 1

                write_log(
                    log_file,
                    f"[SKIPPED - NO DOCUMENT] "
                    f"request_id={request_obj.request_id} "
                    f"segment_code={request_obj.segment_code} "
                    f"segment_id={request_obj.segment_id}"
                )

                continue

            document["request_id"] = request_obj.request_id

            is_valid, error_message = validate_document(document)

            if not is_valid:

                skipped_count += 1
                skipped_validation += 1

                write_log(
                    log_file,
                    f"[SKIPPED - VALIDATION] "
                    f"request_id={request_obj.request_id} "
                    f"policy_number={document.get('policy_number')} "
                    f"reason={error_message}"
                )

                continue
            already_exists = DocumentCollectionDelivery.objects.filter(
            policy_request=request_obj).exists()

            if already_exists:
                  skipped_count += 1
                  write_log(
                    log_file,
                    f"[SKIPPED - ALREADY EXISTS] "
                    f"request_id={request_obj.request_id} "
                    f"segment_code={request_obj.segment_code} "
                    f"segment_id={request_obj.segment_id}"
                )
                  continue

                
            
            DocumentCollectionDelivery.objects.create(
                policy_number=document["policy_number"],
                policy_id=document["policy_id"],
                status=document["status"],
                issue_date=document["issue_date"],
                effective_date=document["effective_date"],
                expiry_date=document["expiry_date"],
                insured=document["insured"],
                beneficiary=document["beneficiary"],
                broker=document["broker"],
                agent_type=document["agent_type"],
                gross_premium=document["gross_premium"],
                net_premium=document["net_premium"],
                gross_premium_lc=document["gross_premium_lc"],
                net_premium_lc=document["net_premium_lc"],
                sum_insured=document["sum_insured"],
                sum_insured_lc=document["sum_insured_lc"],
                fra_status=document["fra_status"],
                branch=document["branch"],
                lob=document["lob"],
                sent_by="TEST",
                sent_date=timezone.now(),
                received_by="TEST",
                received_date=timezone.now(),
                policy_request=request_obj,
            )

            inserted_count += 1

            write_log(
                log_file,
                f"[INSERTED] "
                f"request_id={request_obj.request_id} "
                f"policy_number={document['policy_number']}"
            )

        except Exception as e:

            skipped_count += 1

            error_data = {
                "request_id": request_obj.request_id,
                "segment_code": request_obj.segment_code,
                "segment_id": request_obj.segment_id,
                "error": str(e),
            }

            errors.append(error_data)

            write_log(
                log_file,
                f"[ERROR] "
                f"request_id={request_obj.request_id} "
                f"segment_code={request_obj.segment_code} "
                f"segment_id={request_obj.segment_id} "
                f"error={str(e)}"
            )

    write_log(log_file, "")
    write_log(log_file, "=" * 100)
    write_log(log_file, "RUN SUMMARY")
    write_log(log_file, "=" * 100)

    write_log(
        log_file,
        f"TOTAL APPROVED REQUESTS : {approved_requests.count()}"
    )

    write_log(
        log_file,
        f"INSERTED : {inserted_count}"
    )

    write_log(
        log_file,
        f"SKIPPED : {skipped_count}"
    )

    write_log(
        log_file,
        f"SKIPPED NO DOCUMENT : {skipped_no_document}"
    )

    write_log(
        log_file,
        f"SKIPPED VALIDATION : {skipped_validation}"
    )

    write_log(
        log_file,
        f"ERRORS : {len(errors)}"
    )

    write_log(log_file, "=" * 100)

    return {
        "total_approved_requests": approved_requests.count(),
        "inserted": inserted_count,
        "skipped": skipped_count,
        "skipped_no_document": skipped_no_document,
        "skipped_validation": skipped_validation,
        "errors": errors,
        "log_file": log_file,
    }