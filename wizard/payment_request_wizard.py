from odoo import models, fields, api, _
from odoo.exceptions import UserError


class PaymentRequestWizard(models.TransientModel):
    _name = 'payment.request.wizard'
    _description = 'Payment Request Wizard'

    po_id = fields.Many2one('purchase.order', string='PO', required=True)
    vendor_id = fields.Many2one('res.partner', string='Vendor', required=True)
    amount = fields.Float('Amount', required=True)
    currency_id = fields.Many2one('res.currency', string='Currency')
    payment_term_id = fields.Many2one('account.payment.term', string='Payment Terms')
    analytic_precision = fields.Integer(default=2)
    analytic_distribution = fields.Json(string='Project')
    notes = fields.Text('Notes / Comment')

    @api.model
    def default_get(self, fields):
        res = super().default_get(fields)
        active_id = self._context.get('active_id')

        if active_id:
            po = self.env['purchase.order'].browse(active_id)

            previous_requests = self.env['payment.request'].search([
                ('po_id', '=', po.id),
                ('state', '!=', 'cancel'),
            ])
            paid = sum(previous_requests.mapped('amount'))
            remaining = po.amount_total - paid

            if remaining <= 0:
                raise UserError(_("No remaining amount available for this PO."))

            analytic = {}
            for line in po.order_line:
                if line.analytic_distribution:
                    for k, v in line.analytic_distribution.items():
                        analytic[k] = analytic.get(k, 0) + v

            res.update({
                'po_id': po.id,
                'vendor_id': po.partner_id.id,
                'amount': remaining,
                'payment_term_id': po.payment_term_id.id,
                'analytic_distribution': analytic,
            })

        return res


    def action_create_payment_request(self):
        self.ensure_one()

        previous_requests = self.env['payment.request'].search([
            ('po_id', '=', self.po_id.id),
            ('state', '!=', 'cancel'),
        ])
        paid = sum(previous_requests.mapped('amount'))
        remaining = self.po_id.amount_total - paid

        if remaining <= 0:
            raise UserError(_("No remaining amount available."))

        if self.amount > remaining:
            raise UserError(_(f"You cannot request more than remaining amount: {remaining}"))

        vals = {
            'po_id': self.po_id.id,
            'vendor_id': self.vendor_id.id,
            'amount': self.amount,
            'payment_term_id': self.payment_term_id.id,
            'analytic_distribution': self.analytic_distribution,
            'notes': self.notes,
        }

        self.env['payment.request'].create(vals)

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'type': 'success',
                'message': _('Your request has been successfully sent'),
                'next': {'type': 'ir.actions.act_window_close'},
            }
        }
