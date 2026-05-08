from django.contrib import admin
from django.db.models import Sum
from .models import MethodePaiement, Paiement, Client

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'email', 'telephone')
    search_fields = ('nom', 'prenom', 'email')

@admin.register(MethodePaiement)
class MethodePaiementAdmin(admin.ModelAdmin):
    list_display = ('libelle', 'frais_associes')

@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ('client', 'montant', 'date_paiement', 'methode_paiement', 'statut')
    list_filter = ('statut', 'methode_paiement', 'date_paiement')
    search_fields = ('client__nom', 'client__prenom', 'client__email')
    date_hierarchy = 'date_paiement'

    # Admin customization to show totals
    change_list_template = 'admin/payments/paiement/change_list.html'

    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(request, extra_context=extra_context)
        try:
            qs = response.context_data['cl'].queryset
        except (AttributeError, KeyError):
            return response
        
        metrics = {
            'total': qs.aggregate(Sum('montant'))['montant__sum'] or 0.00,
            'total_valide': qs.filter(statut='valide').aggregate(Sum('montant'))['montant__sum'] or 0.00,
            'total_attente': qs.filter(statut='attente').aggregate(Sum('montant'))['montant__sum'] or 0.00,
        }
        response.context_data['summary'] = metrics
        return response
