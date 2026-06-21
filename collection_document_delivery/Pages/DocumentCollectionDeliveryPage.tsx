import React, { useCallback, useEffect, useState } from 'react';
import {
    FileText,
    Search,
    RefreshCcw,
    ChevronLeft,
    ChevronRight,
    Inbox,
} from 'lucide-react';

import LoadingOverlay from '../../logic_mod/loading-overlay';
import { documentCollectionDeliveryService } from '../logic/api';
import {
    DocumentCollectionDeliveryItem,
    DocumentCollectionDeliveryFilters,
    DocumentCollectionDeliveryPagination,
} from '../logic/types';

const DocumentCollectionDeliveryPage: React.FC = () => {
    const [documents, setDocuments] = useState<DocumentCollectionDeliveryItem[]>([]);
    const [pagination, setPagination] = useState<DocumentCollectionDeliveryPagination | null>(null);
    const [filters, setFilters] = useState<DocumentCollectionDeliveryFilters>({
        page: 1,
        page_size: 10,
    });

    const [selectedIds, setSelectedIds] = useState<Set<number>>(new Set());
    const [isLoading, setIsLoading] = useState(false);
    const [apiError, setApiError] = useState<string | null>(null);

    const fetchDocuments = useCallback(async () => {
        setIsLoading(true);
        setApiError(null);

        try {
            const response = await documentCollectionDeliveryService.getDocuments(filters);

            if (response.success && response.data) {
                setDocuments(response.data.results || []);
                setPagination(response.data.pagination || null);
                setSelectedIds(new Set());
            } else {
                setDocuments([]);
                setPagination(null);
                setApiError(response.error || 'حدث خطأ أثناء تحميل البيانات');
            }
        } catch (error) {
            console.error('Document collection delivery error:', error);
            setApiError('فشل الاتصال بالخادم');
        } finally {
            setIsLoading(false);
        }
    }, [filters]);

    useEffect(() => {
        fetchDocuments();
    }, [fetchDocuments]);

    const handleFilterChange = (field: keyof DocumentCollectionDeliveryFilters, value: string) => {
        setFilters((prev) => ({
            ...prev,
            [field]: value,
            page: 1,
        }));
    };

    const handleSearch = (e: React.FormEvent) => {
        e.preventDefault();
        fetchDocuments();
    };

    const handleReset = () => {
        setFilters({
            page: 1,
            page_size: 10,
        });
    };

    const handlePageChange = (page: number) => {
        setFilters((prev) => ({
            ...prev,
            page,
        }));
    };

    const handlePageSizeChange = (pageSize: number) => {
        setFilters((prev) => ({
            ...prev,
            page: 1,
            page_size: pageSize,
        }));
    };

    const toggleRow = (id: number) => {
        setSelectedIds((prev) => {
            const next = new Set(prev);
            if (next.has(id)) {
                next.delete(id);
            } else {
                next.add(id);
            }
            return next;
        });
    };

    const toggleAll = () => {
        if (documents.length === 0) return;

        const allSelected = documents.every((doc) => selectedIds.has(doc.id));

        if (allSelected) {
            setSelectedIds(new Set());
        } else {
            setSelectedIds(new Set(documents.map((doc) => doc.id)));
        }
    };

    const formatDate = (dateStr?: string) => {
        if (!dateStr) return '-';
        try {
            return new Date(dateStr).toLocaleDateString('en-GB');
        } catch {
            return dateStr;
        }
    };

    const formatNumber = (value?: number) => {
        if (value === null || value === undefined) return '-';
        return Number(value).toLocaleString('en-US');
    };

    const currentPage = pagination?.page || filters.page || 1;
    const totalPages = pagination?.total_pages || 1;

    return (
        <LoadingOverlay
            isLoading={isLoading}
            message="Loading document collection delivery..."
            error={apiError}
            onErrorClose={() => setApiError(null)}
        >
            <div className="container-fluid py-4" style={{ backgroundColor: '#f8f9fa', minHeight: '100vh' }}>
                <div className="d-flex justify-content-between align-items-center mb-4 px-3">
                    <div>
                        <h2 className="fw-bold text-primary mb-1 d-flex align-items-center gap-2">
                            <FileText size={28} />
                            Document Collection Delivery
                        </h2>
                        <p className="text-muted mb-0">
                            View FRA accepted and printed documents prepared for Collection Department.
                        </p>
                    </div>

                    <div className="bg-white p-3 rounded-3 shadow-sm">
                        <h4 className="fw-bold mb-0">{pagination?.total_records || 0}</h4>
                        <small className="text-muted">Total Records</small>
                    </div>
                </div>

                <div className="card border-0 shadow-sm mb-3 rounded-3">
                    <div className="card-body p-3">
                        <form onSubmit={handleSearch}>
                            <div className="row g-3">
                                <div className="col-md-2">
                                    <label className="form-label small fw-bold">Start Date</label>
                                    <input
                                        type="date"
                                        className="form-control"
                                        value={filters.start_date || ''}
                                        onChange={(e) => handleFilterChange('start_date', e.target.value)}
                                    />
                                </div>

                                <div className="col-md-2">
                                    <label className="form-label small fw-bold">End Date</label>
                                    <input
                                        type="date"
                                        className="form-control"
                                        value={filters.end_date || ''}
                                        onChange={(e) => handleFilterChange('end_date', e.target.value)}
                                    />
                                </div>

                                <div className="col-md-2">
                                    <label className="form-label small fw-bold">Document No.</label>
                                    <input
                                        type="text"
                                        className="form-control"
                                        placeholder="Policy / Endorsement No."
                                        value={filters.document_number || ''}
                                        onChange={(e) => handleFilterChange('document_number', e.target.value)}
                                    />
                                </div>

                                <div className="col-md-2">
                                    <label className="form-label small fw-bold">Customer Segment</label>
                                    <input
                                        type="text"
                                        className="form-control"
                                        value={filters.customer_segment_code || ''}
                                        onChange={(e) => handleFilterChange('customer_segment_code', e.target.value)}
                                    />
                                </div>

                                <div className="col-md-2">
                                    <label className="form-label small fw-bold">Broker Segment</label>
                                    <input
                                        type="text"
                                        className="form-control"
                                        value={filters.broker_segment_code || ''}
                                        onChange={(e) => handleFilterChange('broker_segment_code', e.target.value)}
                                    />
                                </div>

                                <div className="col-md-2 d-flex align-items-end gap-2">
                                    <button type="submit" className="btn btn-primary w-100 d-flex align-items-center justify-content-center gap-2">
                                        <Search size={17} />
                                        Search
                                    </button>

                                    <button type="button" className="btn btn-outline-secondary" onClick={handleReset}>
                                        <RefreshCcw size={17} />
                                    </button>
                                </div>
                            </div>
                        </form>
                    </div>
                </div>

                <div className="card border-0 shadow-sm rounded-3 overflow-hidden">
                    <div className="card-header bg-white border-0 p-3 d-flex justify-content-between align-items-center">
                        <div>
                            <span className="fw-bold">Documents</span>
                            <span className="text-muted small ms-2">
                                Selected: {selectedIds.size}
                            </span>
                        </div>

                        <button
                            className="btn btn-success btn-sm"
                            disabled={selectedIds.size === 0}
                            title="Out of scope for Stage 1"
                        >
                            Send to Collection ({selectedIds.size})
                        </button>
                    </div>

                    <div className="table-responsive">
                        <table className="table table-hover align-middle mb-0">
                            <thead className="table-light">
                                <tr>
                                    <th style={{ width: '40px' }}>
                                        <input
                                            type="checkbox"
                                            checked={documents.length > 0 && documents.every((doc) => selectedIds.has(doc.id))}
                                            onChange={toggleAll}
                                        />
                                    </th>
                                    <th>Policy No.</th>
                                    <th>Insured</th>
                                    <th>Beneficiary</th>
                                    <th>Issue Date</th>
                                    <th>LOB</th>
                                    <th>Gross Premium</th>
                                    <th>Net Premium</th>
                                    <th>FRA Status</th>
                                    <th>Status</th>
                                </tr>
                            </thead>

                            <tbody>
                                {documents.length > 0 ? (
                                    documents.map((doc) => (
                                        <tr key={doc.id}>
                                            <td>
                                                <input
                                                    type="checkbox"
                                                    checked={selectedIds.has(doc.id)}
                                                    onChange={() => toggleRow(doc.id)}
                                                />
                                            </td>
                                            <td className="fw-bold text-primary">{doc.policy_number}</td>
                                            <td>{doc.insured}</td>
                                            <td>{doc.beneficiary}</td>
                                            <td>{formatDate(doc.issue_date)}</td>
                                            <td>{doc.lob}</td>
                                            <td>{formatNumber(doc.gross_premium)}</td>
                                            <td>{formatNumber(doc.net_premium)}</td>
                                            <td>
                                                <span className="badge bg-success bg-opacity-10 text-success border border-success border-opacity-25">
                                                    {doc.fra_status}
                                                </span>
                                            </td>
                                            <td>
                                                <span className="badge bg-primary bg-opacity-10 text-primary border border-primary border-opacity-25">
                                                    {doc.status}
                                                </span>
                                            </td>
                                        </tr>
                                    ))
                                ) : (
                                    <tr>
                                        <td colSpan={10} className="py-5 text-center">
                                            <div className="d-flex flex-column align-items-center text-muted">
                                                <div className="bg-light p-4 rounded-circle mb-3">
                                                    <Inbox size={48} />
                                                </div>
                                                <h5 className="fw-bold">No documents found</h5>
                                                <p className="mb-0">Try changing filters or run the collection service.</p>
                                            </div>
                                        </td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>

                    <div className="card-footer bg-white border-0 p-3 d-flex flex-column flex-md-row justify-content-between align-items-center gap-3">
                        <div className="text-muted small">
                            Page <span className="fw-bold text-dark">{currentPage}</span> of{' '}
                            <span className="fw-bold text-dark">{totalPages}</span>
                        </div>

                        <div className="d-flex align-items-center gap-3">
                            <div className="d-flex align-items-center gap-2">
                                <small className="text-muted">Rows:</small>
                                <select
                                    className="form-select form-select-sm"
                                    style={{ width: '80px' }}
                                    value={filters.page_size || 10}
                                    onChange={(e) => handlePageSizeChange(Number(e.target.value))}
                                >
                                    <option value="5">5</option>
                                    <option value="10">10</option>
                                    <option value="20">20</option>
                                    <option value="50">50</option>
                                    <option value="100">100</option>
                                </select>
                            </div>

                            <nav>
                                <ul className="pagination pagination-sm mb-0">
                                    <li className={`page-item ${!pagination?.has_previous ? 'disabled' : ''}`}>
                                        <button
                                            className="page-link"
                                            onClick={() => handlePageChange(currentPage - 1)}
                                            disabled={!pagination?.has_previous}
                                        >
                                            <ChevronLeft size={16} />
                                        </button>
                                    </li>

                                    <li className="page-item active">
                                        <button className="page-link">{currentPage}</button>
                                    </li>

                                    <li className={`page-item ${!pagination?.has_next ? 'disabled' : ''}`}>
                                        <button
                                            className="page-link"
                                            onClick={() => handlePageChange(currentPage + 1)}
                                            disabled={!pagination?.has_next}
                                        >
                                            <ChevronRight size={16} />
                                        </button>
                                    </li>
                                </ul>
                            </nav>
                        </div>
                    </div>
                </div>
            </div>
        </LoadingOverlay>
    );
};

export default DocumentCollectionDeliveryPage;