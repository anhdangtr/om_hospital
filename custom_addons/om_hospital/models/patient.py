from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
import datetime

class HospitalPatient(models.Model):
    _name = 'hospital.patient'
    _inherit = ['mail.thread']
    _description = 'Patient Master'

    name = fields.Char('Name', required = True, tracking=True)
    date_of_birth = fields.Date('DDB', tracking=True)
    gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string="Gender", tracking=True)
    phone = fields.Char('Phone', tracking=True)


    tag_ids = fields.Many2many(
        comodel_name='patient.tag',
        relation='patient_tag_rel',
        column1='patient_id',
        column2='tag_id',
        string='Tags',
    )

    is_minor = fields.Boolean('Minor')
    guardian = fields.Char('Guardian')
    weight = fields.Float('Weight')


#    def unlink(self):
#        for rec in self:
#            domain = [('patient_id', '=', rec.id)]
#            appointments = self.env['hospital.appointment'].search(domain)
#            if appointments:
#                raise ValidationError(_("You cannot delete the patient now. Apppointment existing"))
#        return super().unlink()

    @api.ondelete(at_uninstall=False)
    def _check_patient_appointments(self):
        for rec in self:
            domain = [('patient_id', '=', rec.id)]
            appointments = self.env['hospital.appointment'].search(domain)
            if appointments:
                raise ValidationError(_("You cannot delete the patient now. Apppointment existing"))
            
    @api.onchange('date_of_birth')
    def _onchange_date_of_birth(self): #self chỉ có mỗi dof nên không cần for
        if self.date_of_birth and self.date_of_birth >= datetime.date.today(): #if self.date_of_birth để tránh raise lỗi khi mới form lúc dof đang null
            raise ValidationError(_("Date of birth must be in the past."))
        
    @api.constrains('date_of_birth')
    def _check_date_of_birth(self):
        for rec in self:
            if rec.date_of_birth and rec.date_of_birth >= datetime.date.today():
                raise ValidationError(_("Date of birth must be in the past."))
            
    @api.model_create_multi
    #tạo mới
    #self đã đang ở trong database
    #vals thì dang ở ngoài database, chưa được tạo
    def create(self, vals_list):
        for vals in vals_list:
            if 'weight' in vals and vals['weight']: #cần check weight có tồn tại và khác null thì mới làm tròn, nếu không sẽ lỗi khi tạo patient mới mà không nhập weight
                vals['weight']=int(round(vals['weight']))
        return super(HospitalPatient, self).create(vals_list)

    #update
    def write(self, vals):
        if 'weight' in vals and vals['weight']: #cần check weight có tồn tại và khác null thì mới làm tròn, nếu không sẽ lỗi khi cập nhật patient mà không nhập weight
            vals['weight']=int(round(vals['weight']))
        return super(HospitalPatient, self).write(vals)
    
    _sql_constraints = [('check_phone_unique', 'UNIQUE(phone)', 'Phone number must be unique!')]