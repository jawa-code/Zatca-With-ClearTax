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

function print_doc(docs,default_letter_head=false) {
	const print_settings = frappe.model.get_doc(":Print Settings", "Print Settings");
	const letterheads = get_letterhead_options();


	const dialog = new frappe.ui.Dialog({
		title: __("Print Documents"),
		fields: [
			{
				fieldtype: "Select",
				label: __("Letter Head"),
				fieldname: "letter_sel",
				options: letterheads,
				default: default_letter_head || letterheads[0],
			},
			{
				fieldtype: "Select",
				label: __("Print Format"),
				fieldname: "print_sel",
				options: frappe.meta.get_print_formats(cur_frm.doc.doctype),
				default: frappe.get_meta(cur_frm.doc.doctype).default_print_format,
			},
			{
				fieldtype: "Select",
				label: __("Page Size"),
				fieldname: "page_size",
				options: frappe.meta.get_print_sizes(),
				hidden:true,
				default: "A4",
			},
			{
				fieldtype: "Float",
				label: __("Page Height (in mm)"),
				fieldname: "page_height",
				depends_on: 'eval:doc.page_size == "Custom"',
				default: print_settings.pdf_page_height,
			},
			{
				fieldtype: "Float",
				label: __("Page Width (in mm)"),
				fieldname: "page_width",
				depends_on: 'eval:doc.page_size == "Custom"',
				default: print_settings.pdf_page_width,
			},
		],
	});

	dialog.set_primary_action(__("Generate PDF"), (args) => {
		if (!args) return;
		const default_print_format = frappe.get_meta(cur_frm.doc.doctype).default_print_format;
		frappe.call({
			method: 'zatca_with_cleartax.pdf_a3.embed_file_in_pdf',
			args: {
				invoice_name: cur_frm.doc.name,
				print_format: args.print_sel ? args.print_sel : default_print_format,
				letterhead: args.letter_sel,
				language: ''
			},
			callback: function (r) {
				if (r.message) {
					const pdf_url = r.message;
					window.open(pdf_url, '_blank');
				} else {
					frappe.msgprint(__('Failed to generate PDF-A3'));
				}
			}
		});
		dialog.hide();
	});

	dialog.show();
}

function get_letterhead_options() {
	const letterhead_options = [__("No Letterhead")];
	frappe.call({
		method: "frappe.client.get_list",
		args: {
			doctype: "Letter Head",
			fields: ["name", "is_default"],
			filters: { disabled: 0 },
			limit_page_length: 0,
		},
		async: false,
		callback(r) {
			if (r.message) {
				r.message.forEach((letterhead) => {
					if (letterhead.is_default) {
						letterhead_options.unshift(letterhead.name);
					} else {
						letterhead_options.push(letterhead.name);
					}
				});
			}
		},
	});
	return letterhead_options;
}
