from django.contrib import admin
from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget
from .models import Itemcategory, MasterItem


class DynamicCategoryWidget(ForeignKeyWidget):
    def clean(self, value, row=None, *args, **kwargs):
        if not value:
            return None
        value_str = str(value).strip()
        # Prepend 'Category ' if the spreadsheet only has numeric IDs (e.g., '1')
        category_name = f"Category {value_str}" if value_str.isdigit() else value_str
        category, _ = Itemcategory.objects.get_or_create(name=category_name)
        return category
    
class MasterItemResource(resources.ModelResource):
    # Map Excel column "Category" -> ForeignKey category field
    category = fields.Field(
        column_name='Category',
        attribute='category',
        widget=DynamicCategoryWidget(Itemcategory, field='name')
    )
    # Map Excel column "Item Description & Technical Specifications" -> name field
    name = fields.Field(
        column_name='Item Description & Technical Specifications',
        attribute='name'
    )
    # Map Excel column "Unit of Measure" -> unit field
    unit = fields.Field(
        column_name='Unit of Measure',
        attribute='unit'
    )

    class Meta:
        model = MasterItem
        fields = ('id', 'category', 'name', 'unit', 'estimated_price', 'is_active')
        import_id_fields = []


class MasterItemResource(resources.ModelResource):
    # Map Excel column "Category" -> ForeignKey category field
    category = fields.Field(
        column_name='Category',
        attribute='category',
        widget=DynamicCategoryWidget(Itemcategory, field='name')
    )
    # Map Excel column "Item Description & Technical Specifications" -> name field
    name = fields.Field(
        column_name='Item Description & Technical Specifications',
        attribute='name'
    )
    # Map Excel column "Unit of Measure" -> unit field
    unit = fields.Field(
        column_name='Unit of Measure',
        attribute='unit'
    )

    class Meta:
        model = MasterItem
        fields = ('id', 'category', 'name', 'unit', 'estimated_price', 'is_active')
        import_id_fields = []