from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('register/', views.register, name='register'),
    path('', views.dashboard, name='dashboard'),
    
    # Paiements
    path('paiements/', views.paiement_list, name='paiement_list'),
    path('paiements/ajouter/', views.ajouter_paiement, name='paiement_create'), # Matching sequence diagram
    path('paiements/<int:pk>/edit/', views.paiement_update, name='paiement_update'),
    path('paiements/<int:pk>/delete/', views.paiement_delete, name='paiement_delete'),
    
    # Clients CRUD
    path('clients/', views.client_list, name='client_list'),
    path('clients/create/', views.client_create, name='client_create'),
    path('clients/<int:pk>/edit/', views.client_update, name='client_update'),
    path('clients/<int:pk>/delete/', views.client_delete, name='client_delete'),
    
    # Methodes CRUD
    path('methods/', views.method_list, name='method_list'),
    path('methods/create/', views.method_create, name='method_create'),
    path('methods/<int:pk>/edit/', views.method_update, name='method_update'),
    path('methods/<int:pk>/delete/', views.method_delete, name='method_delete'),
    
    # Client views
    path('history/', views.client_history, name='client_history'),
    path('summary/', views.payment_summary, name='payment_summary'),
]
