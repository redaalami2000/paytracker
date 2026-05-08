from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.db.models import Sum, Q
from .models import Paiement, MethodePaiement, Client
from .forms import PaiementForm, PaiementFilterForm, ClientForm, MethodePaiementForm, CustomUserCreationForm

def is_admin(user):
    return user.is_staff or user.is_superuser

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Automatically create a Client record for the new user
            Client.objects.create(
                nom=user.last_name,
                prenom=user.first_name,
                email=user.email,
                telephone=form.cleaned_data.get('telephone')
            )
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    if is_admin(request.user):
        # Admin Summary
        total = Paiement.objects.aggregate(Sum('montant'))['montant__sum'] or 0
        total_valide = Paiement.objects.filter(statut='valide').aggregate(Sum('montant'))['montant__sum'] or 0
        total_attente = Paiement.objects.filter(statut='attente').aggregate(Sum('montant'))['montant__sum'] or 0
        recent_paiements = Paiement.objects.all().order_by('-created_at')[:5]
        return render(request, 'dashboard.html', {
            'total': total,
            'total_valide': total_valide,
            'total_attente': total_attente,
            'recent_paiements': recent_paiements
        })
    else:
        # Client View - Match by email or username? 
        # For this project, let's assume a Client profile is linked to the User somehow, 
        # or we just filter by the email address matching.
        client = Client.objects.filter(email=request.user.email).first()
        paiements = []
        if client:
            paiements = Paiement.objects.filter(client=client).order_by('-date_paiement')
        return render(request, 'payments/client_history.html', {'paiements': paiements})

# --- PAIEMENTS CRUD ---

@login_required
@user_passes_test(is_admin)
def paiement_list(request):
    form = PaiementFilterForm(request.GET)
    paiements = Paiement.objects.all()
    
    if form.is_valid():
        if form.cleaned_data['client_name']:
            name = form.cleaned_data['client_name']
            paiements = paiements.filter(Q(client__nom__icontains=name) | Q(client__prenom__icontains=name))
        if form.cleaned_data['methode_paiement']:
            paiements = paiements.filter(methode_paiement=form.cleaned_data['methode_paiement'])
        if form.cleaned_data['date_from']:
            paiements = paiements.filter(date_paiement__gte=form.cleaned_data['date_from'])
        if form.cleaned_data['date_to']:
            paiements = paiements.filter(date_paiement__lte=form.cleaned_data['date_to'])
        if form.cleaned_data['statut']:
            paiements = paiements.filter(statut=form.cleaned_data['statut'])
            
    filtered_total = paiements.aggregate(Sum('montant'))['montant__sum'] or 0
            
    if not paiements.exists() and request.GET:
        messages.warning(request, "Aucune transaction trouvée pour ces critères.")
            
    return render(request, 'payments/paiement_list.html', {
        'paiements': paiements, 
        'form': form,
        'filtered_total': filtered_total
    })

@login_required
@user_passes_test(is_admin)
def ajouter_paiement(request):
    if request.method == 'POST':
        form = PaiementForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Paiement ajouté avec succès.')
            return redirect('paiement_list')
    else:
        form = PaiementForm()
    return render(request, 'payments/paiement_form.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def paiement_update(request, pk):
    paiement = get_object_or_404(Paiement, pk=pk)
    if request.method == 'POST':
        form = PaiementForm(request.POST, instance=paiement)
        if form.is_valid():
            form.save()
            messages.success(request, 'Paiement modifié avec succès.')
            return redirect('paiement_list')
    else:
        form = PaiementForm(instance=paiement)
    return render(request, 'payments/paiement_form.html', {'form': form, 'paiement': paiement})

@login_required
@user_passes_test(is_admin)
def paiement_delete(request, pk):
    paiement = get_object_or_404(Paiement, pk=pk)
    if request.method == 'POST':
        paiement.delete()
        messages.success(request, 'Paiement supprimé avec succès.')
        return redirect('paiement_list')
    return render(request, 'payments/paiement_confirm_delete.html', {'paiement': paiement})

# --- CLIENTS CRUD ---

@login_required
@user_passes_test(is_admin)
def client_list(request):
    clients = Client.objects.all()
    return render(request, 'payments/clients/client_list.html', {'clients': clients})

@login_required
@user_passes_test(is_admin)
def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Client ajouté avec succès.')
            return redirect('client_list')
    else:
        form = ClientForm()
    return render(request, 'payments/clients/client_form.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def client_update(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, 'Client modifié avec succès.')
            return redirect('client_list')
    else:
        form = ClientForm(instance=client)
    return render(request, 'payments/clients/client_form.html', {'form': form, 'client': client})

@login_required
@user_passes_test(is_admin)
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        # Also delete the associated User if it exists
        User.objects.filter(email=client.email).delete()
        client.delete()
        messages.success(request, 'Client et compte utilisateur supprimés avec succès.')
        return redirect('client_list')
    return render(request, 'payments/clients/client_confirm_delete.html', {'client': client})

# --- METHODES CRUD ---

@login_required
@user_passes_test(is_admin)
def method_list(request):
    methods = MethodePaiement.objects.all()
    return render(request, 'payments/methods/method_list.html', {'methods': methods})

@login_required
@user_passes_test(is_admin)
def method_create(request):
    if request.method == 'POST':
        form = MethodePaiementForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Méthode ajoutée avec succès.')
            return redirect('method_list')
    else:
        form = MethodePaiementForm()
    return render(request, 'payments/methods/method_form.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def method_update(request, pk):
    method = get_object_or_404(MethodePaiement, pk=pk)
    if request.method == 'POST':
        form = MethodePaiementForm(request.POST, instance=method)
        if form.is_valid():
            form.save()
            messages.success(request, 'Méthode modifiée avec succès.')
            return redirect('method_list')
    else:
        form = MethodePaiementForm(instance=method)
    return render(request, 'payments/methods/method_form.html', {'form': form, 'method': method})

@login_required
@user_passes_test(is_admin)
def method_delete(request, pk):
    method = get_object_or_404(MethodePaiement, pk=pk)
    if request.method == 'POST':
        method.delete()
        messages.success(request, 'Méthode supprimée avec succès.')
        return redirect('method_list')
    return render(request, 'payments/methods/method_confirm_delete.html', {'method': method})

# --- OTHERS ---

@login_required
def client_history(request):
    client = Client.objects.filter(email=request.user.email).first()
    paiements = []
    if client:
        paiements = Paiement.objects.filter(client=client).order_by('-date_paiement')
    return render(request, 'payments/client_history.html', {'paiements': paiements})

@login_required
def payment_summary(request):
    client = Client.objects.filter(email=request.user.email).first()
    paiements = []
    total = 0
    if client:
        paiements = Paiement.objects.filter(client=client).order_by('-date_paiement')
        total = paiements.filter(statut='valide').aggregate(Sum('montant'))['montant__sum'] or 0
    return render(request, 'payments/payment_summary.html', {
        'paiements': paiements,
        'total': total,
        'client': client
    })
