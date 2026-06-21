import json
import re
import logging
import traceback
from django.conf import settings
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.db import connection
import pandas as pd
import io
from django.http import HttpResponse
from datetime import datetime

logger = logging.getLogger(__name__)


@csrf_exempt
def reports_api(request):
	"""Accepts POST JSON: { date_from: 'dd-mm-yyyy', date_to: 'dd-mm-yyyy', agent_code: '<id>' }
	Runs the reports SQL and returns rows as JSON.
	This view executes a raw SQL query and returns results as a list of dicts.
	"""
	if request.method != 'POST':
		return HttpResponseBadRequest('Only POST allowed')

	try:
		payload = json.loads(request.body.decode('utf-8'))
	except Exception:
		return HttpResponseBadRequest('Invalid JSON body')

	date_from = payload.get('date_from')
	date_to = payload.get('date_to')
	agent_code = payload.get('agent_code')

	# Basic validation: expect dd-mm-yyyy
	date_re = re.compile(r'^\d{2}-\d{2}-\d{4}$')
	if not date_from or not date_to or not date_re.match(date_from) or not date_re.match(date_to):
		return HttpResponseBadRequest('`date_from` and `date_to` are required in dd-mm-yyyy format')

	# Use the SQL provided by the user, replacing bind names with DB-API placeholders (%s)
	# Note: we replace :P_FROM_DATE / :P_TO_DATE / :P_AGT_CODE occurrences with %s
	sql = r"""
SELECT 
    PLC.*, 
    COL_POL.*, 
    (CASE 
        WHEN PLC.STS = 'مسدد' AND COL_POL.COL_SERIAL IS NULL THEN 'Netting' 
        ELSE TO_CHAR(COL_POL.COL_SERIAL)
    END ) FINAL_SERIAL
    FROM 
(Select

FGL.ID POL_ID , 
POL.SEGMENT_CODE ,
cst.name2  cust_name ,
POL.ISSUE_DATE ,
POL.NET_PREMIUM_LC  GROSS_AMOUNT ,
(CASE WHEN  ( CASE WHEN (EXISTS (
        SELECT 1 
        FROM IGENERAL.FGL_NETTINGS N
        WHERE N.IS_DELETED = 0
          AND (N.FGL_TRN_ID = FGL.ID OR N.FGL_TRN_ID2 = FGL.ID)
     )) THEN 'مسدد'
     ELSE 'غير مسدد'
     END) = 'مسدد' AND  POL.NET_PREMIUM_LC  < 0 THEN POL.NET_PREMIUM_LC  
     ELSE 
ROUND((3 - 2 * DETL.DR_CR) * NVL((SELECT SUM(C.AMOUNT_LC)
										   FROM   IGENERAL.FGL_NETTINGS C 
										   WHERE  C.IS_DELETED = 0
										   AND    (C.FGL_TRN_ID =  DETL.FGL_TRN_ID OR  C.FGL_TRN_ID2 =  DETL.FGL_TRN_ID) AND C.FGL_TRD_SERIAL = DETL.SERIAL AND DETL.DR_CR = 1),0)) 
                                           
END  ) GROSS_COLLECTED_AMOUNT  ,

POL.GROSS_PREMIUM_LC  NET_AMOUNT ,

( CASE WHEN  ( CASE WHEN (EXISTS (
        SELECT 1 
        FROM IGENERAL.FGL_NETTINGS N
        WHERE N.IS_DELETED = 0
          AND (N.FGL_TRN_ID = FGL.ID OR N.FGL_TRN_ID2 = FGL.ID)
     )) THEN 'مسدد'
     ELSE 'غير مسدد'
     END) = 'مسدد' AND  POL.GROSS_PREMIUM_LC   < 0 THEN POL.GROSS_PREMIUM_LC 
     ELSE
ROUND (((POL.GROSS_PREMIUM_LC  * ((3 - 2 * DETL.DR_CR) * NVL((SELECT SUM(C.AMOUNT_LC)
										   FROM   IGENERAL.FGL_NETTINGS C 
										   WHERE  C.IS_DELETED = 0
										   AND    (C.FGL_TRN_ID =  DETL.FGL_TRN_ID OR  C.FGL_TRN_ID2 =  DETL.FGL_TRN_ID) AND C.FGL_TRD_SERIAL = DETL.SERIAL AND DETL.DR_CR = 1),0)) ) /POL.NET_PREMIUM_LC 
) ,2) END ) NET_COLLECTED_AMOUNT ,

                          
 ( CASE WHEN (EXISTS (
        SELECT 1 
        FROM IGENERAL.FGL_NETTINGS N
        WHERE N.IS_DELETED = 0
          AND (N.FGL_TRN_ID = FGL.ID OR N.FGL_TRN_ID2 = FGL.ID)
     )) THEN 'مسدد'
     ELSE 'غير مسدد'
     END) STS ,
     
     (  SELECT FCS.NAME  
FROM IGENERAL.FCS_CUSTOMERS FCS,
IGENERAL.GPD_PLC_SHARES BSH
WHERE BSH.FCS_CST_ID = FCS.ID
AND BSH.ROLE_TYPE = 3
AND BSH.GPD_PLC_ID = POL.ID
AND ROWNUM < 2) AGNT_NAME
                          
From IGENERAL.Gpd_Policies Pol ,IGENERAL.Gpd_Installments Ins ,IGENERAL.Gpd_Ins_Shares Shar ,  IGENERAL.Gpd_Vouchers Vou  
,IGENERAL.fgl_transactions FGL,IGENERAL.fgl_trans_details DETL  ,IGENERAL.FCS_CUSTOMERS CST , IGENERAL.GST_CLASSES LOB ,
IGENERAL.CRG_BRANCHES  BR 
WHERE POL.ID=INS.GPD_PLC_ID
AND INS.ID=SHAR.GPD_INS_ID
AND INS.ID=vou.gpd_ins_id 
AND SHAR.ROLE_TYPE IN (1,2)
AND VOU.FGL_TRN_ID=FGL.ID 
AND FGL.ID=DETL.FGL_TRN_id  
AND shar.fcs_cst_id=DETL.FCS_CST_ID
AND LOB.ID = pol.GST_CLS_ID
And Br.Id = Pol.Crg_Brn_Id
AND CST.ID = pol.FCS_CST_ID
AND FGL.FCR_TRT_CODE IN (6,7)
--AND POL.SEGMENT_CODE='P/ENG/EEI/01/2024/2765/R1'
And   Fgl.Is_Deleted = 0  
AND TRUNC(POL.ISSUE_DATE) between to_date(:P_FROM_DATE,'dd-mm-rrrr')  AND to_date(:P_TO_DATE,'dd-mm-rrrr')  
AND FGL.SOURCE = 'GPD'
AND FGL.NOTES NOT LIKE '%Agent Commission%'    
AND (SELECT FCS.ID  
FROM IGENERAL.FCS_CUSTOMERS FCS,
IGENERAL.GPD_PLC_SHARES BSH
WHERE BSH.FCS_CST_ID = FCS.ID
AND BSH.ROLE_TYPE = 3
AND BSH.GPD_PLC_ID = POL.ID
AND ROWNUM < 2) = NVL ( :P_AGT_CODE ,(  SELECT FCS.ID  
FROM IGENERAL.FCS_CUSTOMERS FCS,
IGENERAL.GPD_PLC_SHARES BSH
WHERE BSH.FCS_CST_ID = FCS.ID
AND BSH.ROLE_TYPE = 3
AND BSH.GPD_PLC_ID = POL.ID
AND ROWNUM < 2))
GROUP BY 
POL.SEGMENT_CODE ,
POL.ISSUE_DATE ,
POL.NET_PREMIUM_LC,
FGL.ID,POL.ID,CST.ID, DETL.FGL_TRN_ID,DETL.DR_CR,POL.GROSS_PREMIUM_LC ,DETL.SERIAL,cst.name2) PLC ,
(SELECT NET1.FGL_TRN_ID TRN_POL_ID,
COL.SERIAL  COL_SERIAL ,
col.STATUS_DATE  SETLE_DATE , 
PAY.STATUS_DATE  PAYMENT_DATE ,
( CASE WHEN PAY.STATUS  =1  THEN  'Created'
       WHEN PAY.STATUS =2 THEN     'Submitted'
       WHEN PAY.STATUS =3 THEN     'Approved'
       WHEN PAY.STATUS =4  THEN    'Rejected'
       WHEN PAY.STATUS  =5 THEN     'Settled'
       WHEN PAY.STATUS =6 THEN      'Deleted'
       END ) 
  PAYMENT_STS ,
PAY.SERIAL  COL_PAY
FROM ERP.FGL_NETTINGS NET1 , ERP.FGL_NETTINGS NET2 ,ERP.FCM_COLLECTION COL ,ERP.FCM_COLLECTION PAY 
WHERE NET1.FGL_TRN_ID=NET2.FGL_TRN_ID
AND NET1.FGL_INV_SERIAL=NET2.FGL_INV_SERIAL
AND NET1.FGL_TRN_ID2=COL.FGL_TRN_ID
AND  COL.STATUS=5
AND  COL.ID=PAY.FCM_COL_ID(+) 
GROUP BY NET1.FGL_TRN_ID ,COL.SERIAL ,PAY.SERIAL ,col.STATUS_DATE,
PAY.STATUS_DATE   ,
PAY.STATUS) COL_POL 
WHERE   COL_POL.TRN_POL_ID(+)=PLC.POL_ID
"""

	# Build params in the exact order the named binds appear in the SQL.
	# This query contains repeated binds (e.g. UNION sections) so we must
	# repeat parameter values in the same order as binds appear.
	bind_names = re.findall(r':(P_FROM_DATE|P_TO_DATE|P_AGT_CODE)', sql, flags=re.IGNORECASE)
	if bind_names:
		name_map = {
			'P_FROM_DATE': date_from,
			'P_TO_DATE': date_to,
			'P_AGT_CODE': agent_code,
		}
		# Normalize names to uppercase keys before mapping
		params = [name_map.get(n.upper(), None) for n in bind_names]
	else:
		# back-compat: simple single copy
		params = [date_from, date_to, agent_code]
	

	try:
		with connection.cursor() as cursor:
			# Replace Oracle-style named binds with DB-API style '%s' placeholders
			# then escape other '%' characters so Python %-formatting used internally
			# by Django's Oracle backend won't mistake them for format specifiers.
			# Process order:
			#  1) convert :P_FROM_DATE, :P_TO_DATE, :P_AGT_CODE -> %s
			#  2) temporarily mark %s placeholders so we can safely double all other %
			#  3) double all % characters to escape (%%) and restore %s placeholders
			converted = sql.replace(':P_FROM_DATE', '%s').replace(':P_TO_DATE', '%s').replace(':P_AGT_CODE', '%s')
			placeholder_token = '<<<PCT_S_PLACEHOLDER>>>'
			converted = converted.replace('%s', placeholder_token)
			safe_sql = converted.replace('%', '%%').replace(placeholder_token, '%s')
			logger.debug('Executing reports SQL; params=%s', params)
			# Count %s placeholders so we can detect mismatches causing Oracle backend errors
			placeholder_count = safe_sql.count('%s')
			params_count = len(params)
			logger.debug('Placeholder count=%d params_count=%d', placeholder_count, params_count)
			if placeholder_count != params_count:
				# Return helpful debug information (safe_sql snippet and counts)
				snippet = safe_sql[:1000] + ('...' if len(safe_sql) > 1000 else '')
				msg = f'Placeholder mismatch: {placeholder_count} placeholders vs {params_count} params'
				logger.error(msg)
				return JsonResponse({
					'error': msg,
					'sql_snippet': snippet,
					'params': params,
				}, status=500)
			cursor.execute(safe_sql, params)
			cols = [c[0] for c in cursor.description] if cursor.description else []
			rows = cursor.fetchall()
			# Build a pandas DataFrame from the results for easy export/preview
			logger.debug('Columns: %s', cols)
			logger.debug('Number of rows fetched: %d', len(rows))
			if rows:
				df = pd.DataFrame(rows, columns=cols)
			else:
				df = pd.DataFrame(columns=cols)

			# If client requested a CSV download, return a CSV attachment
			if payload.get('download'):
				# Ensure datetimes and other non-serializables are stringified
				df2 = df.copy()
				for col in df2.columns:
					try:
						if pd.api.types.is_datetime64_any_dtype(df2[col]):
							df2[col] = df2[col].dt.strftime('%Y-%m-%d %H:%M:%S')
						else:
							# convert objects (including Oracle DATE/TIMESTAMP) to str where needed
							df2[col] = df2[col].apply(lambda x: x.isoformat() if hasattr(x, 'isoformat') else x)
					except Exception:
						# fallback: cast column to string
						df2[col] = df2[col].astype(str)

				# Write as UTF-8 with BOM so Excel on Windows opens Arabic correctly
				buf = io.BytesIO()
				df2.to_csv(buf, index=False, encoding='utf-8-sig')
				buf.seek(0)
				ts = datetime.utcnow().strftime('%Y%m%d%H%M%S')
				filename = f'reports_{ts}.csv'
				resp = HttpResponse(buf.getvalue(), content_type='text/csv; charset=utf-8')
				resp['Content-Disposition'] = f'attachment; filename="{filename}"'
				return resp

			# Otherwise return a small preview (first 10 rows) and total count
			preview = df.head(10).where(pd.notnull(df.head(10)), None).to_dict(orient='records')
			response = {'preview': preview, 'total_rows': len(df)}
			return JsonResponse(response, safe=False)
	except Exception as e:
		# Log the exception with traceback
		logger.exception('Error executing reports SQL')
		tb = traceback.format_exc()
		payload = {'error': str(e)}
		# If in debug mode, include the traceback in the response to aid debugging
		if getattr(settings, 'DEBUG', False):
			payload['traceback'] = tb
		# Also include the SQL params for quick inspection (careful in prod)
		payload['params'] = params
		return JsonResponse(payload, status=500)

