from django.db import models
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Paiement, Client, MethodePaiement

class CustomUserCreationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    telephone = forms.CharField(max_length=20, required=True, label="Téléphone", widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('first_name', 'last_name', 'email')

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['nom', 'prenom', 'email', 'telephone']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
        }

class MethodePaiementForm(forms.ModelForm):
    class Meta:
        model = MethodePaiement
        fields = ['libelle', 'frais_associes']
        widgets = {
            'libelle': forms.TextInput(attrs={'class': 'form-control'}),
            'frais_associes': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

class PaiementForm(forms.ModelForm):
    class Meta:
        model = Paiement
        fields = ['client', 'montant', 'date_paiement', 'methode_paiement', 'statut']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'date_paiement': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'methode_paiement': forms.Select(attrs={'class': 'form-select'}),
            'statut': forms.Select(attrs={'class': 'form-select'}),
        }

class PaiementFilterForm(forms.Form):
    client_name = forms.CharField(
        required=False, 
        label="Nom du client",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Rechercher par nom...'})
    )
    methode_paiement = forms.ModelChoiceField(
        queryset=MethodePaiement.objects.all(), 
        required=False,
        empty_label="Toutes les méthodes",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label="Date Début"
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label="Date Fin"
    )
    statut = forms.ChoiceField(
        choices=[('', 'Tous')] + Paiement.STATUT_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
