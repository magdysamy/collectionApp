export interface DocumentCollectionDeliveryItem {
    id: number;

    policy_number: string;
    policy_id: number;
    status: string;

    issue_date: string;
    effective_date: string;
    expiry_date: string;

    insured: string;
    beneficiary: string;
    broker: string;
    agent_type: string;

    gross_premium: number;
    net_premium: number;
    gross_premium_lc: number;
    net_premium_lc: number;

    sum_insured: number;
    sum_insured_lc: number;

    fra_status: string;
    branch: string;
    lob: string;

    sent_by: string;
    sent_date: string;

    received_by: string;
    received_date: string;

    request_id: number;
    requested_by: string;
}

export interface DocumentCollectionDeliveryPagination {
    page: number;
    page_size: number;
    total_pages: number;
    total_records: number;
    has_next: boolean;
    has_previous: boolean;
}

export interface DocumentCollectionDeliveryData {
    results: DocumentCollectionDeliveryItem[];
    pagination: DocumentCollectionDeliveryPagination;
}

export interface DocumentCollectionDeliveryFilters {
    start_date?: string;
    end_date?: string;

    customer_segment_code?: string;
    broker_segment_code?: string;

    document_number?: string;

    page?: number;
    page_size?: number;
}