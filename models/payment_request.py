# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

class PaymentRequest(models.Model):
    _name = "payment.request"
    _description = "Payment Request"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = "po_id"



    po_id = fields.Many2one(
        'purchase.order',
        string="PO",
        required=True,
        tracking=True
    )
    vendor_id = fields.Many2one(
        'res.partner',
        string="Vendor",
        required=True,
        tracking=True
    )
    amount = fields.Float(
        string="Amount",
        required=True,
        tracking=True
    )
    payment_term_id = fields.Many2one(
        'account.payment.term',
        string="Payment Terms"
    )
    analytic_distribution = fields.Json(
        string="Project"
    )
    state = fields.Selection([
        ('draft', 'Draft'),
        ('approved', 'Approved'),
        ('confirm', 'Confirmed'),
        ('cancel', 'Cancel'),
    ], default='draft', tracking=True)
    notes = fields.Text(
        string="Notes"
    )
    analytic_precision = fields.Integer(
        default=2
    )
    is_payment = fields.Boolean()
    amount_paid = fields.Float(
        string="Paid Amount",
        compute="_compute_amount_paid",
        store=True
    )
    remaining_amount = fields.Float(
        string="Remaining Amount",
        compute="_compute_amount_paid",
        store=True
    )

    @api.depends('po_id', 'amount')
    def _compute_amount_paid(self):
        for rec in self:
            previous_requests = self.search([
                ('po_id', '=', rec.po_id.id),
                ('id', '!=', rec.id),
                ('state', '!=', 'cancel'),
            ])

            total_paid = sum(previous_requests.mapped('amount'))
            rec.amount_paid = total_paid
            rec.remaining_amount = rec.po_id.amount_total - total_paid

    @api.onchange('po_id')
    def _onchange_po_id(self):
        if self.po_id:
            self.vendor_id = self.po_id.partner_id
            self.amount = self.po_id.amount_total
            self.payment_term_id = self.po_id.payment_term_id
            analytic_values = self.po_id.order_line.mapped('analytic_distribution')
            self.analytic_distribution = [(6, 0, analytic_values.ids)]

    def action_approve(self):
        self.state = 'approved'

    def action_reset_draft(self):
        self.state = 'draft'

    def action_cancel(self):
        self.state = 'cancel'

    def action_register_payment(self):
        self.state = 'confirm'
        self.is_payment = True
        vals = {
            'partner_id' : self.vendor_id.id,
            'amount' : self.amount,
            'ref' : self.po_id.name,
        }
        payment = self.env['account.payment'].create(vals)
        return {
            'name': _('Payment'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.payment',
            'view_mode': 'form',
            'res_id': payment.id,
            'target': 'current',
        }

    def action_open_open_payment(self):
        print('button_open_journal_entry')
        return {
            'name' : 'Open Journal Entry',
            'type': 'ir.actions.act_window',
            'res_model': 'account.payment',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'current',
        }

