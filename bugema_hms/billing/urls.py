from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    path('', views.invoice_list, name='invoice_list'),
    path('<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('<int:pk>/pay/', views.make_payment, name='make_payment'),
    path('<int:invoice_id>/add-item/', views.add_invoice_item, name='add_invoice_item'),
    path('<int:pk>/pdf/', views.download_invoice_pdf, name='download_invoice_pdf'),
    path('dashboard/', views.billing_dashboard, name='dashboard'),

]
