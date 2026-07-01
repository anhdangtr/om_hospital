from odoo import api, fields, models

class HospitalAppointment(models.Model):
    _name = 'hospital.appointment'
    _inherit = ['mail.thread']
    _description = 'Hospital Appointment'
    _rec_names_search=['reference', 'patient_id']
    _rec_name = 'patient_id' 

    reference = fields.Char('Reference', default='New')
    patient_id = fields.Many2one('hospital.patient', 'Patient', require=False, ondelete='restrict' )
    date_appointment = fields.Date('Date')
    note = fields.Text('Note')
    state = fields.Selection([
        ('draft', 'Draft'), ('confirmed', 'Confirmed'), ('ongoing', 'Ongoing'), ('done', 'Done'), ('cancel', 'Cancelled')
        ], default='draft', tracking = True)
    appointment_line_ids = fields.One2many(
        comodel_name='hospital.appointment.line',
        inverse_name='appointment_id',
        string="Lines"
        )
    
    total_qty = fields.Float(compute='_compute_total_qty', string="Total Quantity", store=True)
    date_of_birth = fields.Date('Date of Birth', readonly=True)


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('refernce', 'New') == "New":
                vals['reference'] = self.env['ir.sequence'].next_by_code('hospital.appointment')
        return super().create(vals_list)

    @api.onchange('patient_id')
    def _onchange_patient_id(self):
        for rec in self:
            rec.date_of_birth = rec.patient_id.date_of_birth or False
    
    #khi đổi 2 appointment_line_ids, appointment_line_ids thì cập nhật lại total
    @api.depends('appointment_line_ids', 'appointment_line_ids.qty')
    def _compute_total_qty(self):
        for rec in self:
            rec.total_qty = sum(rec.appointment_line_ids.mapped('qty'))

    # def _compute_total_qty(self):
    #     for rec in self:
    #         total_qty=0
    #         for line in rec.appointment_line_ids:
    #             total_qty +=line.qty
    #         rec.total_qty = total_qty

    #update instantly
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"[{rec.reference}] {rec.patient_id.name}"
    
    def action_confirm(self):
        for rec in self:
            rec.state = 'confirmed'

    def action_ongoing(self):
        for rec in self:
            rec.state = 'ongoing'

    def action_done(self):
        for rec in self:
            rec.state = 'done'
   
    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'


class HospitalAppointmentLine(models.Model):
    _name = 'hospital.appointment.line'
    _description = 'Hospital Appointment Line'

    appointment_id = fields.Many2one('hospital.appointment', string="Appointment")
    product_id = fields.Many2one('product.product', string="Product")

    qty = fields.Float(string="Quantity")
