# Generated manually for PESACORE lots / traceability evolution

import uuid
from decimal import Decimal

import django.core.validators
import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


def backfill_lots(apps, schema_editor):
    Pesee = apps.get_model('weighing', 'Pesee')
    Lot = apps.get_model('weighing', 'Lot')
    LotEvent = apps.get_model('weighing', 'LotEvent')
    CodeSequenceConfig = apps.get_model('weighing', 'CodeSequenceConfig')
    CodeSequenceCounter = apps.get_model('weighing', 'CodeSequenceCounter')

    for pesee in Pesee.objects.filter(lot_id__isnull=True).iterator(chunk_size=200):
        tenant_id = pesee.tenant_id
        site_id = pesee.site_id
        if not tenant_id or not site_id:
            continue

        code = (pesee.numero_lot or '').strip()
        lot = None
        if code:
            lot = Lot.objects.filter(tenant_id=tenant_id, code=code).first()

        if lot is None:
            if not code:
                cfg = CodeSequenceConfig.objects.filter(
                    entity_type='LOT', tenant_id=tenant_id, site_id__isnull=True, is_active=True
                ).first()
                if cfg is None:
                    cfg = CodeSequenceConfig.objects.create(
                        entity_type='LOT',
                        tenant_id=tenant_id,
                        prefix='LOT',
                        format_pattern='{PREFIX}-{YYYY}-{SEQ:4}',
                        reset_yearly=True,
                        is_active=True,
                    )
                from django.utils import timezone as dj_tz
                now = dj_tz.localtime(dj_tz.now())
                period_key = now.strftime('%Y') if cfg.reset_yearly else 'GLOBAL'
                counter, _ = CodeSequenceCounter.objects.get_or_create(
                    config=cfg, period_key=period_key, defaults={'last_value': 0}
                )
                counter.last_value += 1
                counter.save(update_fields=['last_value', 'updated_at'])
                code = f"{cfg.prefix}-{now.strftime('%Y')}-{str(counter.last_value).zfill(4)}"

            lot = Lot.objects.create(
                id=uuid.uuid4(),
                code=code,
                tenant_id=tenant_id,
                site_id=site_id,
                produit_id=pesee.produit_id,
                fournisseur_id=pesee.fournisseur_id,
                provenance=getattr(pesee, 'provenance', '') or '',
                statut='OUVERT',
                quantite_initiale_kg=pesee.poids_net or Decimal('0'),
                quantite_disponible_kg=pesee.poids_net or Decimal('0'),
            )
            LotEvent.objects.create(
                lot=lot,
                type_evenement='CREATION',
                message=f'Lot {lot.code} créé (backfill migration)',
                metadata={'pesee_id': pesee.id},
            )

        pesee.lot_id = lot.id
        if not (pesee.numero_lot or '').strip():
            pesee.numero_lot = lot.code
        pesee.save(update_fields=['lot_id', 'numero_lot'])


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('sitesmgmt', '0008_usersiteassignment_usersitesession_and_more'),
        ('weighing', '0068_campagne_sites_m2m'),
    ]

    operations = [
        migrations.CreateModel(
            name='CodeSequenceConfig',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('entity_type', models.CharField(choices=[('LOT', 'Lot'), ('DOSSIER', 'Dossier vente/export'), ('FACTURE', 'Facture'), ('TRANSFERT', 'Transfert')], max_length=20)),
                ('prefix', models.CharField(default='LOT', max_length=20)),
                ('format_pattern', models.CharField(default='{PREFIX}-{YYYY}-{SEQ:4}', help_text='Ex: {PREFIX}-{YYYY}-{SEQ:4}', max_length=100)),
                ('reset_yearly', models.BooleanField(default=True)),
                ('reset_monthly', models.BooleanField(default=False)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('site', models.ForeignKey(blank=True, help_text='Si renseigné, override la config tenant pour ce site', null=True, on_delete=django.db.models.deletion.CASCADE, related_name='code_sequence_configs', to='sitesmgmt.site')),
                ('tenant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='code_sequence_configs', to='sitesmgmt.tenant')),
            ],
            options={
                'verbose_name': 'Configuration de codification',
                'verbose_name_plural': 'Configurations de codification',
            },
        ),
        migrations.CreateModel(
            name='CodeSequenceCounter',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('period_key', models.CharField(help_text='GLOBAL, YYYY ou YYYY-MM', max_length=20)),
                ('last_value', models.PositiveIntegerField(default=0)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('config', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='counters', to='weighing.codesequenceconfig')),
            ],
        ),
        migrations.CreateModel(
            name='Lot',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('code', models.CharField(db_index=True, max_length=64, verbose_name='Code lot')),
                ('provenance', models.CharField(blank=True, max_length=200)),
                ('statut', models.CharField(choices=[('BROUILLON', 'Brouillon'), ('OUVERT', 'Ouvert'), ('EN_PARCOURS', 'En parcours'), ('ELIGIBLE_MAGASIN', 'Éligible magasin'), ('EN_STOCK', 'En stock'), ('RESERVE', 'Réservé'), ('CLOTURE', 'Clôturé'), ('ANNULE', 'Annulé')], db_index=True, default='OUVERT', max_length=30)),
                ('quantite_initiale_kg', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=14, validators=[django.core.validators.MinValueValidator(Decimal('0'))])),
                ('quantite_disponible_kg', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=14, validators=[django.core.validators.MinValueValidator(Decimal('0'))])),
                ('notes', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='lots_crees', to=settings.AUTH_USER_MODEL)),
                ('fournisseur', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='lots', to='weighing.fournisseur')),
                ('produit', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='lots', to='weighing.produit')),
                ('site', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lots', to='sitesmgmt.site')),
                ('tenant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lots', to='sitesmgmt.tenant')),
            ],
            options={
                'verbose_name': 'Lot',
                'verbose_name_plural': 'Lots',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='LotEvent',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('type_evenement', models.CharField(choices=[('CREATION', 'Création'), ('STATUT', 'Changement de statut'), ('PESEE', 'Pesée rattachée'), ('ETAPE', 'Étape parcours'), ('STOCK', 'Mouvement stock'), ('TRANSFERT', 'Transfert'), ('VENTE', 'Vente/export'), ('DOCUMENT', 'Document'), ('NOTE', 'Note')], max_length=20)),
                ('message', models.TextField()),
                ('metadata', models.JSONField(blank=True, default=dict)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('auteur', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='lot_events', to=settings.AUTH_USER_MODEL)),
                ('lot', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='events', to='weighing.lot')),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='WeighingPathDefinition',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('code', models.CharField(max_length=50)),
                ('nom', models.CharField(max_length=150)),
                ('description', models.TextField(blank=True)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('site', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='weighing_paths', to='sitesmgmt.site')),
                ('tenant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='weighing_paths', to='sitesmgmt.tenant')),
            ],
        ),
        migrations.CreateModel(
            name='WeighingPathVersion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('version_number', models.PositiveIntegerField(default=1)),
                ('is_published', models.BooleanField(default=False)),
                ('published_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('path', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='versions', to='weighing.weighingpathdefinition')),
            ],
            options={'ordering': ['-version_number']},
        ),
        migrations.CreateModel(
            name='WeighingPathStepDef',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ordre', models.PositiveIntegerField(default=1)),
                ('code', models.CharField(max_length=50)),
                ('nom', models.CharField(max_length=150)),
                ('comportement', models.CharField(choices=[('SUIVI', 'Suivi simple'), ('PESEE', 'Pesée requise'), ('VALIDATION', 'Validation requise'), ('PESEE_VALIDATION', 'Pesée + validation'), ('DOCUMENTS', 'Documents justificatifs')], default='SUIVI', max_length=30)),
                ('obligatoire', models.BooleanField(default=True)),
                ('is_active', models.BooleanField(default=True)),
                ('roles_autorises', models.JSONField(blank=True, default=list, help_text='Liste de noms de rôles autorisés (vide = tous)')),
                ('conditions', models.JSONField(blank=True, default=dict)),
                ('version', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='steps', to='weighing.weighingpathversion')),
            ],
            options={'ordering': ['ordre']},
        ),
        migrations.CreateModel(
            name='LotPathRun',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('statut', models.CharField(choices=[('EN_COURS', 'En cours'), ('BLOQUE', 'Bloqué'), ('TERMINE', 'Terminé'), ('ANNULE', 'Annulé')], default='EN_COURS', max_length=20)),
                ('current_step_ordre', models.PositiveIntegerField(default=1)),
                ('started_at', models.DateTimeField(auto_now_add=True)),
                ('completed_at', models.DateTimeField(blank=True, null=True)),
                ('lot', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='path_runs', to='weighing.lot')),
                ('path_version', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='runs', to='weighing.weighingpathversion')),
                ('started_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='lot_path_runs', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-started_at']},
        ),
        migrations.CreateModel(
            name='LotPathStepRun',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('statut', models.CharField(choices=[('PENDING', 'En attente'), ('IN_PROGRESS', 'En cours'), ('COMPLETED', 'Terminée'), ('REJECTED', 'Rejetée'), ('SKIPPED', 'Ignorée')], default='PENDING', max_length=20)),
                ('started_at', models.DateTimeField(blank=True, null=True)),
                ('completed_at', models.DateTimeField(blank=True, null=True)),
                ('observations', models.TextField(blank=True)),
                ('validation_ok', models.BooleanField(blank=True, null=True)),
                ('validation_at', models.DateTimeField(blank=True, null=True)),
                ('metadata', models.JSONField(blank=True, default=dict)),
                ('operateur', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='lot_step_runs', to=settings.AUTH_USER_MODEL)),
                ('pesee', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='lot_step_runs', to='weighing.pesee')),
                ('run', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='step_runs', to='weighing.lotpathrun')),
                ('step_def', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='executions', to='weighing.weighingpathstepdef')),
                ('validation_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='lot_step_validations', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['step_def__ordre']},
        ),
        migrations.CreateModel(
            name='TraceabilityDocument',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('owner_type', models.CharField(choices=[('LOT', 'Lot'), ('STEP', 'Étape'), ('TRANSFERT', 'Transfert'), ('DOSSIER', 'Dossier'), ('FACTURE', 'Facture')], max_length=20)),
                ('owner_id', models.CharField(db_index=True, max_length=64)),
                ('nom', models.CharField(max_length=255)),
                ('type_document', models.CharField(blank=True, max_length=80)),
                ('fichier', models.FileField(blank=True, upload_to='traceability/%Y/%m/')),
                ('chemin', models.CharField(blank=True, max_length=500)),
                ('version', models.PositiveIntegerField(default=1)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('lot', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='documents', to='weighing.lot')),
                ('step_run', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='documents', to='weighing.lotpathsteprun')),
                ('uploaded_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='traceability_documents', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='StockLotMagasin',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('quantite_disponible_kg', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=14, validators=[django.core.validators.MinValueValidator(Decimal('0'))])),
                ('quantite_reservee_kg', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=14, validators=[django.core.validators.MinValueValidator(Decimal('0'))])),
                ('quantite_en_transit_kg', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=14, validators=[django.core.validators.MinValueValidator(Decimal('0'))])),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('lot', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='stocks_magasin', to='weighing.lot')),
                ('magasin', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='stocks_lot', to='weighing.magasin')),
            ],
            options={
                'verbose_name': 'Stock lot/magasin',
                'verbose_name_plural': 'Stocks lot/magasin',
            },
        ),
        migrations.CreateModel(
            name='MagasinTransfer',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('reference', models.CharField(max_length=64, unique=True)),
                ('statut', models.CharField(choices=[('BROUILLON', 'Brouillon'), ('VALIDE', 'Validé'), ('EXPEDIE', 'Expédié'), ('RECU', 'Reçu'), ('CONFIRME', 'Confirmé'), ('ANNULE', 'Annulé')], default='BROUILLON', max_length=20)),
                ('date_transfert', models.DateField(default=django.utils.timezone.localdate)),
                ('observations', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('expedie_at', models.DateTimeField(blank=True, null=True)),
                ('recu_at', models.DateTimeField(blank=True, null=True)),
                ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='transferts_crees', to=settings.AUTH_USER_MODEL)),
                ('magasin_destination', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='transferts_entree', to='weighing.magasin')),
                ('magasin_source', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='transferts_sortie', to='weighing.magasin')),
                ('responsable', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='transferts_responsable', to=settings.AUTH_USER_MODEL)),
                ('tenant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='magasin_transfers', to='sitesmgmt.tenant')),
            ],
            options={
                'verbose_name': 'Transfert magasin',
                'verbose_name_plural': 'Transferts magasin',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='MagasinTransferLine',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('quantite_kg', models.DecimalField(decimal_places=2, max_digits=14, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                ('lot', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='transfer_lines', to='weighing.lot')),
                ('produit', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='transfer_lines', to='weighing.produit')),
                ('transfer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lignes', to='weighing.magasintransfer')),
            ],
        ),
        migrations.CreateModel(
            name='TariffConfig',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('mode', models.CharField(choices=[('TONNAGE', 'Au tonnage'), ('FORFAIT', 'Forfaitaire')], max_length=20)),
                ('prix_unitaire', models.DecimalField(decimal_places=4, default=Decimal('0'), help_text='Prix / tonne si TONNAGE', max_digits=14)),
                ('montant_forfait', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=14)),
                ('devise', models.CharField(default='XOF', max_length=8)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('produit', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='tariff_configs', to='weighing.produit')),
                ('tenant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='tariff_configs', to='sitesmgmt.tenant')),
            ],
            options={'ordering': ['-updated_at']},
        ),
        migrations.CreateModel(
            name='SalesDossier',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('numero', models.CharField(db_index=True, max_length=64)),
                ('type_operation', models.CharField(choices=[('VENTE', 'Vente'), ('EXPORTATION', 'Exportation')], max_length=20)),
                ('reference_contrat', models.CharField(blank=True, max_length=120)),
                ('devise', models.CharField(default='XOF', max_length=8)),
                ('mode_tarification', models.CharField(choices=[('TONNAGE', 'Au tonnage'), ('FORFAIT', 'Forfaitaire')], default='TONNAGE', max_length=20)),
                ('statut', models.CharField(choices=[('BROUILLON', 'Brouillon'), ('EN_ATTENTE', 'En attente de validation'), ('VALIDE', 'Validé'), ('EN_COURS', "En cours d'exécution"), ('PARTIEL', 'Partiellement exécuté'), ('CONFIRME', 'Confirmé'), ('ANNULE', 'Annulé')], default='BROUILLON', max_length=20)),
                ('date_ouverture', models.DateField(default=django.utils.timezone.localdate)),
                ('observations', models.TextField(blank=True)),
                ('montant_total', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=16)),
                ('montant_taxes', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=16)),
                ('montant_net', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=16)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('confirmed_at', models.DateTimeField(blank=True, null=True)),
                ('client', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='sales_dossiers', to='weighing.client')),
                ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='sales_dossiers_crees', to=settings.AUTH_USER_MODEL)),
                ('produit', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='sales_dossiers', to='weighing.produit')),
                ('responsable', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='sales_dossiers_responsable', to=settings.AUTH_USER_MODEL)),
                ('site', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sales_dossiers', to='sitesmgmt.site')),
                ('tenant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sales_dossiers', to='sitesmgmt.tenant')),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='SalesDossierLine',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('quantite_kg', models.DecimalField(decimal_places=2, max_digits=14, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                ('prix_unitaire', models.DecimalField(decimal_places=4, default=Decimal('0'), max_digits=14)),
                ('montant_ligne', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=16)),
                ('mode_tarification_applique', models.CharField(choices=[('TONNAGE', 'Au tonnage'), ('FORFAIT', 'Forfaitaire')], default='TONNAGE', max_length=20)),
                ('tariff_snapshot', models.JSONField(blank=True, default=dict)),
                ('dossier', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lignes', to='weighing.salesdossier')),
                ('lot', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='sales_lines', to='weighing.lot')),
                ('magasin', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='sales_lines', to='weighing.magasin')),
            ],
        ),
        migrations.CreateModel(
            name='SalesPathStepRun',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(max_length=50)),
                ('nom', models.CharField(max_length=150)),
                ('ordre', models.PositiveIntegerField(default=1)),
                ('statut', models.CharField(choices=[('PENDING', 'En attente'), ('IN_PROGRESS', 'En cours'), ('COMPLETED', 'Terminée'), ('REJECTED', 'Rejetée'), ('SKIPPED', 'Ignorée')], default='PENDING', max_length=20)),
                ('date_prevue', models.DateField(blank=True, null=True)),
                ('date_realisation', models.DateField(blank=True, null=True)),
                ('commentaires', models.TextField(blank=True)),
                ('dossier', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='etapes', to='weighing.salesdossier')),
                ('responsable', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='sales_steps', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['ordre']},
        ),
        migrations.CreateModel(
            name='Invoice',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('numero', models.CharField(db_index=True, max_length=64)),
                ('date_facture', models.DateField(default=django.utils.timezone.localdate)),
                ('montant_ht', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=16)),
                ('montant_taxes', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=16)),
                ('montant_ttc', models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=16)),
                ('devise', models.CharField(default='XOF', max_length=8)),
                ('conditions', models.TextField(blank=True)),
                ('snapshot', models.JSONField(blank=True, default=dict)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='invoices_creees', to=settings.AUTH_USER_MODEL)),
                ('dossier', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='factures', to='weighing.salesdossier')),
                ('tenant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='invoices', to='sitesmgmt.tenant')),
            ],
            options={'ordering': ['-created_at']},
        ),
        # Pesee.lot + MouvementStock changes
        migrations.AddField(
            model_name='pesee',
            name='lot',
            field=models.ForeignKey(blank=True, help_text='Lot de traçabilité rattaché', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='pesees', to='weighing.lot', verbose_name='Lot'),
        ),
        migrations.AlterField(
            model_name='pesee',
            name='numero_lot',
            field=models.CharField(blank=True, help_text='Numero de lot du produit (legacy texte libre)', max_length=50, verbose_name='Numero de lot'),
        ),
        migrations.AddField(
            model_name='mouvementstock',
            name='lot',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='mouvements_stock', to='weighing.lot', verbose_name='Lot'),
        ),
        migrations.AddField(
            model_name='mouvementstock',
            name='type_mouvement',
            field=models.CharField(blank=True, default='PESEE', help_text='PESEE, MISE_EN_MAGASIN, TRANSFERT, VENTE, AJUSTEMENT…', max_length=30, verbose_name='Type de mouvement'),
        ),
        migrations.AlterField(
            model_name='mouvementstock',
            name='pesee',
            field=models.ForeignKey(blank=True, help_text='Pesée associée au mouvement (optionnelle hors pesée)', null=True, on_delete=django.db.models.deletion.CASCADE, related_name='mouvements_stock', to='weighing.pesee', verbose_name='Pesée'),
        ),
        # Constraints / indexes
        migrations.AddConstraint(
            model_name='codesequenceconfig',
            constraint=models.UniqueConstraint(fields=('entity_type', 'tenant', 'site'), name='uniq_code_seq_entity_tenant_site'),
        ),
        migrations.AlterUniqueTogether(
            name='codesequencecounter',
            unique_together={('config', 'period_key')},
        ),
        migrations.AddIndex(
            model_name='codesequencecounter',
            index=models.Index(fields=['config', 'period_key'], name='weighing_co_config__idx'),
        ),
        migrations.AddConstraint(
            model_name='lot',
            constraint=models.UniqueConstraint(fields=('tenant', 'code'), name='uniq_lot_code_per_tenant'),
        ),
        migrations.AddIndex(
            model_name='lot',
            index=models.Index(fields=['tenant', 'site', 'statut'], name='weighing_lo_tenant__idx'),
        ),
        migrations.AddIndex(
            model_name='lot',
            index=models.Index(fields=['produit'], name='weighing_lo_produit_idx'),
        ),
        migrations.AddConstraint(
            model_name='weighingpathdefinition',
            constraint=models.UniqueConstraint(fields=('tenant', 'code'), name='uniq_path_code_per_tenant'),
        ),
        migrations.AlterUniqueTogether(
            name='weighingpathversion',
            unique_together={('path', 'version_number')},
        ),
        migrations.AlterUniqueTogether(
            name='weighingpathstepdef',
            unique_together={('version', 'code')},
        ),
        migrations.AlterUniqueTogether(
            name='lotpathsteprun',
            unique_together={('run', 'step_def')},
        ),
        migrations.AddIndex(
            model_name='traceabilitydocument',
            index=models.Index(fields=['owner_type', 'owner_id'], name='weighing_tr_owner_t_idx'),
        ),
        migrations.AlterUniqueTogether(
            name='stocklotmagasin',
            unique_together={('lot', 'magasin')},
        ),
        migrations.AlterUniqueTogether(
            name='magasintransferline',
            unique_together={('transfer', 'lot')},
        ),
        migrations.AddConstraint(
            model_name='salesdossier',
            constraint=models.UniqueConstraint(fields=('tenant', 'numero'), name='uniq_sales_dossier_numero_tenant'),
        ),
        migrations.AlterUniqueTogether(
            name='salesdossierline',
            unique_together={('dossier', 'lot', 'magasin')},
        ),
        migrations.AlterUniqueTogether(
            name='salespathsteprun',
            unique_together={('dossier', 'code')},
        ),
        migrations.AddConstraint(
            model_name='invoice',
            constraint=models.UniqueConstraint(fields=('tenant', 'numero'), name='uniq_invoice_numero_tenant'),
        ),
        migrations.RunPython(backfill_lots, noop_reverse),
    ]
