"""
URLs for weighing app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from . import campagne_views
from . import traceability_views
from .statistics_views import StatisticsViewSet
from .stock_views import StockViewSet, MouvementStockViewSet, PeseeCompleteViewSet, StockReportsViewSet
from .permission_urls import urlpatterns as permission_urls
from .permission_management_urls import urlpatterns as permission_management_urls

# Router pour les ViewSets
router = DefaultRouter()
router.register(r'camions', views.CamionViewSet)
router.register(r'chauffeurs', views.ChauffeurViewSet)
router.register(r'produits', views.ProduitViewSet)
router.register(r'conditionnements', views.ConditionnementViewSet)
router.register(r'fournisseurs', views.FournisseurViewSet)

# Creer un alias pour eviter les problemes d'encodage avec les accents
PeseeViewSet = views.PeseeViewSet
router.register(r'pesees', PeseeViewSet)
router.register(r'tickets', views.TicketViewSet)
router.register(r'weighing-tickets', views.WeighingTicketViewSet)
router.register(r'remorques', views.RemorqueViewSet)
router.register(r'clients', views.ClientViewSet)
router.register(r'exportateurs', views.ExportateurViewSet)
router.register(r'transporteurs', views.TransporteurViewSet)
router.register(r'fiches', views.FicheViewSet)
router.register(r'magasins', views.MagasinViewSet)
router.register(r'convoyeurs', views.ConvoyeurViewSet)
router.register(r'analyses-qualite', views.AnalyseQualiteViewSet)
router.register(r'emails', views.EmailViewSet)
router.register(r'refoulements', views.RefoulementViewSet)
router.register(r'statistics', StatisticsViewSet, basename='statistics')
router.register(r'stocks', StockViewSet)
router.register(r'mouvements-stock', MouvementStockViewSet)
router.register(r'pesees-completes', PeseeCompleteViewSet, basename='pesee-complete')
router.register(r'stock-reports', StockReportsViewSet, basename='stock-reports')
router.register(r'autocomplete-values', views.AutocompleteValueViewSet, basename='autocomplete-value')
router.register(r'campagnes', campagne_views.CampagneViewSet, basename='campagne')
router.register(r'lots', traceability_views.LotViewSet, basename='lot')
router.register(r'weighing-paths', traceability_views.WeighingPathViewSet, basename='weighing-path')
router.register(r'lot-path-runs', traceability_views.LotPathRunViewSet, basename='lot-path-run')
router.register(r'stocks-lot', traceability_views.StockLotMagasinViewSet, basename='stock-lot')
router.register(r'transferts-magasin', traceability_views.MagasinTransferViewSet, basename='transfert-magasin')
router.register(r'dossiers-vente', traceability_views.SalesDossierViewSet, basename='dossier-vente')
router.register(r'tarifs', traceability_views.TariffConfigViewSet, basename='tarif')
router.register(r'code-sequences', traceability_views.CodeSequenceConfigViewSet, basename='code-sequence')
router.register(r'traceability-documents', traceability_views.TraceabilityDocumentViewSet, basename='traceability-document')
router.register(r'factures', traceability_views.InvoiceViewSet, basename='facture')
router.register(r'traceability-dashboard', traceability_views.TraceabilityDashboardViewSet, basename='traceability-dashboard')

app_name = 'weighing'

urlpatterns = [
    # Inclure les URLs du router
    path('api/', include(router.urls)),
    
    # Les URLs specifiques pour les pesees sont maintenant gerees automatiquement par le router
    
    path('api/camions/<int:pk>/calculer-tare-moyenne/', 
         views.CamionViewSet.as_view({'post': 'calculer_tare_moyenne'}), 
         name='camion-calculer-tare-moyenne'),
    
    path('api/camions/<int:pk>/historique-pesees/', 
         views.CamionViewSet.as_view({'get': 'historique_pesees'}), 
         name='camion-historique-pesees'),
    
    path('api/chauffeurs/<int:pk>/historique-livraisons/', 
         views.ChauffeurViewSet.as_view({'get': 'historique_livraisons'}), 
         name='chauffeur-historique-livraisons'),
    
    path('api/produits/types-disponibles/', 
         views.ProduitViewSet.as_view({'get': 'types_disponibles'}), 
         name='produits-types-disponibles'),
    

    
    path('api/tickets/<int:pk>/imprimer/', 
         views.TicketViewSet.as_view({'post': 'imprimer'}), 
         name='ticket-imprimer'),
    
    path('api/tickets/<int:pk>/exporter-pdf/', 
         views.TicketViewSet.as_view({'post': 'exporter_pdf'}), 
         name='ticket-exporter-pdf'),
    
    path('api/tickets/<int:pk>/envoyer-email/', 
         views.TicketViewSet.as_view({'post': 'envoyer_email'}), 
         name='ticket-envoyer-email'),
    
    # URLs pour les actions des tickets de pesee existants
    path('api/weighing-tickets/<int:pk>/complete/', 
         views.WeighingTicketViewSet.as_view({'post': 'complete_weighing'}), 
         name='weighing-ticket-complete'),
    
    path('api/weighing-tickets/<int:pk>/reject/', 
         views.WeighingTicketViewSet.as_view({'post': 'reject_weighing'}), 
         name='weighing-ticket-reject'),
    
    path('api/weighing-tickets/pending-tare/', 
         views.WeighingTicketViewSet.as_view({'get': 'pending_tare'}), 
         name='weighing-ticket-pending-tare'),
    
    # URLs pour les nouvelles fonctionnalites
    path('api/remorques/<int:pk>/calculer-volume/', 
         views.RemorqueViewSet.as_view({'get': 'calculer_volume'}), 
         name='remorque-calculer-volume'),
    
    path('api/fiches/<int:pk>/telecharger/', 
         views.FicheViewSet.as_view({'get': 'telecharger'}), 
         name='fiche-telecharger'),
    
    path('api/fiches/upload/', 
         views.FicheViewSet.as_view({'post': 'create'}), 
         name='fiche-upload'),
]

# Nouvelles URLs pour le workflow de pesee
urlpatterns += [
    # Workflow de pesee
    path('workflows/', include([
        path('', views.WeighingWorkflowViewSet.as_view({
            'get': 'list',
            'post': 'create'
        }), name='weighing-workflow-list'),
        path('<uuid:pk>/', views.WeighingWorkflowViewSet.as_view({
            'get': 'retrieve',
            'put': 'update',
            'patch': 'partial_update',
            'delete': 'destroy'
        }), name='weighing-workflow-detail'),
        path('<uuid:pk>/save-gross-weight/', views.WeighingWorkflowViewSet.as_view({
            'post': 'save_gross_weight'
        }), name='weighing-workflow-save-gross-weight'),
        path('<uuid:pk>/save-quality-analysis/', views.WeighingWorkflowViewSet.as_view({
            'post': 'save_quality_analysis'
        }), name='weighing-workflow-save-quality-analysis'),
        path('<uuid:pk>/save-tare-weight/', views.WeighingWorkflowViewSet.as_view({
            'post': 'save_tare_weight'
        }), name='weighing-workflow-save-tare-weight'),
        path('<uuid:pk>/complete/', views.WeighingWorkflowViewSet.as_view({
            'post': 'complete_workflow'
        }), name='weighing-workflow-complete'),
        path('<uuid:pk>/archive/', views.WeighingWorkflowViewSet.as_view({
            'post': 'archive_workflow'
        }), name='weighing-workflow-archive'),
        path('<uuid:pk>/steps/', views.WeighingWorkflowViewSet.as_view({
            'get': 'workflow_steps'
        }), name='weighing-workflow-steps'),
        path('<uuid:pk>/go-to-step/', views.WeighingWorkflowViewSet.as_view({
            'post': 'go_to_step'
        }), name='weighing-workflow-go-to-step'),
        path('pending/', views.WeighingWorkflowViewSet.as_view({
            'get': 'pending_weighings'
        }), name='weighing-workflow-pending'),
        path('completed/', views.WeighingWorkflowViewSet.as_view({
            'get': 'completed_weighings'
        }), name='weighing-workflow-completed'),
    ])),
    
    # Analyses qualite
    path('analyses/', include([
        path('', views.WeighingAnalysisViewSet.as_view({
            'get': 'list',
            'post': 'create'
        }), name='weighing-analysis-list'),
        path('<uuid:pk>/', views.WeighingAnalysisViewSet.as_view({
            'get': 'retrieve',
            'put': 'update',
            'patch': 'partial_update',
            'delete': 'destroy'
        }), name='weighing-analysis-detail'),
    ])),
    
    # Etapes de pesee
    path('steps/', include([
        path('', views.WeighingStepViewSet.as_view({
            'get': 'list',
            'post': 'create'
        }), name='weighing-step-list'),
        path('<uuid:pk>/', views.WeighingStepViewSet.as_view({
            'get': 'retrieve',
            'put': 'update',
            'patch': 'partial_update',
            'delete': 'destroy'
        }), name='weighing-step-detail'),
    ])),
    
    # APIs specifiques
    path('api/', include([
        path('workflows/<uuid:workflow_id>/save-gross-weight/', views.save_gross_weight_api, name='api-save-gross-weight'),
        path('workflows/<uuid:workflow_id>/save-quality-analysis/', views.save_quality_analysis_api, name='api-save-quality-analysis'),
        path('workflows/<uuid:workflow_id>/save-tare-weight/', views.save_tare_weight_api, name='api-save-tare-weight'),
        path('workflows/<uuid:workflow_id>/archive/', views.archive_workflow_api, name='api-archive-workflow'),
        path('pending-weighings/', views.get_pending_weighings_api, name='api-pending-weighings'),
    ])),
    
    # URLs pour la gestion des permissions (redirigées vers accounts)
    path('permissions/', include('accounts.permission_urls')),
]
