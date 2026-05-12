from django.db import models
from .booking import Booking

class AdmissionForm(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='admission_form')
    
    pg_name = models.CharField(max_length=100)
    joining_date = models.DateField()
    passport_image = models.ImageField(upload_to='uploads/admission_forms/passports/', null=True, blank=True)
    
    name = models.CharField(max_length=100)
    dob = models.DateField()
    mobile_no = models.CharField(max_length=20)
    email_id = models.EmailField()
    aadhar_no = models.CharField(max_length=20)
    college_company = models.CharField(max_length=100)
    parent_name = models.CharField(max_length=100)
    parent_mobile = models.CharField(max_length=20)
    permanent_address = models.TextField()
    
    id_proof = models.FileField(upload_to='uploads/admission_forms/id_proofs/', null=True, blank=True)
    work_id = models.FileField(upload_to='uploads/admission_forms/work_ids/', null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Form for {self.name} (Booking {self.booking.id})"
