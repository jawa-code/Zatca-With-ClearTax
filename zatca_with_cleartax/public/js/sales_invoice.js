frappe.ui.form.on('Sales Invoice', {

	refresh: function(frm) {
		if(frm.doc.docstatus == 1  && !(["CLEARED","REPORTED"].includes(cur_frm.doc.e_invoice_status))){
			cur_frm.add_custom_button(__('Sync Invoice with Zatca'),function(frm) {
				frappe.call({
					method: "zatca_with_cleartax.hook.e_invoicing.send",
					args: {"invoice":cur_frm.doc.name || ""},
					debounce: 2000,
					callback: function(r){
						console.log(r.message);
						frappe.show_alert({
							message: __("Syncing Invoice with Zatca in background...."),
							indicator: "blue",
						});
						cur_frm.reload_doc();
					}
				})
			});
        }else{
			if(frm.doc.docstatus == 1 && frm.doc.zatca_xml && ["CLEARED","REPORTED"].includes(cur_frm.doc.e_invoice_status)){
				cur_frm.add_custom_button(__('Download E-Invoice (pdf)'),function(frm) {
					print_doc([cur_frm.doc.name],cur_frm.doc.letter_head)
				});
			}
		}
		if(frm.is_new()){
			frm.set_value("e_invoice_status","Not Synced");
			frm.set_value("zatca_xml","");
			frm.set_value("invoice_hash","");
		}else{
			if(frm.doc.e_invoice_status !="Not Synced"){
				frm.set_intro(null);
				if(frm.doc.errors)
					frm.set_intro("Errors: "+frm.doc.errors, "red");
				if(frm.doc.warnings)
					frm.set_intro("Warnings: "+frm.doc.warnings, "yellow");
			}
		}
	}
});
