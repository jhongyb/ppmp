from django.urls import path
from django.contrib.auth import views as auth_views
from .forms import UserLoginForm
from .import views
from . import reports


urlpatterns=[
    path('', auth_views.LoginView.as_view(template_name='login.html',authentication_form=UserLoginForm), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('home/',views.home,name='home'),

    path('items/',views.ppmpitem,name='ppmpitem'),
    path('items/masterlist',views.itemsmasterlist,name='itemsmasterlist'),
    path('items/itemsrequest',views.itemrequest,name='itemsrequest'),
    path('items/myppmp',views.myppmp,name='myppmp'),
    path('items/myppmp<pk>update',views.myppmpupdate,name='myppmpupdate'),
    path('items/myppmp<pk>delete',views.myppmpdelete,name='myppmpdelete'),

    path('ppmp/reports',views.reports,name='reports'),
    path('ppmp/reports_my_ppmp_pdf',views.myppmp_pdf,name='myppmp_pdf'),
    path('ppmp/reports_my_ppmp_excel',reports.export_ppmp_excel,name='export_ppmp_excel'),

    path('ppmp/reports_app_pdf',reports.app_report,name='app_report'),
    path('ppmp/reports_app_excel',reports.export_app_excel,name='export_app_excel'),
    path('ppmp/reports_app_ppmp_mode_pdf/<md>',reports.ppmp_mode_report,name='ppmp_mode_pdf'),
    path('ppmp/reports_app2_pdf/',reports.app2PDF,name='app2PDF'),
]