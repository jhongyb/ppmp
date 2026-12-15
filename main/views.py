from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import User,PPMPitem,MasterItem,Itemrequest,PPMPReport,generaldescription,Itemtype,Funds,Mode
from .forms import ItemFormSet,ItemFormSetHelper,ItemrequestForm,ppmpupdateform,ItemForm
from django.http import JsonResponse
from django.db.models import Q,Sum
from .data import Data
from django.template.loader import render_to_string
from .reports import long_landscape
from  django.conf import settings
from pathlib import Path



@login_required(login_url='/')
def home(request):
    office=request.user.office
    master_items=MasterItem.objects.all()
    total_items=Data(request).myppmp_data()
    request_items=Itemrequest.objects.all()
    pending=request_items.filter(status='PENDING')
    approved=request_items.filter(status='APPROVED')
    context={"title":office,"master_items":len(master_items),"total_items":len(total_items),"request_items":len(request_items),
             'pending':len(pending),'approved':len(approved)}
    return render(request,'base.html',context)

@login_required(login_url='/')
def ppmpitem(request):
    data=PPMPitem.objects.filter(user=request.user)
    form= ItemFormSet(queryset=data)
    context={"title":'ITEMS','formset':form}
    return render(request,'items/ppmpitem.html',context)

@login_required(login_url='/')
def itemsmasterlist(request):
    data=MasterItem.objects.all().order_by('-estimated_price')[:100]
    ppmp=PPMPReport.objects.filter(office=request.user.office,is_submitted=False)
    dropdown=Data(request).dropdowns()
    if ppmp:
        if request.method=='POST':
            if 'btn_search' in request.POST:
                cri=request.POST["txtsearch"]
                data=MasterItem.objects.filter(Q(name__icontains=cri)).order_by('-estimated_price')[:500]
            elif 'btn_save' in request.POST:
                try:
                    data=request.POST
                    yr=data['year']
                    fund_id = request.POST.get('sof')
                    fund_instance = get_object_or_404(Funds, id=fund_id) if fund_id else None
                    ppmpinstance=get_object_or_404(PPMPReport,id=yr)
                    newdata=PPMPitem.objects.create(ppmpyear=ppmpinstance,
                                                    user=get_object_or_404(User,id=request.user.id),
                                                    masteritem=get_object_or_404(MasterItem,uid=data["itemnumber"]),
                                                    jan=data['jan'],feb=data['feb'],mar=data['mar'],
                                                    apr=data['apr'],may=data['may'],jun=data['jun'],
                                                    jul=data['jul'],aug=data['aug'],sep=data['sep'],
                                                    oct=data['oct'],nov=data['nov'],dec=data['dec'],
                                                    item_general_description=get_object_or_404(generaldescription,id=data['general_desc']),
                                                    item_mode=get_object_or_404(Mode,id=data['itemtype']),
                                                    start_date=data['spa'],
                                                    end_date=data['epa'],
                                                    expected_delivery=data['edip'],
                                                    source_of_funds=fund_instance,
                                                    )  
                    
                    newdata.save()
                    messages.success(request,f'Item Successfully Added!')
                    return redirect('myppmp')
                except Exception as e:
                    if "Field 'id' expected a number but got" in str(e):
                        messages.success(request,f'Something Error! No Item Entry Data Input!')
                    else:
                        messages.success(request,f'Something Error! {e}')
                    return redirect('itemsmasterlist')
            else:
                pass
        context={"title":'ITEMS MASTERLIST','items':data,'report':ppmp,'dropdown':dropdown}
        return render(request,'items/masteritem.html',context)
    else:
            messages.warning(request,'PPMP  NOT AVAILABLE OR NOT ACTIVE, PLEASE CONTACT ADMINISTRATOR!')
            context={"title":'ITEMS MASTERLIST','items':data,'report':ppmp,'dropdown':dropdown}
            return render(request,'items/masteritem.html',context)
    
@login_required(login_url='/')
def itemrequest(request):
    data=Data(request).itemsrequest_data()
    form=ItemrequestForm()
    context={"title":'ITEMS REQUEST MASTERLIST','form':form,'items':data}
    if request.method=='POST':
        if 'btn_search' in request.POST:
            cri=request.POST["txtsearch"]
            data=data.filter(Q(item_name__icontains=cri))[:100]
            context={"title":'ITEMS REQUEST MASTERLIST','items':data,'form':form}
            return render(request,'items/requestitem.html',context)
        elif 'btn_save_request' in request.POST:
            form = ItemrequestForm(request.POST)
            try:
                if form.is_valid():
                    rawdata = form.save(commit=False)
                    rawdata.requested_by = request.user
                    rawdata.office = request.user.office
                    rawdata.save()
                    return redirect('itemsrequest')
                else:
                    # FIX: Return render here if form is invalid so it doesn't return None
                    context = {"title": 'ITEMS REQUEST MASTERLIST', 'items': data, 'form': form}
                    return render(request, 'items/requestitem.html', context)
            except Exception as e:
                messages.error(request, e)
                # FIX: Return render here if an exception happens
                context = {"title": 'ITEMS REQUEST MASTERLIST', 'items': data, 'form': form}
                return render(request, 'items/requestitem.html', context)
    else:
        context={"title":'ITEMS REQUEST MASTERLIST','items':data,'form':form}
        return render(request,'items/requestitem.html',context)

@login_required(login_url='/')
def reports(request):
    context=Data(request).dropdowns()
    return render(request,'items/reports.html',context)

@login_required(login_url='/')
def myppmp(request):
    if request.method=='POST':
        cri=request.POST["txtsearch"]
        data=Data(request).myppmp_data().filter(masteritem__name__icontains=cri)[:100]
    else:
        data=Data(request).myppmp_data()[:100]

    context={'data':data}
    return render(request,'items/myppmp.html',context)

@login_required(login_url='/')
def myppmp_pdf(request):
    logo_url=Path(settings.BASE_DIR)/"static"/"img"/"LOGO.png"
    logo_bp=Path(settings.BASE_DIR)/"static"/"img"/"BP.png"
    data=Data(request).myppmp_data()
    ofz=Data(request).report_office()
    total=sum(i.totalamount for i in data)
    context={'office':str(request.user.office).split('-')[1],'title':'MY PPMP',
             'data':data,'total':total,'ofdata':ofz,
             'logo_url':logo_url.resolve().as_uri,
             'logo_bp':logo_bp.resolve().as_uri}
    html= render_to_string('reports/ppmp_pdf.html',context)
    return long_landscape(html)

 
@login_required(login_url='/')
def app_pdf(request):
    data=Data(request).myppmp_data()
    ofz=Data(request).report_office()
    total=sum(i.totalamount for i in data)
    context={'data':data,'total':total,'office':str(request.user.office).split('-')[1],'ofdata':ofz}
    html= render_to_string('reports/app_pdf.html',context)
    return long_landscape(html)

@login_required(login_url='/')
def myppmpupdate(request,pk):
    ppmpdata=PPMPitem.objects.get(pk=pk)
    if request.method=='POST':
        form=ppmpupdateform(request.POST,instance=ppmpdata)
        try:
            if form.is_valid():
                rdata=form.save(commit=False)
                rdata.user=request.user
                rdata.save()

                messages.success(request,'ITEM UPDATED SUCCESSFULLY!')
                return redirect('myppmp')
            else:
                messages.error(request,'SOMETHING ERROR: ITEM NOT UPDATED SUCCESSFULLY!')
                return redirect('myppmp')
        except Exception as e:
                messages.error(request,f'SOMETHING ERROR: {e}!')
                return redirect('myppmp')

    else:
        form=ppmpupdateform(instance=ppmpdata)
    context={"title":'ITEMS MASTERLIST', 'form':form}
    return render(request,'items/ppmpitemupdate.html',context)

@login_required(login_url='/')
def myppmpdelete(request,pk):
    data=PPMPitem.objects.get(pk=pk)
    if data:
        data.delete()
        messages.error(request,'ITEM SUCCESSFULLY REMOVED!')
        return redirect('myppmp')
    return redirect('myppmp')