import io
import os
from base64 import b64encode,b64decode
import frappe
from pyqrcode import create as qr_create
from frappe.utils.file_manager import save_file
from frappe.utils import flt
from decimal import Decimal, ROUND_HALF_UP

@frappe.whitelist()
def send(invoice=None):
    return post_invoice(sales_invoice = invoice)

def sync(doc,method=None):
    if frappe.db.get_value("ClearTax Settings",{"company":doc.get("company")},"auto_sync"):
        cleartax_settings = frappe.get_doc("ClearTax Settings",{"company":doc.get("company")})
        if not cleartax_settings.get("auto_sync"):
            return

        return post_invoice(sales_invoice = doc.get("name"),cleartax_settings=cleartax_settings)


def post_invoice(sales_invoice=None, cleartax_settings=None):
    """
    This method used to send invoice to zatca for e-invocing and saved saved response accordingly.
    """
    if frappe.db.exists("Sales Invoice",sales_invoice):

        # Ignore invoices related to musanned contracts
        try:
            doc = frappe.get_doc("Sales Invoice",sales_invoice)
            if not cleartax_settings:
                cleartax_settings = frappe.get_doc("ClearTax Settings",{"company":doc.get("company")})
            if not cleartax_settings.get("e_invoice_enabled"):
                return
            # if doc.get("finance_book") == "Toleave Travel":
            #     return
            headers = {
                'x-cleartax-auth-token': cleartax_settings.get("auth_token_prod") if cleartax_settings.get("sync_type") == "Production" else cleartax_settings.get("auth_token"),
                'Content-Type': 'application/json'
            }
            api_url = "https://api-sandbox.cleartax.com/middle-east/ksa/einvoicing/v2/einvoices/generate"
            if cleartax_settings.get("sync_type") == "Production":
                api_url = "https://api.cleartax.com/middle-east/ksa/einvoicing/v2/einvoices/generate"

            # Return of invoice is related to musanned contracts
            headers["vat"] = frappe.db.get_value("Company",doc.get("company"),"tax_id")
            payload = format_request(invoice=doc,cleartax_settings=cleartax_settings,vat_id=headers["vat"])
            response = send_request(api_url=api_url,headers=headers,payload=payload, sales_invoice=sales_invoice)
            if response:
                frappe.db.set_value("Sales Invoice",sales_invoice,"e_invoice_status",response.get("InvoiceStatus"))
                msg = add_warnings_errors(sales_invoice=sales_invoice, warnings=response.get("WarningList"), errors=response.get("ErrorList"))

                if response.get("InvoiceStatus") in ["REPORTED","CLEARED"]:
                    add_qr_code(sales_invoice,response.get("QRCode"))
                    if response.get("InvoiceXml"):
                        add_xml(sales_invoice,response.get("InvoiceXml"))
                else:
                    frappe.log_error(message=str(msg),title="Error aginst {}".format(sales_invoice))
                    frappe.db.commit()
            frappe.db.commit()
        except Exception as e:
            frappe.log_error(message=str(frappe.get_traceback()),title="Error while generating e-invoice")
            frappe.throw("Error while syncing e-invoice please check error logs.")


def format_request(invoice, cleartax_settings=None,vat_id=None):
    customer_details = frappe.db.get_value("Customer",invoice.get("customer"),["cr","tax_id","customer_type"],as_dict=True)
    company_details = frappe.db.get_value("Company",invoice.get("company"),["company_name_in_arabic","crn"],as_dict=True)
    address = frappe._dict({})
    company_address = frappe._dict({})
    if invoice.get("customer_address"):
        address = frappe.get_doc("Address",invoice.get("customer_address"))
    if invoice.get("company_address"):
        company_address = frappe.get_doc("Address",invoice.get("company_address"))

    branch_crn = ""
    if invoice.get("branch"):
        branch_crn = frappe.db.get_value("Branch",str(invoice.get("branch")),"cr_number")

    vat_codes = get_account_heads(cleartax_settings)
    b2c = True if customer_details.get("customer_type") == "Individual" else False
    grand_total = flt(0)
    tax_id = customer_details.get("tax_id") if not b2c and address.get("country") == "Saudi Arabia" else  ""
    if tax_id and not len(tax_id) == 15:
        tax_id = ""
    response = frappe._dict(
        {
            "DeviceId": cleartax_settings.get("device_id_prod") if cleartax_settings.get("sync_type") == "Production" else cleartax_settings.get("device_id"),
            "EInvoice": {
                "ProfileID": "reporting:1.0",
                "ID": { 
                    "en": invoice.get("name"),
                    "ar": None
                },
                "InvoiceTypeCode": {
                    "name": "0200000" if b2c else "0100000",
                    "value": "381" if invoice.get("is_return") else "388"
                },
                "IssueDate": frappe.utils.format_date(invoice.get("posting_date"),"yyyy-mm-dd"),
                "IssueTime": frappe.utils.format_time(invoice.get("posting_time") or "01:00:00","HH:mm:ss") or frappe.utils.format_time("01:00:00","HH:mm:ss"),
                "DocumentCurrencyCode": "SAR",
                "TaxCurrencyCode": "SAR",
                "Delivery": [
                {
                    "ActualDeliveryDate": frappe.utils.format_date(invoice.get("due_date"),"yyyy-mm-dd")
                }
                ],
                "BillingReference": [{"InvoiceDocumentReference": {"ID": {"ar": None, "en": invoice.get("return_against")}}}] if invoice.get("is_return") else None ,
                "OrderReference": { 
                    "ID": {
                        "ar": invoice.get("name") or invoice.get("name") or None,
                        "en": None
                    }
                },
                "AccountingSupplierParty": {
                    "Party": {
                        "PartyLegalEntity": {
                            "RegistrationName": {
                                "en": invoice.get("company"),
                                "ar": company_details.get("company_name_in_arabic") or ""
                            }
                        },
                        "PartyTaxScheme": {
                            "CompanyID": vat_id,
                            "TaxScheme": {
                                "ID": "VAT"
                            }
                        },
                        "PartyIdentification": {
                            "ID": {
                                "schemeID": "CRN",
                                "value": branch_crn or company_details.get("crn") or ""
                            }
                        },
                        "PostalAddress": {
                            "StreetName": {
                                "en": company_address.get("street_name") or "",
                                "ar": company_address.get("street_name_in_arabic") or ""
                            },
                            "AdditionalStreetName": {
                                "en": company_address.get("additional_street_name") or "",
                                "ar": company_address.get("additional_street_name_in_arabic") or ""
                            },
                            "BuildingNumber": {
                                "en": company_address.get("building_number") or "",
                                "ar": None
                            },
                            "PlotIdentification": {
                                "en": company_address.get("additional_no") or "",
                                "ar": None
                            },
                            "CityName": {
                                "en": company_address.get("city") or "",
                                "ar": ""
                            },
                            "CitySubdivisionName": {
                                "en": company_address.get("district") or "",
                                "ar": company_address.get("district_in_arabic") or "",
                            },
                            "PostalZone": company_address.get("pincode") or "",
                            "CountrySubentity": {
                                "en": company_address.get("state") or "",
                                "ar": company_address.get("state_arabic") or "",
                            },
                            "Country": {
                                "IdentificationCode": "SA"
                            }
                        }
                    }
                },
                "AccountingCustomerParty": {
                    "Party": {
                        "PartyLegalEntity": {
                            "RegistrationName": {
                                "en": invoice.get("customer_f_name") or invoice.get("customer_name") or "",
                                "ar": invoice.get("customer_name_in_arabic") or None
                            }
                        },
                        "PartyTaxScheme": {
                            "CompanyID": tax_id,
                            "TaxScheme": {
                                "ID": "VAT"
                            }
                        },
                        "PartyIdentification": {
                            "ID": {
                                "schemeID": "CRN" if not b2c else "OTH",
                                "value": customer_details.get("cr") if not b2c and address.get("country") == "Saudi Arabia" else None
                            }
                        },
                        "PostalAddress":None
                    }
                },
                "InvoiceLine": [],
                "TaxTotal": [],
                "LegalMonetaryTotal": {
                    "LineExtensionAmount": {
                        "currencyID": "SAR",
                        "value": abs(invoice.get("net_total"))
                    },
                    "AllowanceTotalAmount": {
                        "currencyID": "SAR",
                        "value": 0
                    },
                    "TaxExclusiveAmount": {
                        "currencyID": "SAR",
                        "value": abs(invoice.get("net_total"))
                    },
                    "TaxInclusiveAmount": {
                        "currencyID": "SAR",
                        "value": abs(invoice.get("rounded_grand_total"))  if flt(invoice.get("rounded_grand_total"))!= flt(0) else abs(invoice.get("grand_total"))
                    },
                    "PayableAmount": {
                        "currencyID": "SAR",
                        "value": abs(invoice.get("rounded_grand_total"))  if flt(invoice.get("rounded_grand_total"))!= flt(0) else abs(invoice.get("grand_total"))
                    }
                },
                "PaymentMeans": [{
                        "PaymentMeansCode": "42"
                }]
            },
            "CustomFields": None
        })
    # if not b2c and address.get("country") == "Saudi Arabia" and not len(customer_details.get("tax_id")) == 15:
    #     response["EInvoice"]["AccountingCustomerParty"]["Party"].pop('PartyTaxScheme', None)

    z_taxable_amount = 0
    s_taxable_amount = 0
    s_tax_amount = Decimal("0.00")
    for item in invoice.get("items"):
        tax_amount = Decimal(abs(item.get("amount",0)) * abs(item.get("tax_rate",0)) / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        rounding_adjustment = 0
        if abs(flt(item.get("tax_amount",0))) != abs(flt(tax_amount)):
            rounding_adjustment = flt(tax_amount) - flt(item.get("tax_amount",0))

        if item.get("custom_tax_amount"):
            tax_amount = abs(item.get("custom_tax_amount")) 

        net_amount = abs(item.get("net_amount"))
        if item.get("custom_net_amount"):
           net_amount = abs(item.get("custom_net_amount"))

        total_amount = abs(item.get("total_amount")) + rounding_adjustment
        if item.get("custom_net_amount") or item.get("custom_tax_amount"):
            total_amount = abs(flt(tax_amount) + flt(net_amount))


        response["EInvoice"]["InvoiceLine"].append(frappe._dict({
            "ID": item.get("idx"),
            "Item": {
                "Name": {
                    "en": item.get("item_name") or None,
                    "ar": item.get("arabic_name_") or None
                },
                "ClassifiedTaxCategory": {
                    "ID": str(vat_codes.get(item.get("item_tax_template")) or "S").replace("Z", "O").replace("E", "O"),
                    "Percent": abs(item.get("tax_rate")) or 0,
                    "TaxScheme": {
                        "ID": "VAT"
                    }   
                }
            },
            "Price": {
                "PriceAmount": {
                    "currencyID": "SAR",
                    "value": abs(item.get("rate")) or 0
                }
            },
            "InvoicedQuantity": {
                "value": abs(item.get("qty")) or 1
            },
            "AllowanceCharge": [{
                "ChargeIndicator": "false",
                "Amount": {
                    "currencyID": "SAR",
                    "value": round(abs(item.get("amount")) - abs(item.get("net_amount")),2)
                },
                "AllowanceChargeReason": {
                    "ar": "خصم",
                    "en": "Discount"
                },
                "AllowanceChargeReasonCode": None
            }],
            "LineExtensionAmount": {
                "currencyID": "SAR",
                "value": net_amount
            },
            "TaxTotal": {
                "TaxAmount": {
                    "currencyID": "SAR",
                    "value":  flt(tax_amount)
                },
                "RoundingAmount": {
                    "currencyID": "SAR",
                    "value": total_amount

                }
            }
        }))

        grand_total += total_amount

        if abs(tax_amount) > 0:
            s_taxable_amount += abs(net_amount)
        else:
            z_taxable_amount += abs(net_amount)
            
        
    z_vat_set=False
    if invoice.get("taxes"):
        response["EInvoice"]["TaxTotal"] = [frappe._dict({"TaxSubtotal":[],"TaxAmount":{}})]
    for tax in invoice.get("taxes"):
        tax_sub_total = frappe._dict({})
        if str(vat_codes.get(tax.get("account_head"))) == "S":
            s_tax_amount = Decimal(abs(s_taxable_amount) * abs(tax.get("rate",15)) / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            tax_sub_total = frappe._dict({
                "TaxCategory": {
                    "ID": str(vat_codes.get(tax.get("account_head")) or "S").replace("Z", "O").replace("E", "O"),
                    "TaxScheme": {
                        "ID": "VAT"
                    }
                },
                "TaxAmount": {
                    "currencyID": "SAR",
                    "value": flt(s_tax_amount)
                },
                "TaxableAmount": {
                    "currencyID": "SAR",
                    "value": s_taxable_amount
                }
            })
        if str(vat_codes.get(tax.get("account_head")) or "S").replace("Z", "O").replace("E", "O") == "O" and not z_vat_set:
            tax_sub_total ={
                "TaxableAmount": {
                    "currencyID": "SAR",
                    "value": z_taxable_amount
                },
                "TaxAmount": {
                    "currencyID": "SAR",
                    "value": "0"
                },
                "TaxCategory": {
                    "ID": str(vat_codes.get(tax.get("account_head")) or "S").replace("Z", "O").replace("E", "O"),
                    "Percent": "0.00",
                    "TaxScheme": {
                        "ID": "VAT"
                    },
                    "TaxExemptionReasonCode": "VATEX-SA-OOS",
                    "TaxExemptionReason": {
                        "en": "{} and {}".format(cleartax_settings.get("vat_exempt_reason"),cleartax_settings.get("vat_zero_reason")),
                        "ar": None
                    }
                }
            }
            z_vat_set = True
        if tax_sub_total:
            response["EInvoice"]["TaxTotal"][0]["TaxSubtotal"].append(tax_sub_total)

    response["EInvoice"]["TaxTotal"][0]["TaxAmount"] = {
        "currencyID": "SAR",
        "value": flt(s_tax_amount) or 0
    }
    response["EInvoice"]["LegalMonetaryTotal"]["TaxInclusiveAmount"]["value"] = abs(invoice.get("rounded_grand_total"))  if flt(invoice.get("rounded_grand_total"))!= flt(0) else round(flt(abs(invoice.get("net_total")) + flt(s_tax_amount)),2)
    response["EInvoice"]["LegalMonetaryTotal"]["PayableAmount"]["value"] = abs(invoice.get("rounded_grand_total"))  if flt(invoice.get("rounded_grand_total"))!= flt(0) else round(flt(abs(invoice.get("net_total")) + flt(s_tax_amount)),2)

    if invoice.get("is_return"):
        response["EInvoice"]["PaymentMeans"][0].update({
            "PaymentMeansCode": "42",
            "InstructionNote": {
                    "en": invoice.get("reason") or "In case of goods or services refund",
                    "ar": ""
                },
                "PayeeFinancialAccount": {
                    "PaymentNote": {
                    "en": "",
                    "ar": ""
                    }
                }
        })
    if not b2c:
        response["EInvoice"]["AccountingCustomerParty"]["Party"]["PostalAddress"] = {
            "StreetName": {
                "en": address.get("street_name") or "",
                "ar": address.get("street_name_in_arabic") or "",
            },
            "AdditionalStreetName": {
                "en": address.get("additional_street_name") or "",
                "ar": address.get("additional_street_name_in_arabic") or ""
            },
            "BuildingNumber": {
                "en": address.get("building_number") or "",
                "ar": None
            },
            "PlotIdentification": {
                "en": None,
                "ar": None
            },
            "CityName": {
                "en": address.get("city") or "",
                "ar": address.get("city_in_arabic") or ""
            },
            "CitySubdivisionName": {
                "en": address.get("district") or "",
                "ar": address.get("district_in_arabic") or ""
            },
            "PostalZone": address.get("pincode") or "",
            "CountrySubentity": {
                "en": address.get("state") or "",
                "ar": address.get("country_arabic") or ""
            },
            "Country": {
                "IdentificationCode": str(frappe.db.get_value("Country",address.get("country"),"code")).upper() if address.get("country") else "SA"
            }
        }
    return response

def send_request(api_url, payload={}, headers=None,sales_invoice=None):
    import requests
    import json
    req_time = frappe.utils.get_datetime()
    response = False
    try:
        response = requests.request("POST", api_url, headers=headers, data=json.dumps(payload),timeout=10)
        res = str(json.loads(response.text))
        if int(response.status_code) != 200:
            frappe.log_error(title="Error Cleartax API {0}".format(str(response.status_code)),message=str(response.content))
    except Exception as e:
        frappe.db.set_value("Sales Invoice",sales_invoice, "errors", "Something wrong with Zatca Server Please retry after sometime.")
        res=str(frappe.get_traceback())
        
    integeration_log = frappe.new_doc("ClearTax Integration Logs")
    integeration_log.api_url = api_url
    integeration_log.reference_entry  = sales_invoice
    integeration_log.request = str(payload)
    integeration_log.time = req_time
    integeration_log.response_time = frappe.utils.get_datetime()
    integeration_log.response = str(res)
    integeration_log.flags.ignore_validate = True					
    integeration_log.save(ignore_permissions=True)
    
    return json.loads(response.text) if (response or res) else False

def get_account_heads(cleartax_settings=[]):
    vat_codes = frappe._dict({
        cleartax_settings.get("vat_category_exempt"):"E",
        cleartax_settings.get("vat_category_zero"):"Z",
        cleartax_settings.get("vat_category_standard"):"S"
    })
    for row in frappe.db.get_values("Item Tax Template Detail",{"parent": ("in", [cleartax_settings.get("vat_category_exempt"),cleartax_settings.get("vat_category_zero"),cleartax_settings.get("vat_category_standard")])},fieldname=["tax_type","parent"],as_dict=True):
        if row.get("tax_type") not in vat_codes:
            vat_codes[row.get("tax_type")] = vat_codes.get(row.get("parent")) or ""

    return vat_codes

def get_tax_categories(cleartax_settings=[]):
    vat_codes = frappe._dict({})
    # for row in frappe.db.sql(""" SELECT  """)
    # for row in frappe.db.get_values("Item Tax Template Detail",{"parent": ("in", [cleartax_settings.get("vat_category_exempt"),cleartax_settings.get("vat_category_zero"),cleartax_settings.get("vat_category_standard")])},fieldname=["tax_type","parent"],as_dict=True):
    #     if row.get("tax_type") not in vat_codes:
    #         vat_codes[row.get("tax_type")] = vat_codes.get(row.get("parent")) or ""

    return vat_codes

    
def add_xml(invoice=None, encoded_str=None):
    decoded_xml = b64decode(encoded_str)
    name = frappe.generate_hash(invoice, 5)
    filename = f"Zatca-{name}.xml".replace(os.path.sep, "__")
    _file = frappe.get_doc({
        "doctype": "File",
        "file_name": filename,
        "is_private": 0,
        "content": decoded_xml,
        "attached_to_doctype": "Sales Invoice",
        "attached_to_name": invoice,
        "attached_to_field": "zatca_xml"
    })
    _file.save(ignore_permissions=True)
    # _file = save_file(filename, decoded_xml, "Sales Invoice",invoice,df="zatca_xml")
    frappe.db.set_value("Sales Invoice",invoice, "zatca_xml", _file.file_url )

    return

def add_qr_code(invoice=None, base64_string=None):
    try:
        # base64 decodding of QR Code
        data = b64decode(base64_string)
        name = frappe.generate_hash(invoice, 5)
        # making file

        filename = f"ZatcaQR-{name}.png".replace(os.path.sep, "__")
        _file = frappe.get_doc({
            "doctype": "File",
            "file_name": filename,
            "is_private": 0,
            "content": data,
            "attached_to_doctype": "Sales Invoice",
            "attached_to_name": invoice,
            "attached_to_field": "qr_code"
        })

        _file.save(ignore_permissions=True)

        # _file = save_file(filename, qr_image.getvalue(), "Sales Invoice",invoice,df="qr_code")

        # assigning to document
        frappe.db.set_value("Sales Invoice",invoice, "qr_code", _file.file_url)
    except Exception as e:
        frappe.log_error(message=str(frappe.get_traceback()),title="Error while generating QR-Code")

    return

def update_qr_codes_in_invoice():
    for file in frappe.db.get_all("File",filters={"attached_to_doctype": "Sales Invoice","attached_to_field": "qr_code","creation":[">=","2023-11-28 00:00:00"]},fields=["attached_to_name","file_url"]):
        if not  frappe.db.set_value("Sales Invoice",file.get("attached_to_name"), "qr_code"):
            if "Zatca" in file.get("file_url"):
                frappe.db.set_value("Sales Invoice",file.get("attached_to_name"), "qr_code", file.get("file_url"))
        frappe.db.commit()


def add_warnings_errors(sales_invoice=None, warnings=[], errors=[]):
    try:
        err_str = ""
        wrn_str = ""
        if errors:
            for err in list(errors):
                err_str += "{} {}".format(err.get("ErrorMessage")," <br> ")
        if warnings:
            for err in list(warnings):
                wrn_str += "{} {}".format(err.get("ErrorMessage")," <br> ")

        frappe.db.set_value("Sales Invoice",sales_invoice, "warnings", wrn_str)
        frappe.db.set_value("Sales Invoice",sales_invoice, "errors", err_str)
        return "{} <br> {}".format(wrn_str,err_str)
    except Exception as e:
        frappe.log_error(message=str(frappe.get_traceback()),title="Error while Saving Warning and Errors QR-Code")

    return ""
