from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import User,PPMPitem,MasterItem
from .forms import ItemFormSet,ItemFormSetHelper
from django.http import JsonResponse
from django.db.models import Q



@login_required(login_url='/')
def home(request):
    office=request.user.office
    context={"title":office}
    return render(request,'base.html')

@login_required(login_url='/')
def ppmpitem(request):
    data=PPMPitem.objects.filter(user=request.user)
    form= ItemFormSet(queryset=data)
    context={"title":'ITEMS PROCUREMENT PLAN','formset':form}
    return render(request,'items/ppmpitem.html',context)

@login_required(login_url='/')
def itemsmasterlist(request):
    data=MasterItem.objects.all()[:100]
    if request.method=='POST':
        cri=request.POST["txtsearch"]
        data=MasterItem.objects.filter(Q(name__icontains=cri)).order_by('-estimated_price')[:500]
        context={"title":'ITEMS MASTERLIST','items':data}
        return render(request,'items/masteritem.html',context)
    else:
        context={"title":'ITEMS MASTERLIST','items':data}
        return render(request,'items/masteritem.html',context)

@login_required(login_url='/')
def message(request):
    if request.method=='POST':
        return JsonResponse({'status':'success'})
    else:
         return JsonResponse({'status':'Something Error'})