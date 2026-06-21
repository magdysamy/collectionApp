import { ApiService } from '../../logic_mod/User/seRequests';
import {
    DocumentCollectionDeliveryData,
    DocumentCollectionDeliveryFilters,
} from './types';

export const documentCollectionDeliveryService = {
    getDocuments: async (filters: DocumentCollectionDeliveryFilters = {}) => {
        const params = new URLSearchParams();

        params.append('page', String(filters.page || 1));
        params.append('page_size', String(filters.page_size || 10));

        if (filters.start_date) params.append('start_date', filters.start_date);
        if (filters.end_date) params.append('end_date', filters.end_date);
        if (filters.customer_segment_code) params.append('customer_segment_code', filters.customer_segment_code);
        if (filters.broker_segment_code) params.append('broker_segment_code', filters.broker_segment_code);
        if (filters.document_number) params.append('document_number', filters.document_number);

        return await ApiService.get<DocumentCollectionDeliveryData>(
            `/collection/get_document_collection_delivery/?${params.toString()}`
        );
    }
};