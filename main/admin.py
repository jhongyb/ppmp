from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from.models import Office,User,Itemcategory,Itemrequest,MasterItem,PPMPReport,PPMPitem,Itemtype,generaldescription,Mode,Funds
from import_export.admin import ImportExportModelAdmin
from .resource import *

admin.site.site_header="PROJECT PROCUREMENT MANAGEMENT PLAN > ADMIN"
admin.site.site_title="Management"
class CustomUserCreationForm(UserCreationForm):
    """Form used when CREATING a new user in Django Admin."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "name", "role", "office")



class CustomUserChangeForm(UserChangeForm):
    """Form used when EDITING an existing user in Django Admin."""

    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = User

    fieldsets = (
        (None, {"fields": ("username", "password")}),
        (
            "Personal Info",
            {"fields": ("name", "first_name", "last_name", "email")},
        ),
        ("Custom Info", {"fields": ("role", "office")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "name",
                    "role",
                    "office",
                    "password1",
                    "password2",
                ),
            },
        ),
    )

    list_display = ["username", "name", "role", "office", "is_staff"]
    search_fields = ["username", "name"]


class ItemcategoryResource(resources.ModelResource):
    class Meta:
        model = Itemcategory
        # Optional: Specify which fields to export/import
        fields = ('id', 'uacs', 'name')
        # Optional: Prevent duplicate entries based on the unique 'uacs' field during imports
        import_id_fields = ('uacs',)
        

# 2. Register the Admin class with ImportExportModelAdmin
@admin.register(Itemcategory)
class ItemcategoryAdmin(ImportExportModelAdmin):
    resource_class = ItemcategoryResource
    list_display = ('uacs', 'name')
    search_fields = ('uacs', 'name')

@admin.register(MasterItem)
class MasterItemAdmin(ImportExportModelAdmin):
    resource_classes = [MasterItemResource]
    list_display = ('name', 'category', 'unit', 'estimated_price', 'is_active')


@admin.register(Itemtype)
class ItemtypeAdmin(admin.ModelAdmin):
    list_display=['type_description']

@admin.register(generaldescription)
class General_Description_Admin(admin.ModelAdmin):
    list_display=['description']

@admin.register(Mode)
class Mode_Admin(admin.ModelAdmin):
    list_display=['mode_description']

@admin.register(Funds)
class Fund_Admin(admin.ModelAdmin):
    list_display=['fund_description']

@admin.register(Itemrequest)
class ItemrequestAdmin(admin.ModelAdmin):
    list_display = ['item_name','category','unit','estimated_price','office','status']
    search_fields = ('office__name', 'item_name','category__name')
    list_editable=['status']

class PpmpreportAdmin(admin.ModelAdmin):
    list_display = ['office','fiscal_year','report_type','ppmp_mode','is_submitted']
    search_fields = ('office','fiscal_year','report_type')
    list_editable=['is_submitted','report_type','ppmp_mode','fiscal_year']


admin.site.register(Office)
# admin.site.register(User)
# admin.site.register(Itemcategory)
# admin.site.register(Itemrequest)
# admin.site.register(MasterItem)
admin.site.register(PPMPReport,PpmpreportAdmin)


@admin.register(PPMPitem)
class Mode_Admin(admin.ModelAdmin):
    list_display=['item_general_description',
                  'item_type','masteritem','ppmpyear',
                  'item_mode','preprocure','start_date',
                  'end_date','expected_delivery','source_of_funds','qty',
                  'totalamount'
                  ]
