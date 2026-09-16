from django.urls import path
from django.contrib.auth import views as auth_views
from .forms import UserLoginForm
from .import views


urlpatterns=[
    path('', auth_views.LoginView.as_view(template_name='login.html',authentication_form=UserLoginForm), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('home/',views.home,name='home'),

    path('items/',views.ppmpitem,name='ppmpitem'),
    path('items/masterlist',views.itemsmasterlist,name='itemsmasterlist'),
    path('items/message',views.message,name='message'),
]