from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
import uuid

class Office(models.Model):
    name=models.CharField(max_length=255,unique=True)
    code=models.CharField(max_length=50,unique=True)
    head_name=models.CharField(max_length=150,blank=True)
    head_position=models.CharField(max_length=250,blank=True)
    incharge_ppmp=models.CharField(max_length=250,blank=True)
    incharge_position=models.CharField(max_length=250,blank=True)
    def __str__(self):
        return f"{self.code} - {self.name}"
    class Meta:
          verbose_name="OFFICE"
          verbose_name_plural = "OFFICES"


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
    class Meta:
          verbose_name="USER"
          verbose_name_plural = "USERS"


class Itemcategory(models.Model):
        uacs=models.CharField(max_length=10,unique=True)
        name=models.CharField(max_length=100,unique=True)
        def __str__(self):
            return self.name
        class Meta:
          verbose_name="CATEGORY"
          verbose_name_plural = "CATEGORIES"



class MasterItem(models.Model):
        uid=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
        name=models.CharField(max_length=255)
        category=models.ForeignKey(Itemcategory,on_delete=models.CASCADE,related_name='item', blank=True,null=True)
        unit=models.CharField(max_length=50)
        estimated_price=models.DecimalField(max_digits=12,decimal_places=2,default=0.00)
        is_active=models.BooleanField(default=True)
        created_at=models.DateTimeField(auto_now_add=True)

        def __str__(self):
             return f"{self.name} ({self.unit})"
        class Meta:
          verbose_name="MASTER ITEM"
          verbose_name_plural = "MASTER ITEMS"

        
class Itemrequest(models.Model):
    class sttus(models.TextChoices):
         PENDING = 'PENDING','Pending Approval'
         APPROVED = 'APPROVED','Approved'     
         REJECTED = 'REJECTED','Rejected'
         
    idpk = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)                                     
    requested_by = models.ForeignKey(User, on_delete=models.CASCADE)
    office = models.ForeignKey(Office, on_delete=models.CASCADE)
    item_name = models.CharField(max_length=255)
    category = models.ForeignKey(Itemcategory, on_delete=models.CASCADE)
    unit = models.CharField(max_length=50)
    estimated_price = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    justification = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=sttus.choices, default=sttus.PENDING)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    def save(self, *args, **kwargs):
        # FIX: Check that this is NOT a new record being created
        if not self._state.adding:
            try:
                original = Itemrequest.objects.get(pk=self.idpk)
                # Check if status transitioned TO 'APPROVED' from something else
                if original.status != self.sttus.APPROVED and self.status == self.sttus.APPROVED:
                    self.create_master_item()
            except Itemrequest.DoesNotExist:
                pass
        
        super().save(*args, **kwargs)

    def create_master_item(self):
        MasterItem.objects.get_or_create(
            name=self.item_name,
            category=self.category,
            defaults={
                'unit': self.unit,
                'estimated_price': self.estimated_price,
                'is_active': True,
            }
        )
        
    def __str__(self):
         return self.item_name
    class Meta:
          verbose_name="ITEM REQUESTS"
          verbose_name_plural = "ITEM REQUESTS"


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
    
    class Meta:
          verbose_name="PPMP REPORT"
          verbose_name_plural = "PPMP REPORTS"
    def __str__(self):
         return f"{self.fiscal_year}|{self.report_type}|{self.ppmp_mode}"


class generaldescription(models.Model):
     description=models.CharField(max_length=250,unique=True)
     class Meta:
        verbose_name="GENERAL DESCRIPTION"
        verbose_name_plural = "GENERAL DESCRIPTIONS"
     def __str__(self):
           return self.description
        
class Itemtype(models.Model):
     type_description=models.CharField(max_length=100,unique=True)
     class Meta:
             verbose_name="ITEM TYPE"
             verbose_name_plural = "ITEM TYPES"
     def __str__(self):
          return self.type_description

class Funds(models.Model):
     fund_description=models.CharField(max_length=100,unique=True)
     class Meta:
             verbose_name="FUND"
             verbose_name_plural = "FUNDS"

     def __str__(self):
          return self.fund_description

class Mode(models.Model):
     mode_description=models.CharField(max_length=100,unique=True)
     class Meta:
             verbose_name="MODE"
             verbose_name_plural = "MODES"
     def __str__(self):
          return self.mode_description

class PPMPitem(models.Model):
     item_general_description=models.ForeignKey(generaldescription,on_delete=models.SET_NULL,blank=True,null=True,related_name="general")
     item_type=models.ForeignKey(Itemtype,on_delete=models.SET_NULL,blank=True,null=True,related_name="type")
     masteritem=models.ForeignKey(MasterItem,on_delete=models.CASCADE,related_name='ppmpitem')
     ppmpyear=models.ForeignKey(PPMPReport,on_delete=models.CASCADE,related_name='ppmpyear')
     item_mode=models.ForeignKey(Mode,on_delete=models.SET_NULL,blank=True,null=True)
     preprocure=models.CharField(max_length=15,null=True,blank=True,default="NO")
     start_date=models.DateField(null=True,blank=True)
     end_date=models.DateField(null=True,blank=True)
     expected_delivery=models.DateField(null=True,blank=True)
     source_of_funds=models.ForeignKey(Funds,on_delete=models.SET_NULL,null=True,blank=True,related_name='fund')
     remarks=models.TextField(blank=True)
     jan=models.IntegerField(default=0)
     feb=models.IntegerField(default=0)
     mar=models.IntegerField(default=0)
     apr=models.IntegerField(default=0)
     may=models.IntegerField(default=0)
     jun=models.IntegerField(default=0)
     jul=models.IntegerField(default=0)
     aug=models.IntegerField(default=0)
     sep=models.IntegerField(default=0)
     oct=models.IntegerField(default=0)
     nov=models.IntegerField(default=0)
     dec=models.IntegerField(default=0)
     user=models.ForeignKey(User,on_delete=models.CASCADE)
     @property
     def q1(self):
          return self.jan + self.feb + self.mar
     @property
     def q2(self):
               return self.apr + self.may + self.jun
     @property
     def q3(self):
               return self.jul + self.aug + self.sep
     @property
     def q4(self):
               return self.oct + self.nov + self.dec

     @property
     def qty(self):
          return self.q1 + self.q2 + self.q3 + self.q4

     @property
     def totalamount(self):
          return self.qty * self.masteritem.estimated_price

     @property
     def q1amount(self):
          return self.q1 * self.masteritem.estimated_price
     @property
     def q2amount(self):
          return self.q2 * self.masteritem.estimated_price

     @property
     def q3amount(self):
          return self.q3 * self.masteritem.estimated_price
     
     @property
     def q4amount(self):
               return self.q4 * self.masteritem.estimated_price

     @property
     def itemprice(self):
               return self.masteritem.estimated_price
     
     class Meta:
          verbose_name="PPMP ITEM"
          verbose_name_plural = "PPMP ITEMS"
