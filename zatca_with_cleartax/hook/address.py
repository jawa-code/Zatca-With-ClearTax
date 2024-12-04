import frappe

def before_save(doc,method=None):
    if doc.is_new():
        doc.address_line1 = ""
        doc.address_line2 = ""

        if doc.get("building_number"):
            doc.address_line1 += "{}".format(str(doc.get("building_number")))
            doc.address_line2 += "{}".format(str(doc.get("building_number")))
        if doc.get("street_name"):
            doc.address_line1 += " {}".format(str(doc.get("street_name")))
        if doc.get("street_name_in_arabic"):
            doc.address_line2 += " {}".format(str(doc.get("street_name_in_arabic")))
        if doc.get("additional_street_name"):
            doc.address_line1 += " {}".format(str(doc.get("additional_street_name")))
        if doc.get("additional_street_name_in_arabic"):
            doc.address_line2 += " {}".format(str(doc.get("additional_street_name_in_arabic")))
        if doc.get("district"):
            doc.address_line1 += " ,{}".format(str(doc.get("district")))
        if doc.get("district_in_arabic"):
            doc.address_line2 += " ,{}".format(str(doc.get("district_in_arabic")))
        if doc.get("city"):
            doc.address_line1 += ", {}".format(str(doc.get("city")))
        if doc.get("city_in_arabic"):
            doc.address_line2 += ", {}".format(str(doc.get("city_in_arabic")))
        if doc.get("pincode"):
            doc.address_line1 += ",{}".format(str(doc.get("pincode")))
        if doc.get("pincode"):
            doc.address_line2 += ",{}".format(str(doc.get("pincode")))
        if doc.get("additional_no"):
            doc.address_line1 += ",{}".format(str(doc.get("additional_no")))
        if doc.get("additional_no"):
            doc.address_line2 += " {}".format(str(doc.get("additional_no")))
        if doc.get("country"):
            doc.address_line1 += ", {}".format(str(doc.get("country")))
        if doc.get("country_arabic"):
            doc.address_line2 += ", {}".format(str(doc.get("country_arabic")))