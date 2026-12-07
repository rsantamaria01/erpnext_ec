var doctype_customized = "Purchase Receipt";

frappe.listview_settings[doctype_customized] = frappe.listview_settings[doctype_customized] || {};

frappe.listview_settings[doctype_customized].button = {
    show(doc) {

        if (doc.status == 'Cancelled' || doc.status == 'Draft') {
            return false;
        }

        SetupCustomButtons(doc, doctype_customized);
        return true;
    },
    get_label() 
    {
        return frappe.utils.icon('send', 'sm');
    },
    get_description(doc) 
    {
        return __('Enviar al SRI')
    },
    action(doc) 
    {
        var actionButton = GetSriListButton(doc.name);

        if ($(actionButton).attr('endRender') != 'true') {
            frappe.show_alert({
                message: __(`${doc.name} aún se está configurando, espere un momento por favor.`),
                indicator: 'red'
            }, 3);
        }        
    }
}
