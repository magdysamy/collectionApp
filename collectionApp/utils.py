from django.http import JsonResponse
from .models import fglTransactions, fglTransDetails, fgl_sub_transaction_types, fglInvoices, fcmCollections, fcmColSummary, fcmColDetails, fcmColPayments, fgl_nettings,FcrCurrencyRates
from django.db import connection
from django.core.exceptions import ValidationError
from datetime import datetime


def fetch_latest_id():

    id_retrieved = fglTransactions.objects.latest('id')

    journal_no_retrieved = fglTransactions.objects.latest('journal_no')

    # SELECT CONCAT('CN-COL-01-currentYear-currentMonth-' , TO_CHAR(MAX(ID) + 2))  FROM ERP.FGL_TRANSACTIONS
    currentYear = datetime.now().strftime("%y")
    currentMonth = datetime.now().strftime("%m")

    segment_code_conacteneted = f"CN-COL-01-{currentYear}-{currentMonth}-{id_retrieved.id + 2}"

    if fglTransactions.objects.filter(segment_code=segment_code_conacteneted).exists():
        raise ValidationError(
            f"Segment code '{segment_code_conacteneted}' already exists in the system. "
            "Please try the process again. The system will generate a new segment code."
        )

    sub_transaction_types_credit = fgl_sub_transaction_types.objects.filter(fcr_trt_code=7)
    sub_transaction_types_debit = fgl_sub_transaction_types.objects.filter(fcr_trt_code=6)

    ## Get the name of the type
    sub_transaction_types_credit = sub_transaction_types_credit.values('name2')
    sub_transaction_types_debit = sub_transaction_types_debit.values('name2')


    sub_transaction_types_credit_arr = []
    sub_transaction_types_debit_arr = []

    # for sub_transaction_types_credit in sub_transaction_types_credit:
    #     sub_transaction_types_credit_arr.append(sub_transaction_types_credit['name2'])
    
    # for sub_transaction_types_debit in sub_transaction_types_debit:
    #     sub_transaction_types_debit_arr.append(sub_transaction_types_debit['name2'])


    print("=================")
    print(sub_transaction_types_debit_arr)


    context = {
        'max_id': id_retrieved.id + 1,
        'max_journal_no': journal_no_retrieved.journal_no + 1,
        'segment_code': segment_code_conacteneted,
        'sub_transaction_types_credit': sub_transaction_types_credit_arr,
        'sub_transaction_types_debit': sub_transaction_types_debit_arr
    }
    return context


def get_currancy_rate(currency):
    
    rate_obj = FcrCurrencyRates.objects.filter(crg_cur_code=currency).latest('effective_date')
    return rate_obj.exrate




def handle_form_reg(reg_request):

    main_infos = fetch_latest_id()

    
    id_retrieved = main_infos['max_id']
    policy_no = reg_request.SEGMENT_CODE_REST
    client_code = reg_request.AGENT_CODE

    ex_rate = get_currancy_rate(reg_request.CURRENCY)
    # selected_tax_type = request.POST.get('tax_type')
    tax_percentage = reg_request.tax_value
    cost_center_id = reg_request.cost_center
    is_taxable = True if tax_percentage != 0 else False

    journal_no = main_infos['max_journal_no']
    segment_code = main_infos['segment_code']
    transactionType = '7'  # DEBIT
    notes = reg_request.collection_number
    username = reg_request.risk_approver
    total_amount = reg_request.amount_before_tax
    currency_used = reg_request.CURRENCY
    collection_serial = reg_request.Restriction_number

    # select id from fcmCollections where serial = collection_serial
    collection_id = fcmCollections.objects.filter(serial=int(collection_serial), collection_type=2).values('id')

    

    sub_transaction_type_id = 0
    print(f"sub_transaction_type_id: {sub_transaction_type_id}")

    if transactionType == '7':
        # Get the value selected from  the sub_transaction_types_credit select
        sub_transaction_type_credit = reg_request.commission_type 


        sub_transaction_type_id = fgl_sub_transaction_types.objects.filter(name2=sub_transaction_type_credit, fcr_trt_code=7).values('id')
        
    elif transactionType == '6':
        # Get the value selected from  the sub_transaction_types_debit select
        sub_transaction_type_debit = main_infos['sub_transaction_types_debit']

        sub_transaction_type_id = fgl_sub_transaction_types.objects.filter(name2=sub_transaction_type_debit, fcr_trt_code=6).values('id')
    else:
        print("Transaction Type Not Found")

    
    sub_transaction_type_id = sub_transaction_type_id[0]['id']

    print(f"~~~~~~~~~~~~~~~~ {sub_transaction_type_id} ~~~~~~~~~~~~~~~~")


    validate_id = fglTransactions.objects.latest('id')

    print("Extra Validation")
    print(type(validate_id.id + 1))
    print(type(str(id_retrieved)))

    id_retrieved = int(id_retrieved)

    if id_retrieved == (validate_id.id + 1):
        print("Inserting into database")
    else:
        print("Get the max id from the database and increment by 1")
        id_retrieved = fglTransactions.objects.latest('id')
        id_retrieved = id_retrieved.id + 1
    

    currentYear = datetime.now().strftime("%Y")
    currentMonth = datetime.now().strftime("%m")

    with connection.cursor() as cursor:
        client_code = cursor.execute(f"SELECT ID FROM ERP.FCS_CUSTOMERS WHERE SEGMENT_CODE = '{client_code}'")


        client_code = cursor.fetchall()

        client_code = str(client_code[0][0])
        print(f"client_code: {client_code}")


        print(f"Data to enter {id_retrieved}, {journal_no}, {segment_code}")

        if currency_used == 'USD':
            NUMBER_TO_ROUND = 2
        else:
            NUMBER_TO_ROUND = 5

        total_amount_after_round = round(float(total_amount), NUMBER_TO_ROUND)
        if is_taxable:
            tax_perc = float(tax_percentage)
            tax_amount = float(tax_perc)*float(total_amount)
            tax_amount_2 = (0.05*total_amount_after_round)
        else:
            tax_perc = 0.0
            tax_amount = 0.0
            tax_amount_2 = 0.0

        
        total_amount_after_round_ex_rate = round((float(total_amount) * float(ex_rate)), NUMBER_TO_ROUND)
        tax_amount_after_round = round((tax_amount), NUMBER_TO_ROUND)
        tax_amount_after_round_ex_rate = round((tax_amount * float(ex_rate)), NUMBER_TO_ROUND)
        total_amount_after_round_before_tax = round((float(total_amount) - (tax_amount)),NUMBER_TO_ROUND)
        total_amount_after_round_before_tax_ex_rate = round(((float(total_amount) - (tax_amount)) * float(ex_rate)), NUMBER_TO_ROUND)

        foreign_value = total_amount_after_round - tax_amount_2
        foreign_value_in_local = foreign_value * float(ex_rate)

        # Insert into FGL_TRANSACTIONS
        if currency_used == 'EGP':
            cursor.execute(f"""
                INSERT INTO ERP.FGL_TRANSACTIONS 
                VALUES({id_retrieved}, {journal_no}, '{segment_code}', TO_DATE(SYSDATE),'COL', {total_amount_after_round}, '{notes}', NULL,
                0, 1, 0, 0,'{username}', TO_DATE(SYSDATE), NULL, NULL, {int(transactionType)}, {currentYear}, {currentMonth}, 1, 1241, NULL, NULL, NULL, NULL, NULL, NULL, {sub_transaction_type_id}, NULL, NULL, NULL, 1, NULL, TO_DATE(SYSDATE), '{username}', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, 0)
            """)
        else:
            cursor.execute(f"""
                INSERT INTO ERP.FGL_TRANSACTIONS 
                VALUES({id_retrieved}, {journal_no}, '{segment_code}', TO_DATE(SYSDATE),'COL', {foreign_value_in_local}, '{notes}', NULL,
                0, 1, 0, 0,'{username}', TO_DATE(SYSDATE), NULL, NULL, {int(transactionType)}, {currentYear}, {currentMonth}, 1, 1241, NULL, NULL, NULL, NULL, NULL, NULL, {sub_transaction_type_id}, NULL, NULL, NULL, 1, NULL, TO_DATE(SYSDATE), '{username}', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, 0)
            """)

        ## call the procedure named ins inside the package name 'FGL_TRANSACTIONS_TAPI' inside the schema 'ERP'
        # cursor.callproc('FGL_TRANSACTIONS_tapi.ins', [datetime.now(), None, 0, None, journal_no, None, None, 1, notes, datetime.now(), None, None, id_retrieved, None, username, None, None, segment_code, username, currentYear, 0, currentMonth, None, None, 1, 0, datetime.now(), None, None, int(transactionType), 1241, 0, None, None, sub_transaction_type_id, None, None, None, 'COL', None, 1, None, None, total_amount_after_round])

    
        if currency_used == 'EGP' or True:
            cursor.execute(f"""
                INSERT INTO erp.fgl_trans_details
                values(2, 2, TO_DATE(SYSDATE), {tax_amount_after_round}, {tax_amount_after_round_ex_rate}, {round(float(ex_rate),NUMBER_TO_ROUND)}, NULL, 'Income Tax 5%', 0, 1, '{username}', TO_DATE(SYSDATE),
                NULL, NULL, {id_retrieved}, {currentYear}, {currentMonth}, 
                4522, NULL, '{currency_used}', 1, 
                1241, {int(transactionType)}, NULL, 0, NULL, NULL, NULL, NULL, NULL, NULL, {cost_center_id}, NULL, NULL, NULL, '{policy_no}', 1, 
            {tax_amount_after_round_ex_rate}, NULL, {float(tax_perc)}, NULL, 2, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
                NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL)
            """)


            cursor.execute(f"""
                INSERT INTO erp.fgl_trans_details
                values(3, 1, TO_DATE(SYSDATE), {total_amount_after_round}, {total_amount_after_round_ex_rate}, {round(float(ex_rate),NUMBER_TO_ROUND)}, NULL, NULL, 0, 1, '{username}', TO_DATE(SYSDATE),
                NULL, NULL, {id_retrieved}, {currentYear}, {currentMonth}, 
                4616, NULL, '{currency_used}', 1, 
                1241, {int(transactionType)}, NULL, 0, NULL, NULL, NULL, NULL, NULL, NULL, {cost_center_id}, NULL, NULL, NULL, '{policy_no}', NULL, 
            {total_amount_after_round_ex_rate}, NULL, NULL, NULL, 4, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
                NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL)
            """)


            cursor.execute(f"""
                INSERT INTO erp.fgl_trans_details
                values(1, 2, TO_DATE(SYSDATE), {total_amount_after_round_before_tax}, {total_amount_after_round_before_tax_ex_rate}, {round(float(ex_rate),NUMBER_TO_ROUND)}, NULL, '{notes}', 0, 1, '{username}', TO_DATE(SYSDATE),
                NULL, NULL, {id_retrieved}, {currentYear}, {currentMonth}, 
                4507, NULL, '{currency_used}', 1, 
                1241, 7, {client_code}, 0, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '{policy_no}', NULL, 
            {total_amount_after_round_before_tax}, NULL, NULL, NULL, 5, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
                NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL)
            """)
        else:
            cursor.execute(f"""
                INSERT INTO erp.fgl_trans_details
                values(3, 1, TO_DATE(SYSDATE), {foreign_value}, {foreign_value_in_local}, {round(float(ex_rate),NUMBER_TO_ROUND)}, NULL, NULL, 0, 1, '{username}', TO_DATE(SYSDATE),
                NULL, NULL, {id_retrieved}, {currentYear}, {currentMonth}, 
                4616, NULL, '{currency_used}', 1, 
                1241, {int(transactionType)}, NULL, 0, NULL, NULL, NULL, NULL, NULL, NULL, {cost_center_id}, NULL, NULL, NULL, '{policy_no}', NULL, 
            {foreign_value_in_local}, NULL, NULL, NULL, 4, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
                NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL)
            """)


            cursor.execute(f"""
                INSERT INTO erp.fgl_trans_details
                values(1, 2, TO_DATE(SYSDATE), {foreign_value}, {foreign_value_in_local}, {round(float(ex_rate),NUMBER_TO_ROUND)}, NULL, '{notes}', 0, 1, '{username}', TO_DATE(SYSDATE),
                NULL, NULL, {id_retrieved}, {currentYear}, {currentMonth}, 
                4507, NULL, '{currency_used}', 1, 
                1241, 7, {client_code}, 0, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '{policy_no}', NULL, 
            {foreign_value_in_local}, NULL, NULL, NULL, 5, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
                NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL)
            """)

        
        serial_retrieved = fglInvoices.objects.latest('serial')
        serial_retrieved = serial_retrieved.serial + 1

        if currency_used == 'EGP':
            cursor.execute(f"""
                INSERT INTO erp.fgl_invoices
                values ({serial_retrieved}, TO_DATE(SYSDATE), {total_amount_after_round_before_tax}, {total_amount_after_round_before_tax_ex_rate}, {round(float(ex_rate),NUMBER_TO_ROUND)}, 0, TO_DATE(SYSDATE),
                {total_amount_after_round_before_tax_ex_rate}, {id_retrieved}, 1, {client_code}, {int(transactionType)}, NULL)
            """)
        else:
            cursor.execute(f"""
                INSERT INTO erp.fgl_invoices
                values ({serial_retrieved}, TO_DATE(SYSDATE), {foreign_value}, {foreign_value_in_local}, {round(float(ex_rate),NUMBER_TO_ROUND)}, 0, TO_DATE(SYSDATE),
                {total_amount_after_round_before_tax_ex_rate}, {id_retrieved}, 1, {client_code}, {int(transactionType)}, NULL)
            """)





        new_id_col_summary = fcmColSummary.objects.latest('id')
        new_id_col_summary = new_id_col_summary.id + 1


        print(f"new_id_col_summary: {new_id_col_summary}")
        print(f"collection_id: {collection_id[0]['id']}")
        print(f"total_amount: {total_amount}")
        print(f"ex_rate: {ex_rate}")
        print(f"client_code: {client_code}")
        print(f"id_retrieved: {id_retrieved}")
        print(f"username: {username}")
        print(f"currency_used: {currency_used}")
        print(f"serial_retrieved: {serial_retrieved}")
        


        print(f"""
            INSERT INTO ERP.FCM_COL_SUMMARY
            VALUES ({new_id_col_summary}, {collection_id[0]['id']}, 1, 1, {total_amount_after_round_before_tax}, {total_amount_after_round_before_tax_ex_rate}, {round(float(ex_rate),NUMBER_TO_ROUND)}, {client_code}, NULL, 4508,
            {id_retrieved}, 1, {username}, TO_DATE(SYSDATE), NULL, {currency_used}, {serial_retrieved}, 0, 0, {total_amount_after_round_before_tax_ex_rate}, 0, 0)
        """)


        print("~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~")

        if currency_used == 'EGP':
            cursor.execute(f"""
                INSERT INTO ERP.FCM_COL_SUMMARY
                VALUES ({new_id_col_summary}, {collection_id[0]['id']}, 1, 1, {total_amount_after_round_before_tax}, {total_amount_after_round_before_tax_ex_rate}, {round(float(ex_rate),NUMBER_TO_ROUND)}, {client_code}, NULL, 4508,
                {id_retrieved}, 1, '{username}', TO_DATE(SYSDATE), NULL, '{currency_used}', {serial_retrieved}, 0, 0, {total_amount_after_round_before_tax_ex_rate}, 0, 0)
            """)
        else:
            cursor.execute(f"""
                INSERT INTO ERP.FCM_COL_SUMMARY
                VALUES ({new_id_col_summary}, {collection_id[0]['id']}, 1, 1, {foreign_value}, {foreign_value_in_local}, {round(float(ex_rate),NUMBER_TO_ROUND)}, {client_code}, NULL, 4508,
                {id_retrieved}, 1, '{username}', TO_DATE(SYSDATE), NULL, '{currency_used}', {serial_retrieved}, 0, 0, {foreign_value_in_local}, 0, 0)
            """)
        
        new_id_col_details = fcmColDetails.objects.latest('id')
        print(new_id_col_details)
        new_id_col_details = new_id_col_details.id + 1


        if currency_used == 'EGP':
            cursor.execute(f"""
                INSERT INTO ERP.FCM_COL_DETAILS
                VALUES({new_id_col_details}, {collection_id[0]['id']}, {id_retrieved}, 1, {serial_retrieved}, {total_amount_after_round_before_tax}, {total_amount_after_round_before_tax}, {total_amount_after_round_before_tax}, {ex_rate}, {total_amount_after_round_before_tax})
            """)
        else:
            cursor.execute(f"""
                INSERT INTO ERP.FCM_COL_DETAILS
                VALUES({new_id_col_details}, {collection_id[0]['id']}, {id_retrieved}, 1, {serial_retrieved}, {foreign_value_in_local}, 0, {foreign_value}, {ex_rate}, 0)
            """)

        if sub_transaction_type_id == 4 or sub_transaction_type_id == '4':
            cursor.execute(f"""
                INSERT INTO ERP.COLLECTION_COMPLEMENTARY
                VALUES({collection_id[0]['id']}, {id_retrieved}, {total_amount_after_round})
            """)

        sum_col_payments = fcmColDetails.objects.filter(fcm_col_id=collection_id[0]['id']).values('amount')
        sum_col_payments = list(sum_col_payments)

        sum_col_payments_arr = []

        for sum_col_payment in sum_col_payments:
            sum_col_payments_arr.append(sum_col_payment['amount'])

        sum_col_payments = sum(sum_col_payments_arr)

        foreign_summation = fcmColDetails.objects.filter(fcm_col_id=collection_id[0]['id']).values('paid_amount')
        foreign_summation = list(foreign_summation)

        foreign_summation_arr = []

        for foreign_sum in foreign_summation:
            foreign_summation_arr.append(foreign_sum['paid_amount'])

        foreign_summation = sum(foreign_summation_arr)


        if currency_used == 'EGP':
            cursor.execute(f"""
                update ERP.FCM_COL_PAYMENTS
                set amount = {sum_col_payments}, amount_lc = {sum_col_payments}
                where FCM_COL_ID = {collection_id[0]['id']}
            """)


            cursor.execute(f"""
                update erp.fcm_collection
                set total_credit = {sum_col_payments}
                where id = {collection_id[0]['id']}
            """)

            cursor.execute(f"""
                INSERT INTO ERP_DML.FINANCE_CREDIT_NOTE_RECORDS VALUES ('{str(collection_serial)}', '{str(collection_id[0]['id'])}', {float(total_amount)}, '{str(currency_used)}', 1, '{str(transactionType)}')
            """)

        else:
            cursor.execute(f"""
                update ERP.FCM_COL_PAYMENTS
                set amount = {foreign_summation}, amount_lc = {foreign_summation} * EXRATE
                where FCM_COL_ID = {collection_id[0]['id']}
            """)


            cursor.execute(f"SELECT EXRATE FROM ERP.FCM_COL_PAYMENTS WHERE FCM_COL_ID = {collection_id[0]['id']}")


            exrate = cursor.fetchall()

            cursor.execute(f"""
                update erp.fcm_collection
                set total_credit = {foreign_summation} * {exrate[0][0]}
                where id = {collection_id[0]['id']}
            """)


            cursor.execute(f"""
                INSERT INTO ERP_DML.FINANCE_CREDIT_NOTE_RECORDS VALUES ('{str(collection_serial)}', '{str(collection_id[0]['id'])}', {float(total_amount)}, '{str(currency_used)}', {float(ex_rate)}, '{str(transactionType)}')
            """)



        #logger.info(f"Data inserted into fgl_trans_details")

        # Commit changes
        connection.commit()


        # Close the cursor
        cursor.close()

    context = {
    'id_retrieved': id_retrieved,
    'policy_no': policy_no
    }

    

    return JsonResponse(context)

    