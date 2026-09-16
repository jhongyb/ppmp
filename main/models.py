from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator

class Office(models.Model):
    name=models.CharField(max_length=255,unique=True)
    code=models.CharField(max_length=50,unique=True)
    head_name=models.CharField(max_length=150,blank=True)

    def __str__(self):
        return f"{self.code} - {self.name}"

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN='ADMIN','System Admin'
        OFFICE_STAFF='STAFF','Office Staff'
    office=models.ForeignKey(Office,on_delete=models.SET_NULL,null=True,blank=True,related_name='user_office')
    role=models.CharField(max_length=50,choices=Role.choices, default=Role.OFFICE_STAFF)
    name=models.CharField(max_length=100)
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='custom_user_set',
        blank=True,
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='custom_user_permissions_set',
        blank=True,
    )
    def save(self, *args, **kwargs):
            # Automatically make ADMIN and OFFICE_STAFF members staff users
            if self.role in [self.Role.ADMIN, self.Role.OFFICE_STAFF]:
                self.is_staff = True
            else:
                self.is_staff = False
            super().save(*args, **kwargs)

class Itemcategory(models.Model):
        name=models.CharField(max_length=100,unique=True)
        def __str__(self):
            return self.name


class MasterItem(models.Model):
        name=models.CharField(max_length=255)
        category=models.ForeignKey(Itemcategory,on_delete=models.CASCADE,related_name='item')
        unit=models.CharField(max_length=50)
        estimated_price=models.DecimalField(max_digits=12,decimal_places=2,default=0.00)
        is_active=models.BooleanField(default=True)
        created_at=models.DateTimeField(auto_now_add=True)

        def __str__(self):
             return f"{self.name} ({self.unit})"
        
class Itemrequest(models.Model):
    class status(models.TextChoices):
          PENDING = 'PENDING','Pending Approval'
          APPROVED = 'APPROVED','Approved'     
          REJECTED = 'REJECTED','Rejected'                          
    requested_by=models.ForeignKey(User,on_delete=models.CASCADE)
    office=models.ForeignKey(Office,on_delete=models.CASCADE)
    item_name=models.CharField(max_length=255)
    category=models.ForeignKey(Itemcategory,on_delete=models.CASCADE)
    unit=models.CharField(max_length=50)
    estimated_price=models.DecimalField(max_digits=12,decimal_places=2,default=0.00)
    justification=models.TextField(blank=True)
    status=models.CharField(max_length=10,choices=status.choices,default=status.PENDING)
    created_at=models.DateTimeField(auto_now_add=True,null=True,blank=True)
    def __str__(self):
         return self.item_name

class PPMPReport(models.Model):
    class Type(models.TextChoices):
          YEARLY='YEARLY','Yearly PPMP'
          SUPPLEMENTAL='SUPPLEMENTAL','Supplemental PPMP'

    class Mode(models.TextChoices):
         INDICATIVE='INDICATIVE','Indicative'
         FINAL='FINAL','Final'
    office=models.ForeignKey(Office,on_delete=models.CASCADE,related_name='ppmps')
    fiscal_year=models.IntegerField(default=2026)
    report_type=models.CharField(max_length=15,choices=Type.choices,default=Type.YEARLY)
    ppmp_mode=models.CharField(max_length=15,choices=Mode.choices,default=Mode.INDICATIVE)
    is_submitted=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
         return f"{self.office} - {self.fiscal_year}"

class PPMPitem(models.Model):
     ppmp=models.ForeignKey(PPMPReport,on_delete=models.CASCADE,related_name='items')
     masteritem=models.ForeignKey(MasterItem,on_delete=models.CASCADE)
     project_type=models.CharField(max_length=100)
     quantity=models.IntegerField(validators=[MinValueValidator(1)])
     recomended_mode=models.CharField(max_length=150)
     pre_proc_conference=models.BooleanField(default=False)
     start_date=models.DateField(null=True,blank=True)
     end_date=models.DateField(null=True,blank=True)
     expected_delivery=models.DateField(null=True,blank=True)
     source_of_funds=models.CharField(max_length=150,default='ANNUAL BUDGET')
     estimated_budget=models.DecimalField(max_digits=14,decimal_places=2)
     remarks=models.TextField(blank=True)
     user=models.ForeignKey(User,on_delete=models.CASCADE)

