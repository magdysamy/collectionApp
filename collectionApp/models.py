from django.db import models
from fraUwApp.models import fraUser


# Create your models here.


class EditStatusOfRequest(models.Model):
    request_table = models.CharField(max_length=50)  
    request_id = models.PositiveIntegerField()     
    requester = models.ForeignKey(fraUser, on_delete=models.CASCADE , related_name='requested_requests')
    request_date = models.DateTimeField(auto_now_add=True)
    edited_by = models.ForeignKey(fraUser, on_delete=models.CASCADE , related_name='edited_requests')
    edited_at = models.DateTimeField(auto_now_add=True)
    previous_status = models.CharField(max_length=100)
    new_status = models.CharField(max_length=100)
    comments = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=50, choices=[('pending', 'Pending'), ('done', 'Done'), ('rejected', 'Rejected')], default='pending')
    comments_updated = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"EditStatusOfRequest {self.id} for Request {self.request.id}"
from django.db import models

# Create your models here.
class fglTransactions(models.Model):
    id = models.IntegerField(primary_key=True)
    journal_no = models.IntegerField()
    segment_code = models.CharField(max_length=100)
    journal_date = models.DateField()
    source = models.CharField(max_length=30)
    total_amount = models.DecimalField(max_digits=18, decimal_places=3)
    notes = models.CharField(max_length=4000)
    notes2 = models.CharField(max_length=4000)
    is_reverse = models.IntegerField()
    is_posted = models.IntegerField()
    is_printed = models.IntegerField()
    is_deleted = models.IntegerField()
    created_by = models.CharField(max_length=20)
    creation_date = models.DateField()
    modified_by = models.CharField(max_length=20)
    modification_date = models.DateField()
    fcr_trt_code = models.CharField(max_length=6)
    fcr_fyr_year = models.IntegerField()
    fcr_prd_month = models.IntegerField()
    crg_com_id = models.IntegerField()
    crg_brn_id = models.IntegerField()
    fgl_trn_id = models.IntegerField()
    fgl_csh_id = models.IntegerField()
    fcs_ctr_id = models.IntegerField()
    fcr_col_code = models.IntegerField()
    doc_path = models.CharField(max_length=512)
    fgl_sty_id = models.IntegerField()
    extra_attribute = models.CharField(max_length=100)
    old_segment_code = models.CharField(max_length=1000)
    insurance_id = models.CharField(max_length=100)
    trn_serial = models.IntegerField()
    translation_date = models.DateField()
    posting_date = models.DateField()
    posted_by = models.CharField(max_length=200)
    reversing_date = models.DateField()
    reversed_by = models.CharField(max_length=200)
    copying_date = models.DateField()
    copied_by = models.CharField(max_length=200)
    deleted_date = models.DateField()
    deleted_by = models.CharField(max_length=200)
    efaw_ref_no = models.CharField(max_length=100)
    allow_update_close_year = models.IntegerField()
    is_e_envoice = models.IntegerField()

    class Meta:
        db_table = 'FGL_TRANSACTIONS'
        managed = False         # Tell Django not to manage this table
    
    def __str__(self):
        return self.segment_code
    


class FcrCurrencyRates(models.Model):
    id = models.DecimalField(primary_key=True, max_digits=15, decimal_places=0)
    exrate = models.DecimalField(max_digits=15, decimal_places=5)
    effective_date = models.DateField()
    created_by = models.CharField(max_length=20)
    created_date = models.DateField()
    modified_by = models.CharField(max_length=20, null=True, blank=True)
    modified_date = models.DateField(null=True, blank=True)
    crg_cur_code = models.CharField(max_length=6)
    crg_com_id = models.DecimalField(max_digits=5, decimal_places=0)
    crg_brn_id = models.DecimalField(max_digits=5, decimal_places=0, null=True, blank=True)

    class Meta:
        db_table = 'FCR_CURRENCY_RATES'
        managed = False

    def __str__(self):
        return self.crg_cur_code
    
class fglTransDetails(models.Model):
    serial = models.IntegerField(primary_key=True)
    dr_cr = models.CharField(max_length=1)
    journal_date = models.DateField()
    amount = models.DecimalField(max_digits=18, decimal_places=3)
    amount_lc = models.DecimalField(max_digits=18, decimal_places=3)
    exrate = models.DecimalField(max_digits=18, decimal_places=3)
    payment_method = models.CharField(max_length=30)
    notes = models.CharField(max_length=4000)
    is_deleted = models.IntegerField()
    is_posted = models.IntegerField()
    created_by = models.CharField(max_length=20)
    creation_date = models.DateField()
    modified_by = models.CharField(max_length=20)
    modification_date = models.DateField()
    fgl_trn_id = models.IntegerField()
    fcr_fyr_year = models.IntegerField()
    fcr_prd_month = models.IntegerField()
    fgl_coa_id = models.IntegerField()
    fgl_cel_id = models.IntegerField()
    crg_cur_code = models.CharField(max_length=3)
    crg_com_id = models.IntegerField()
    crg_brn_id = models.IntegerField()
    fcr_trt_code = models.CharField(max_length=6)
    fcs_cst_id = models.IntegerField()
    trigger_flag = models.IntegerField()
    credit_card_no = models.CharField(max_length=20)
    fgl_crcd_code = models.CharField(max_length=3)
    payee = models.CharField(max_length=100)
    bank_ref = models.CharField(max_length=100)
    bank_date = models.DateField()
    eft_no = models.CharField(max_length=20)
    fgl_cpc_id = models.IntegerField()
    vat = models.DecimalField(max_digits=18, decimal_places=3)
    fgl_chq_id = models.IntegerField()
    fcs_agt_id = models.IntegerField()
    reference_no = models.CharField(max_length=100)
    fgl_trd_serial = models.IntegerField()
    amount_co = models.DecimalField(max_digits=18, decimal_places=3)
    extra_attribute = models.CharField(max_length=100)
    tax_percentage = models.DecimalField(max_digits=18, decimal_places=3)
    data_mig = models.IntegerField()
    fgl_det_type = models.CharField(max_length=1)
    sales_tax_percentage = models.DecimalField(max_digits=18, decimal_places=3)
    tolerance_fgl_trd_serial = models.IntegerField()
    export_payment = models.IntegerField()
    on_our_behalf = models.IntegerField()
    fgl_csh_id = models.IntegerField()
    fgl_drawee_bnk_code = models.CharField(max_length=3)
    fgl_drawee_bbr_code = models.CharField(max_length=3)
    tax_code = models.CharField(max_length=3)
    bank_code = models.CharField(max_length=3)
    bnk_brn_code = models.CharField(max_length=3)
    iban_no = models.CharField(max_length=30)   
    fgl_card_hol_bnk = models.CharField(max_length=100)
    deposit_date = models.DateField()
    sales_channel = models.CharField(max_length=100)
    fcs_cst_bnk_id = models.IntegerField()
    amount_islamic_dinar = models.DecimalField(max_digits=18, decimal_places=3)
    is_multiple_agent = models.IntegerField()
    orig_fgl_coa_id = models.IntegerField()
    orig_cheque_no = models.CharField(max_length=20)


    class Meta:
        db_table = 'FGL_TRANS_DETAILS'
        managed = False         # Tell Django not to manage this table
    
    def __str__(self):
        return str(self.serial)
    

class fglInvoices(models.Model):
    serial = models.IntegerField(primary_key=True)
    due_date = models.DateField()
    amount = models.DecimalField(max_digits=18, decimal_places=3)
    amount_lc = models.DecimalField(max_digits=18, decimal_places=3)
    exrate = models.DecimalField(max_digits=18, decimal_places=3)
    status = models.CharField(max_length=1)
    status_date = models.DateField()
    due_amount = models.DecimalField(max_digits=18, decimal_places=3)
    fgl_trn_id = models.IntegerField()
    fgl_trd_serial = models.IntegerField()
    fcs_cst_id = models.IntegerField()
    fcr_trt_code = models.CharField(max_length=6)
    due_amount_fc = models.DecimalField(max_digits=18, decimal_places=3)

    class Meta:
        db_table = 'FGL_INVOICES'
        managed = False         # Tell Django not to manage this table
    
    def __str__(self):
        return str(self.serial)
    


class fcmCollections(models.Model):
    id = models.IntegerField(primary_key=True)
    serial = models.IntegerField()
    status_date = models.DateField()
    status = models.CharField(max_length=1)
    total_debit = models.DecimalField(max_digits=18, decimal_places=3)
    total_credit = models.DecimalField(max_digits=18, decimal_places=3)
    fcs_cst_id = models.IntegerField()
    crg_com_id = models.IntegerField()
    created_by = models.CharField(max_length=20)
    creation_date = models.DateField()
    modified_by = models.CharField(max_length=20)
    modification_date = models.DateField()
    collection_type = models.CharField(max_length=1)
    fgl_trn_id = models.IntegerField()
    include_jv = models.IntegerField()
    fcs_agt_id = models.IntegerField()
    trans_type = models.CharField(max_length=1)
    fgl_csh_id = models.IntegerField()
    notes = models.CharField(max_length=4000)
    fcr_col_code = models.IntegerField()
    source = models.CharField(max_length=30)
    include_rv = models.IntegerField()
    include_pv = models.IntegerField()
    policy_no = models.CharField(max_length=100)
    fcm_col_id = models.IntegerField()
    discard_exceeded_amount = models.IntegerField()
    notes2 = models.CharField(max_length=4000)
    crg_brn_id = models.IntegerField()
    approval_notes = models.CharField(max_length=4000)
    using_claims_refund = models.IntegerField()
    calc_flag = models.IntegerField()
    is_subsidary_cst = models.IntegerField()
    group_result_by = models.CharField(max_length=1)
    import_fc_lc_flag = models.IntegerField()

    class Meta:
        db_table = 'FCM_COLLECTION'
        managed = False         # Tell Django not to manage this table

    def __str__(self):
        return str(self.serial)

class fcmColSummary(models.Model):
    id = models.IntegerField(primary_key=True)
    fcm_col_id = models.IntegerField()
    fcm_pay_serial = models.IntegerField()
    dr_cr = models.CharField(max_length=1)
    amount = models.DecimalField(max_digits=18, decimal_places=3)
    amount_lc = models.DecimalField(max_digits=18, decimal_places=3)
    exrate = models.DecimalField(max_digits=18, decimal_places=3)
    fcs_cst_id = models.IntegerField()
    fcs_agt_id = models.IntegerField()
    fgl_coa_id = models.IntegerField()
    fgl_trn_id = models.IntegerField()
    fgl_trd_serial = models.IntegerField()
    created_by = models.CharField(max_length=20)
    creation_date = models.DateField()
    trn_fgl_trd_serial = models.IntegerField()
    crg_cur_code = models.CharField(max_length=3)
    fgl_inv_serial = models.IntegerField()
    is_deleted = models.IntegerField()
    doe_amount = models.DecimalField(max_digits=18, decimal_places=3)
    amount2 = models.DecimalField(max_digits=18, decimal_places=3)
    amount_lc_rounded = models.DecimalField(max_digits=18, decimal_places=3)
    amount_lc_altered = models.DecimalField(max_digits=18, decimal_places=3)

    class Meta:
        db_table = 'FCM_COL_SUMMARY'
        managed = False         # Tell Django not to manage this table

    def __str__(self):
        return str(self.id)
    

class fcmColDetails(models.Model):
    id = models.IntegerField(primary_key=True)
    fcm_col_id = models.IntegerField()
    fgl_trn_id = models.IntegerField()
    fgl_trd_serial = models.IntegerField()
    fgl_inv_serial = models.IntegerField()
    amount = models.DecimalField(max_digits=18, decimal_places=3)
    due_amount = models.DecimalField(max_digits=18, decimal_places=3)
    paid_amount = models.DecimalField(max_digits=18, decimal_places=3)
    exrate = models.DecimalField(max_digits=18, decimal_places=3)
    virtual_due_amount = models.DecimalField(max_digits=18, decimal_places=3)

    class Meta:
        db_table = 'FCM_COL_DETAILS'
        managed = False         # Tell Django not to manage this table

    def __str__(self):
        return str(self.id)
    
class fcmColPayments(models.Model):
    serial = models.IntegerField(primary_key=True)
    fcm_col_id = models.IntegerField()
    payment_method = models.CharField(max_length=30)
    amount = models.DecimalField(max_digits=18, decimal_places=3)
    amount_lc = models.DecimalField(max_digits=18, decimal_places=3)
    exrate = models.DecimalField(max_digits=18, decimal_places=3)
    crg_cur_code = models.CharField(max_length=3)
    bank_ref = models.CharField(max_length=100)
    bank_date = models.DateField()
    eft_no = models.CharField(max_length=20)
    fgl_crcd_code = models.CharField(max_length=3)
    credit_card_no = models.CharField(max_length=20)
    cheque_no = models.CharField(max_length=20)
    due_date = models.DateField()
    fgl_bnk_code = models.CharField(max_length=3)
    fgl_bbr_code = models.CharField(max_length=3)
    pdc_flag = models.IntegerField()
    payee = models.CharField(max_length=100)
    fgl_coa_id = models.IntegerField()
    created_by = models.CharField(max_length=20)
    creation_date = models.DateField()
    tolerance_amount = models.DecimalField(max_digits=18, decimal_places=3)
    tolerance_fgl_coa_id = models.IntegerField()
    reference_no = models.CharField(max_length=100)
    tolerance_fgl_cpc_id = models.IntegerField()
    payment_flag = models.IntegerField()
    is_beneficiary = models.IntegerField()
    bank_name = models.CharField(max_length=100)
    due_amount = models.DecimalField(max_digits=18, decimal_places=3)
    amount_after_exlude = models.DecimalField(max_digits=18, decimal_places=3)
    fcs_cst_id = models.IntegerField()
    fgl_chq_out_id = models.IntegerField()
    notes = models.CharField(max_length=4000)
    tolerance_amount_lc = models.DecimalField(max_digits=18, decimal_places=3)
    tolerance_exrate = models.DecimalField(max_digits=18, decimal_places=3)
    tolerance_crg_cur_code = models.CharField(max_length=3)
    due_amount_fc = models.DecimalField(max_digits=18, decimal_places=3)
    on_our_behalf = models.IntegerField()
    export_payment = models.IntegerField()
    deposit_in_account = models.IntegerField()
    fgl_drawee_bnk_code = models.CharField(max_length=3)
    fgl_drawee_bbr_code = models.CharField(max_length=3)
    fgl_drawee_id = models.IntegerField()
    endorsed_to = models.CharField(max_length=100)
    fgl_card_hol_bnk = models.CharField(max_length=100)
    deposit_date = models.DateField()
    translation_date = models.DateField()
    fcs_cst_bnk_id = models.IntegerField()

    class Meta:
        db_table = 'FCM_COL_PAYMENTS'
        managed = False         # Tell Django not to manage this table

    def __str__(self):
        return str(self.serial)


class fgl_sub_transaction_types(models.Model):
    id = models.IntegerField(primary_key=True)
    serial = models.IntegerField()
    code = models.CharField(max_length=6)
    name = models.CharField(max_length=100)
    name2 = models.CharField(max_length=100)
    cam_app_id = models.IntegerField()
    fcr_trt_code = models.CharField(max_length=6)
    fgl_sty_id = models.IntegerField()

    class Meta:
        db_table = 'FGL_SUB_TRANSACTION_TYPES'
        managed = False         # Tell Django not to manage this table

    def __str__(self):
        return str(self.id)


class fgl_nettings(models.Model):
    id = models.IntegerField(primary_key=True)
    netting_no = models.IntegerField()
    netting_type = models.CharField(max_length=1)
    amount_lc = models.DecimalField(max_digits=18, decimal_places=3)
    netting_date = models.DateField()
    fgl_trn_id = models.IntegerField()
    fgl_trd_serial = models.IntegerField()
    fgl_trn_id2 = models.IntegerField()
    fgl_trd_serial2 = models.IntegerField()
    fgl_inv_serial = models.IntegerField()
    fgl_inv_serial2 = models.IntegerField()
    fgl_chi_id = models.IntegerField()
    is_deleted = models.IntegerField()
    adj_fgl_trn_id = models.IntegerField()
    created_by = models.CharField(max_length=20)
    modified_by = models.CharField(max_length=20)
    modification_date = models.DateField()
    creation_date = models.DateField()
    amount = models.DecimalField(max_digits=18, decimal_places=3)
    amount2 = models.DecimalField(max_digits=18, decimal_places=3)
    udoe_fgl_trn_id = models.IntegerField()

    class Meta:
        db_table = 'FGL_NETTINGS'
        managed = False         # Tell Django not to manage this table

    def __str__(self):
        return str(self.id)

class DocumentCollectionDelivery(models.Model):
    policy_number = models.CharField(max_length=50)
    policy_id = models.IntegerField()
    status = models.CharField(max_length=20)

    issue_date = models.DateField()
    effective_date = models.DateField()
    expiry_date = models.DateField()

    insured = models.CharField(max_length=255)
    beneficiary = models.CharField(max_length=255)
    broker = models.CharField(max_length=255)
    agent_type = models.CharField(max_length=50)

    gross_premium = models.DecimalField(max_digits=20, decimal_places=2)
    net_premium = models.DecimalField(max_digits=20, decimal_places=2)
    gross_premium_lc = models.DecimalField(max_digits=20, decimal_places=2)
    net_premium_lc = models.DecimalField(max_digits=20, decimal_places=2)
    sum_insured = models.DecimalField(max_digits=20, decimal_places=2)
    sum_insured_lc = models.DecimalField(max_digits=20, decimal_places=2)

    fra_status = models.CharField(max_length=50)
    branch = models.CharField(max_length=50)
    lob = models.CharField(max_length=50)

    sent_by = models.CharField(max_length=50)
    sent_date = models.DateTimeField()
    received_by = models.CharField(max_length=50)
    received_date = models.DateTimeField()

    policy_request = models.ForeignKey(
        'fraUwApp.Request',
        on_delete=models.CASCADE
    )

    class Meta:
        db_table = 'DOCUMENT_COLLECTION_DELIVERY'

    def __str__(self):
        return self.policy_number