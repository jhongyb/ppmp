from .models import Itemrequest
from .models import *
from django.db.models import Q,F, IntegerField, Value,Sum,ExpressionWrapper, DecimalField

from django.db.models.functions import Coalesce
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

@login_required(login_url='/')
class Data:
    def __init__(self,request):
        self.request=request
        self.user=request.user
        self.ofice= request.user.office

    def itemsrequest_data(self):
        if self.user.is_superuser:
            data=Itemrequest.objects.all()
        else:
            data=Itemrequest.objects.all().filter(office=self.ofice)

        dta=data
        return dta

    def myppmp_data(self):
        if self.user.is_superuser:
            data=PPMPitem.objects.all()
        else:
            data=PPMPitem.objects.select_related("masteritem","ppmpyear").filter(ppmpyear__office=self.ofice)

        dta=data
        return dta

    def dropdowns(self):
        type=Itemtype.objects.all()
        gendes=generaldescription.objects.all()
        mode=Mode.objects.all()
        fund=Funds.objects.all().order_by('-fund_description')
        ppmp=PPMPReport.objects.all().order_by('-fiscal_year')
        data={'type':type,'general_description':gendes,'mode':mode,'fund':fund,'ppmp':ppmp}
        return data

    def report_office(self):
        data=Office.objects.get(id=self.ofice.id)
        return data

    def app_summary(self):
        if self.user.is_superuser:
            data=MasterItem.objects.values('uid','name','estimated_price','category__uacs','unit').annotate(
                sjan=Coalesce(Sum("ppmpitem__jan"),Value(0),output_field=IntegerField()),
                sfeb=Coalesce(Sum("ppmpitem__feb"),Value(0),output_field=IntegerField()),
                smar=Coalesce(Sum("ppmpitem__mar"),Value(0),output_field=IntegerField()),
                sq1=Coalesce(Sum("ppmpitem__jan"),Value(0)) + Coalesce(Sum("ppmpitem__feb"),Value(0))+Coalesce(Sum("ppmpitem__mar"),Value(0)),
                q1amount=(Coalesce(Sum("ppmpitem__jan"),Value(0)) + Coalesce(Sum("ppmpitem__feb"),Value(0))+Coalesce(Sum("ppmpitem__mar"),Value(0))) * F('estimated_price'),

                       
                sapr=Coalesce(Sum("ppmpitem__apr"),Value(0),output_field=IntegerField()),
                smay=Coalesce(Sum("ppmpitem__may"),Value(0),output_field=IntegerField()),
                sjun=Coalesce(Sum("ppmpitem__jun"),Value(0),output_field=IntegerField()),
                sq2=Coalesce(Sum("ppmpitem__apr"),Value(0)) + Coalesce(Sum("ppmpitem__may"),Value(0))+Coalesce(Sum("ppmpitem__jun"),Value(0)),
                q2amount=(Coalesce(Sum("ppmpitem__apr"),Value(0)) + Coalesce(Sum("ppmpitem__may"),Value(0))+Coalesce(Sum("ppmpitem__jun"),Value(0))) * F('estimated_price'),

                sjul=Coalesce(Sum("ppmpitem__jul"),Value(0),output_field=IntegerField()),
                saug=Coalesce(Sum("ppmpitem__aug"),Value(0),output_field=IntegerField()),
                ssep=Coalesce(Sum("ppmpitem__sep"),Value(0),output_field=IntegerField()),
                sq3=Coalesce(Sum("ppmpitem__jul"),Value(0)) + Coalesce(Sum("ppmpitem__aug"),Value(0))+Coalesce(Sum("ppmpitem__sep"),Value(0)),
                q3amount=(Coalesce(Sum("ppmpitem__jul"),Value(0)) + Coalesce(Sum("ppmpitem__aug"),Value(0))+Coalesce(Sum("ppmpitem__sep"),Value(0))) * F('estimated_price'),

                soct=Coalesce(Sum("ppmpitem__oct"),Value(0),output_field=IntegerField()),
                                snov=Coalesce(Sum("ppmpitem__nov"),Value(0),output_field=IntegerField()),
                                sdec=Coalesce(Sum("ppmpitem__dec"),Value(0),output_field=IntegerField()),
                                sq4=Coalesce(Sum("ppmpitem__oct"),Value(0)) + Coalesce(Sum("ppmpitem__nov"),Value(0))+Coalesce(Sum("ppmpitem__dec"),Value(0)),
                                q4amount=(Coalesce(Sum("ppmpitem__oct"),Value(0)) + Coalesce(Sum("ppmpitem__nov"),Value(0))+Coalesce(Sum("ppmpitem__dec"),Value(0))) * F('estimated_price')
                            
            
            )
            return data
        else:
            data='Itemrequest.objects.all().filter(office=self.ofice)'

        dta=data
        return dta

    def app2_data(self):
            if self.user.is_superuser:
                total_qty = (
                F("jan") + F("feb") + F("mar") +
                F("apr") + F("may") + F("jun") +
                F("jul") + F("aug") + F("sep") +
                F("oct") + F("nov") + F("dec")
        )
                data=PPMPitem.objects.select_related("masteritem", 
                                                     "masteritem__category",
                                                     "ppmpyear", 
                                                     "ppmpyear__office",
                                                     "fund").values(
                                                            "id",
                                                            "masteritem__category__uacs",
                                                            "masteritem__name",
                                                            "ppmpyear__fiscal_year",
                                                            "ppmpyear__office__code",
                                                            "item_mode__mode_description",
                                                            "source_of_funds__fund_description",
                                                     ).annotate(
                                                         totalamount=ExpressionWrapper(
                                                         total_qty * F("masteritem__estimated_price"),
                                                        output_field=DecimalField(max_digits=14, decimal_places=2),
                )
                                                     )
                return data
            else:
                data='Itemrequest.objects.all().filter(office=self.ofice)'
    
            dta=data
            return dta
    
