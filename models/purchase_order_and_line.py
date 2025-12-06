from odoo import models, fields, _
from odoo.tools import format_date



class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    def action_open_payment_request(self):
        self.ensure_one()
        return {
            'name': _('Payment Request'),
            'type': 'ir.actions.act_window',
            'res_model': 'payment.request.wizard',
            'view_mode': 'form',
            'view_id': self.env.ref('payment_request.view_payment_request_wizard_form').id,
            'target': 'new',
        }


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    analytic_distribution = fields.Json(
        string="Project",
        default=list
    )