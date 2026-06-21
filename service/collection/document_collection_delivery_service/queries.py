from django.db import connection


GET_POLICY_DOCUMENT_QUERY = """
SELECT
    p.POLICY_NO                        AS policy_number,
    p.INTERNAL_REF_NO                  AS policy_id,
    'READY'                            AS status,
    p.ISSUE_DATE                       AS issue_date,
    p.COVERAGE_START_DATE              AS effective_date,
    p.COVERAGE_END_DATE                AS expiry_date,
    p.CUSTOMER_NAME                    AS insured,
    NVL(b.BENIFICIARY_NAME, 'TEST')    AS beneficiary,
    'TEST'                             AS broker,
    'TEST'                             AS agent_type,
    gp.NET_PREMIUM                     AS gross_premium,
    gp.GROSS_PREMIUM                   AS net_premium,
    gp.NET_PREMIUM_LC                  AS gross_premium_lc,
    gp.GROSS_PREMIUM_LC                AS net_premium_lc,
    gp.SUMINSURED                      AS sum_insured,
    gp.SUMINSURED_LC                   AS sum_insured_lc,
    p.FRA_DISCRIPTION                  AS fra_status,
    (select br.NAME 
    from igeneral.CRG_BRANCHES br 
    where gp.CRG_BRN_ID=br.id)         AS branch,
    p.SECTOR                           AS lob
FROM erp_dml.FRA_ADD_POLICY p
LEFT JOIN erp_dml.FRA_BENEFICIARIES b
    ON p.INTERNAL_REF_NO = b.BENIFICARY_ID_POLICY
LEFT JOIN igeneral.gpd_policies gp
    ON p.INTERNAL_REF_NO = gp.ID
WHERE gp.IS_PRINTED = 1
  AND p.FRA_DISCRIPTION IN (
    'Policy created successfully',
    'Sucessful'
)
  AND p.POLICY_NO = :segment_code
  AND p.INTERNAL_REF_NO = :segment_id
"""


GET_ENDORSEMENT_DOCUMENT_QUERY = """
SELECT
    p.ENDORSEMENT_NO                   AS policy_number   ,
    gp.id                              AS policy_id,
    'READY'                            AS status,
    gp.ISSUE_DATE                       AS issue_date,
    gp.EFFECTIVE_DATE              AS effective_date,
    gp.EXPIRY_DATE                AS expiry_date,
    (select cu.name from erp.fcs_customers cu where cu.id=gp.FCS_CST_ID)                    AS insured,
    NVL(b.BENIFICIARY_NAME, 'TEST')    AS beneficiary,
    'TEST'                             AS broker,
    'TEST'                             AS agent_type,
    gp.NET_PREMIUM                     AS gross_premium,
    gp.GROSS_PREMIUM                   AS net_premium,
    gp.NET_PREMIUM_LC                  AS gross_premium_lc,
    gp.GROSS_PREMIUM_LC                AS net_premium_lc,
    gp.SUMINSURED                      AS sum_insured,
    gp.SUMINSURED_LC                   AS sum_insured_lc,
    p.FRA_DESCRIPTION                  AS fra_status,
    (select br.NAME 
    from igeneral.CRG_BRANCHES br 
    where gp.CRG_BRN_ID=br.id)         AS branch,
    p.ENDORSEMENT_TYPE                          AS lob
FROM erp_dml.FRA_ADD_ENDORSEMENT_FINAL_24 p

LEFT JOIN erp_dml.FRA_BENEFECIARIES_ENDORSEMENTS_24 b
    ON p.BENEFICIARIES_ARRAY_ID = b.BENIFICARY_ID_POLICY
LEFT JOIN igeneral.gpd_policies gp
    ON p.ENDORSEMENT_NO = gp.SEGMENT_CODE
WHERE gp.IS_PRINTED = 1
  AND p.FRA_DESCRIPTION IN (
    'Policy Endorsements created seccessfully',
    'Policy endorsement created successfully'
)

  AND p.ENDORSEMENT_NO= :segment_code
  AND gp.id= :segment_id
"""


def _fetch_one(query, segment_code, segment_id):
    with connection.cursor() as cursor:
        cursor.execute(
            query,
            {
                "segment_code": segment_code,
                "segment_id": segment_id,
            }
        )

        columns = [col[0].lower() for col in cursor.description]
        row = cursor.fetchone()

    if not row:
        return None

    return dict(zip(columns, row))


def fetch_policy_document_by_request(segment_code, segment_id):
    return _fetch_one(
        GET_POLICY_DOCUMENT_QUERY,
        segment_code,
        segment_id
    )


def fetch_endorsement_document_by_request(segment_code, segment_id):
    return _fetch_one(
        GET_ENDORSEMENT_DOCUMENT_QUERY,
        segment_code,
        segment_id
    )


def fetch_document_by_request(segment_code, segment_id):
    document = fetch_policy_document_by_request(
        segment_code,
        segment_id
    )

    if document:
        return document

    return fetch_endorsement_document_by_request(
        segment_code,
        segment_id
    )