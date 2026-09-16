from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from.models import Office,User,Itemcategory,Itemrequest,MasterItem,PPMPReport,PPMPitem
from import_export.admin import ImportExportModelAdmin
from .resource import *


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


@admin.register(Itemcategory)
class ItemcategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')

@admin.register(MasterItem)
class MasterItemAdmin(ImportExportModelAdmin):
    resource_classes = [MasterItemResource]
    list_display = ('name', 'category', 'unit', 'estimated_price', 'is_active')

admin.site.register(Office)
# admin.site.register(User)
# admin.site.register(Itemcategory)
admin.site.register(Itemrequest)
# admin.site.register(MasterItem)
admin.site.register(PPMPReport)
admin.site.register(PPMPitem)
