import io,os
from django.http import FileResponse,HttpResponse
from django.shortcuts import get_object_or_404,render,redirect
from reportlab.pdfgen import canvas
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.contrib.staticfiles import finders
from reportlab.lib.pagesizes import A4
from django.db.models import F,Value
import datetime 
import pdfkit
from django.template.loader import render_to_string
from django.db.models.functions import Substr,StrIndex,ExtractYear
from django.utils import timezone

from openpyxl.styles import Alignment,Font,Border,Side,PatternFill
import openpyxl
from openpyxl.utils import get_column_letter
from django.http import HttpResponse
from .data import Data

def long_landscape(html):
       options = {
          'page-size':'Folio',
          'orientation':'landscape',
          'encoding': "UTF-8",
            'margin-top': '0.5in',
            'margin-right': '0.2in',
            'margin-bottom': '0.3in',
            'margin-left': '0.2in',
            'encoding': "UTF-8",
            'enable-local-file-access': True,
            'footer-left': '© ICT BAGUMBAYAN 2026',
            'footer-right':'Page  [PAGE] of [topage]',
            'title':"REPORT",
            'footer-Font-size':'6',
       }
       config =pdfkit.configuration(wkhtmltopdf='./static/wkhtmltopdf.exe') 
       pdf = pdfkit.from_string(html, False, configuration=config, 
       options=options)
       response = HttpResponse(pdf, content_type='application/pdf')
       response['Content-Disposition'] = 'inline; filename="{}_{}.pdf"'.format('Report','12')
       return response

def export_ppmp_excel(request):
    office=request.user.office
    data=Data(request).myppmp_data()
    wb = openpyxl.Workbook()
    ws = wb.active

    ws['A1']="Republic of the Philippines"
    ws['A2']="Province of Sultan Kudarat"
    ws['A3']="Municipality of Bagumbayan"
    ws['A5']=str(office)
    ws['A6']="PROJECT PROCUREMENT MANAGEMENT PLAN (PPMP) NO. ___ "
    

    ws.merge_cells('A1:L1')
    ws.merge_cells('A2:L2')
    ws.merge_cells('A3:L3')
    ws.merge_cells('A5:L5')
    ws.merge_cells('A6:L6')
    ws.merge_cells('A12:E12')
    ws.merge_cells('F12:H12')
    ws.merge_cells('I12:J12')
    ws.merge_cells('K12:K13')
    ws.merge_cells('L12:L13')

    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws['A2'].alignment = Alignment(horizontal='center', vertical='center')
    ws['A3'].alignment = Alignment(horizontal='center', vertical='center')
    ws['A5'].alignment = Alignment(horizontal='center', vertical='center')
    ws['A6'].alignment = Alignment(horizontal='center', vertical='center')
    ws['A12'].alignment = Alignment(horizontal='center', vertical='center')
    ws['F12'].alignment = Alignment(horizontal='center', vertical='center')
    ws['I12'].alignment = Alignment(horizontal='center', vertical='center')

    b=['A5','A6']
    for t in b:
          ws[t].font=Font(bold=True)

    ws['F7']="INDICATIVE"
    ws['F7'].alignment = Alignment(horizontal='center', vertical='center')
    ws['H7']="FINAL"
    ws['H7'].alignment = Alignment(horizontal='center', vertical='center')

    ws["A9"]="Fiscal Year : 2026"
    ws["A10"]=f"End-User or Emplementing Unit : {str(office).split('-')[1]}"
    ws["A12"]="PROCUREMENT PROJECT DETAILS"
    ws["F12"]="PROJECTED TIMELINE (MM/YYYY)"
    ws["I12"]="FUNDING DETAILS"
    ws["A13"]="General Description and Objective of the Project to be Procured"
    ws["B13"]="Type of the Project to be Procured (whether Goods, Infrastructure and Consulting Services)"
    ws["C13"]="Quantity and Size of the Project to be Procured  "
    ws["D13"]="Recommended Mode of Procurement "
    ws["E13"]="Pre-Procurement Conference, if applicable (Yes/No)"
    ws["F13"]="Start of Procurement Activity"
    ws["G13"]="End of Procurement Activity"
    ws["H13"]="Expected Delivery/ Implementation Period"
    ws["I13"]="Source of Funds"
    ws["J13"]="Estimated Budget / Authorized Budgetary Allocation (PhP)"
    ws["K12"]="Attached Supporting Documents"
    ws["L12"]="Remarks"

    ws.append(["Column 1", "Column 2", "Column 3", "Column 4", "Column 5", "Column 6", "Column 7", "Column 8", "Column 9", "Column 10", "Column 11", "Column 12"])
    for i in data:
        ws.append([i.item_general_description.description,
                   i.item_type.type_description if i.item_type else '' , 
                   f"{i.qty} {i.masteritem.unit.upper()} {i.masteritem.name.upper()}",
                   i.item_mode.mode_description if i.item_mode else '',
                   i.preprocure if i.preprocure else '',
                   i.start_date.strftime("%b %Y") if i.start_date else '',
                   i.end_date.strftime("%b %Y") if i.end_date else '',
                   i.expected_delivery.strftime("%b %Y") if i.expected_delivery else '',
                   i.source_of_funds.fund_description if i.source_of_funds else '',
                   i.totalamount if i.totalamount else 0,

                   ])
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = 20

    b=['A5','A6','A9','A10','A12','F12','I12',]
    for t in b:
          ws[t].font=Font(bold=True)

    #WRAPPED TEXT
    W=['A13','K12','L12','A14','B14','C14','D14','E14','F14','G14','H14','I14','J14','K14','L14']
    for t in W:
          ws[t].alignment=Alignment(horizontal='center', vertical='center',wrap_text=True)

    thin_border = Border(
    left=Side(style='thin', color='000000'),
    right=Side(style='thin', color='000000'),
    top=Side(style='thin', color='000000'),
    bottom=Side(style='thin', color='000000')
    )
    for row in ws['A13:J13']:
            for cell in row:
                cell.alignment = Alignment(horizontal='center', vertical='center',wrap_text=True)
    for row in ws['A12:L14']:
        for cell in row:
            cell.border = thin_border
          
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename='+ f"{office}.xlsx"
    wb.save(response)
    return response

def export_app_excel(request):
    office=request.user.office
    data=Data(request).myppmp_data()
    white_fill=PatternFill(start_color='FFFFFF',end_color='FFFFFF',fill_type="solid")
    wb = openpyxl.Workbook()
    ws = wb.active
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = 15
    for row in  ws["A1":"AA25"]:
         for cell in row:
              cell.fill=white_fill

    ws['A1']="APP-CSE 2026 FORM"
    ws['A2']="ANNUAL PROCUREMENT PLAN - COMMON-USE SUPPLIES AND EQUIPMENT (APP-CSE) 2026 FORM"
    ws['A3']="Introduction"
    ws['A4']="""This form contains the common-use supplies and equipment (CSE) being carried by the Procurement Service-Department of Budget and Management (PS-DBM) that shall be purchased by governement agencies.
                Consistent with the DBM Circular Letter Nos. 2011-6 and 2011-6-A dated 25 August 2011 and September 2011, respectively, the APP-CSE shall serve as the agency's annual procurement request for all its CSE requirements.
                Only agencies with uploaded APP-CSE in the Modernized Philippine Governmnent Electronic Procurement  System (mPhilGEPS) will be able to purchase CSE from the PS-DBM.
                Note that the items listed in this form have been arranged in accordance with the united Nations Standard Products and Services Code(UNSPSC).
              """
    ws['A6']="Reminders"
    ws['A7']="1.0"
    ws['A8']="2.0"
    ws['A9']="3.0"
    ws['A10']="4.0"
    ws['A11']="5.0"
    ws['A12']="6.0"
    ws['A13']="7.0"
    ws['A14']="8.0"
    ws['A15']="9.0"

    ws['B7']="The APP-CSE from must be accomplished using Microsoft Excel format.  The APP-CSE shall be deemed incorrect or invalid if the form used is other than the prescribed format which is downloadable from the mPHILGEPS and Downloads page of PS-DBM website (www.ps-philgeps.gov.ph)"
    ws['B8']="All information must be provided accurately."
    ws['B9']="Kindly refer to the CSE catalogue on the PS-DBM website (wwww.ps-philgeps.gov.ph) under the What we Sell tab for the detailed tecnical specifications and sample photo of the items. "
    ws['B10']="Do not delete add or revise any items or orws of this form otherwise the form will be deemed invalid"
    ws['B11']="For items no included on the list of PART II, a separate form with the file name APP-CSE 2026"
    ws['B12']="Once signed and approved by the Property/Supply Officer, Accountant/Budget Officer, and Head of the Agency/Office, kindly upload the soft copy of the APP-CSE in Microsoft Office Excel format as well as the original signed copy in Portable Document Format (PDF) to tje agency's mPhilGEPS account on or before thre prescribed period deadline.  Any APP-CSE form that is unsigned or has incomplete\
        signature shall deemed invalid."
    ws['B13']="Should there be changes in the agency's CSE requirements, the agency may edit thier uploaded APP-CSE directly on thier mPhilGEPS account.  However, the agency must ensure that a signed and approved copy of the supplimental APP-CSE form in available. Note that all CSE requirements in excess of the quatities indicated in the original APP-CSE form will not covered by a supplemental APP_CSE."
    ws['B14']="Please be advised tht modification of product codes may be implemented without prior notification.  Should such changes occur, It will be necessary for agencies with CSE requirements to edit and submit of Supplemental APP-CSE on thier PhilGEPS account."
    ws['B15']="For further assistance of clarification, agencies may contact the Marketing and sales Division of PS-DBM through its mobile numbers 0918-2954426(Smart) 0962-8255199 (Smart), or email appcse.hrlpdesk.@ps-philgeps.gov.ph. or visit the PS-DBM website (www.ps-philgeps.gov.ph) "
    ws['A17']= "Note: The APP-CSE for FY 2026 must be submitted on or before 31 August 2025. "
    ws['C19']= "Department/Bureau/Office"
    ws['C20']= "Region"
    ws['C21']= "Address"

    ws['I19']= "Agency CODE/UACS :"
    ws['I20']= "Organization Type :"

    ws['I19']= "Contact Person :"
    ws['I20']= "Position :"
    ws['I21']= "Email :"
    ws['I22']= "Telephone/Mobile Nos:"


    ws['A24']= "Item & Specifications"
    ws['D24']= "Unit of Measure"
    ws['E24']= "Monthly Quantity Requirement"
    ws['Y24']= "Monthly Quantity Requirement"
    ws['Z4']= "Monthly Quantity Requirement"
    ws['AA24']= "Monthly Quantity Requirement"

    ws['E25']= "Jan"
    ws['F25']= "Feb"
    ws['G25']= "Mar"
    ws['H25']= "Q1"
    ws['I25']= "Q1 Amount"

    ws['J25']= "Apr"
    ws['K25']= "May"
    ws['L25']= "Jun"
    ws['M25']= "Q2"
    ws['N25']= "Q2 Amount"

    ws['O25']= "Jul"
    ws['P25']= "Aug"
    ws['Q25']= "Sep"
    ws['R25']= "Q3"
    ws['S25']= "Q3 Amount"

    ws['T25']= "Oct"
    ws['U25']= "Nov"
    ws['V25']= "Dec"
    ws['W25']= "Q4"
    ws['X25']= "Q4 Amount"


    for i in range(7,16):
         s=f"A{i}",f"B{i}"
         ws[s[0]].font=Font(size=6)
         ws[s[1]].font=Font(size=6)
    ws.row_dimensions[4].height=45
    ws.column_dimensions['A'].width=5
    

    ws.merge_cells('A1:AA1')
    ws.merge_cells('A2:AA2')
    ws.merge_cells('A4:AA4')
    ws.merge_cells('A24:C25')
    ws.merge_cells('D24:D25')
    ws.merge_cells('E24:X24')
    #Small Font
    smallfont=['A3','A6','A17']
    for i in smallfont:
         ws[i].font=Font(size=6,italic=True)

    #text center
    tcenter=['A1','A2','A4','A24']
    for t in tcenter:
         ws[t].alignment=Alignment(horizontal='center', vertical='center')

    #text rigth
    textrigth=['C19','C20','C21']
    for t in textrigth:
         ws[t].alignment=Alignment(horizontal='right', vertical='center')
         
    #text bold
    b=['A2','A4']
    for t in b:
          ws[t].font=Font(bold=True)

    #text fontsize 8
    tfs=['A1','A2','A4']
    for i in tfs:
         ws[i].font=Font(size=6)


 
    ws.append(["Column 1", "Column 2", "Column 3", "Column 4", "Column 5", "Column 6", "Column 7", "Column 8", "Column 9", "Column 10", "Column 11", "Column 12"])
    for i in data:
        ws.append([i.item_general_description.description,
                   i.item_type.type_description if i.item_type else '' , 
                   f"{i.qty} {i.masteritem.unit.upper()} {i.masteritem.name.upper()}",
                   i.item_mode.mode_description if i.item_mode else '',
                   i.preprocure if i.preprocure else '',
                   i.start_date.strftime("%b %Y") if i.start_date else '',
                   i.end_date.strftime("%b %Y") if i.end_date else '',
                   i.expected_delivery.strftime("%b %Y") if i.expected_delivery else '',
                   i.source_of_funds.fund_description if i.source_of_funds else '',
                   i.totalamount if i.totalamount else 0,

                   ])


    #WRAPPED TEXT
    W=['A4','A24','D24']
    for t in W:
          ws[t].alignment=Alignment(horizontal='center', vertical='center',wrap_text=True)

    thin_border = Border(
    left=Side(style='thin', color='000000'),
    right=Side(style='thin', color='000000'),
    top=Side(style='thin', color='000000'),
    bottom=Side(style='thin', color='000000')
    )
          
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename='+ f"{office}.xlsx"
    wb.save(response)
    return response


def ppmp_mode_report(request,md):
    data=Data(request).myppmp_data().filter(ppmpyear__ppmp_mode=md)
    ofz=Data(request).report_office()
    total=sum(i.totalamount for i in data)
    context={'data':data,'total':total,'office':str(request.user.office).split('-')[1],'ofdata':ofz}
    html= render_to_string('reports/ppmp_pdf.html',context)
    return long_landscape(html)


def app_report(request):
    rawdata=Data(request).app_summary()
    # total=sum(i.totalamount for i in data)
    data=rawdata.annotate(totalqty=F('sq1')+F('sq2')+F('sq3')+F('sq4'),totalamount=F('q1amount')+F('q2amount')+F('q3amount')+F('q4amount')).filter(totalamount__gt=0)
    context={'data':data}
    html= render_to_string('reports/app_pdf.html',context)
    return long_landscape(html)



def export_app(request):
    office=request.user.office
    data=Data(request).myppmp_data()
    white_fill=PatternFill(start_color='FFFFFF',end_color='FFFFFF',fill_type="solid")
    wb = openpyxl.Workbook()
    ws = wb.active
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = 15
    for row in  ws["A1":"AA25"]:
         for cell in row:
              cell.fill=white_fill

   

    ws['A24']= "Item & Specifications"
    ws['D24']= "Unit of Measure"
    ws['E24']= "Monthly Quantity Requirement"
    ws['Y24']= "Monthly Quantity Requirement"
    ws['Z4']= "Monthly Quantity Requirement"
    ws['AA24']= "Monthly Quantity Requirement"

    ws['E25']= "Jan"
    ws['F25']= "Feb"
    ws['G25']= "Mar"
    ws['H25']= "Q1"
    ws['I25']= "Q1 Amount"

    ws['J25']= "Apr"
    ws['K25']= "May"
    ws['L25']= "Jun"
    ws['M25']= "Q2"
    ws['N25']= "Q2 Amount"

    ws['O25']= "Jul"
    ws['P25']= "Aug"
    ws['Q25']= "Sep"
    ws['R25']= "Q3"
    ws['S25']= "Q3 Amount"

    ws['T25']= "Oct"
    ws['U25']= "Nov"
    ws['V25']= "Dec"
    ws['W25']= "Q4"
    ws['X25']= "Q4 Amount"


    for i in range(7,16):
         s=f"A{i}",f"B{i}"
         ws[s[0]].font=Font(size=6)
         ws[s[1]].font=Font(size=6)
    ws.row_dimensions[4].height=45
    ws.column_dimensions['A'].width=5
    

    ws.merge_cells('A1:AA1')
    ws.merge_cells('A2:AA2')
    ws.merge_cells('A4:AA4')
    ws.merge_cells('A24:C25')
    ws.merge_cells('D24:D25')
    ws.merge_cells('E24:X24')
    #Small Font
    smallfont=['A3','A6','A17']
    for i in smallfont:
         ws[i].font=Font(size=6,italic=True)

    #text center
    tcenter=['A1','A2','A4','A24']
    for t in tcenter:
         ws[t].alignment=Alignment(horizontal='center', vertical='center')

    #text rigth
    textrigth=['C19','C20','C21']
    for t in textrigth:
         ws[t].alignment=Alignment(horizontal='right', vertical='center')
         
    #text bold
    b=['A2','A4']
    for t in b:
          ws[t].font=Font(bold=True)

    #text fontsize 8
    tfs=['A1','A2','A4']
    for i in tfs:
         ws[i].font=Font(size=6)


 
    ws.append(["Column 1", "Column 2", "Column 3", "Column 4", "Column 5", "Column 6", "Column 7", "Column 8", "Column 9", "Column 10", "Column 11", "Column 12"])
    for i in data:
        ws.append([i.item_general_description.description,
                   i.item_type.type_description if i.item_type else '' , 
                   f"{i.qty} {i.masteritem.unit.upper()} {i.masteritem.name.upper()}",
                   i.item_mode.mode_description if i.item_mode else '',
                   i.preprocure if i.preprocure else '',
                   i.start_date.strftime("%b %Y") if i.start_date else '',
                   i.end_date.strftime("%b %Y") if i.end_date else '',
                   i.expected_delivery.strftime("%b %Y") if i.expected_delivery else '',
                   i.source_of_funds.fund_description if i.source_of_funds else '',
                   i.totalamount if i.totalamount else 0,

                   ])


    #WRAPPED TEXT
    W=['A4','A24','D24']
    for t in W:
          ws[t].alignment=Alignment(horizontal='center', vertical='center',wrap_text=True)

    thin_border = Border(
    left=Side(style='thin', color='000000'),
    right=Side(style='thin', color='000000'),
    top=Side(style='thin', color='000000'),
    bottom=Side(style='thin', color='000000')
    )
          
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename='+ f"{office}.xlsx"
    wb.save(response)
    return response

def app2PDF(request):
    rawdata=Data(request).app2_data().order_by("masteritem__name",)
    # total=sum(i.totalamount for i in data)
    # data=rawdata.annotate(totalqty=F('sq1')+F('sq2')+F('sq3')+F('sq4'),totalamount=F('q1amount')+F('q2amount')+F('q3amount')+F('q4amount')).filter(totalamount__gt=0)
    data=rawdata
    context={'data':data}
    html= render_to_string('reports/app2pdf.html',context)
    return long_landscape(html)