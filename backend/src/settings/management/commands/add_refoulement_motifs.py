"""
Commande Django pour ajouter les motifs de refoulement dans PbSettings
"""
from django.core.management.base import BaseCommand
from settings.models import PbSettings
import json


def get_motifs_refoulement():
    """Référentiel validé des motifs de refoulement."""
    return [
            {
                "id": "qualite_humidite",
                "libelle": "Taux d'humidité trop élevé",
                "description": "Le produit présente un taux d'humidité supérieur aux normes acceptables",
                "categorie": "Qualité",
                "criticite": "Haute",
                "code": "QH001"
            },
            {
                "id": "qualite_impuretes",
                "libelle": "Présence d'impuretés excessives",
                "description": "Le produit contient trop d'impuretés (pierres, terre, débris végétaux)",
                "categorie": "Qualité",
                "criticite": "Haute",
                "code": "QI002"
            },
            {
                "id": "qualite_grains_casses",
                "libelle": "Pourcentage de grains cassés trop élevé",
                "description": "Le produit présente un taux de grains cassés supérieur aux normes",
                "categorie": "Qualité",
                "criticite": "Moyenne",
                "code": "QGC003"
            },
            {
                "id": "qualite_grains_germes",
                "libelle": "Présence de grains germés",
                "description": "Le produit contient des grains germés en quantité non acceptable",
                "categorie": "Qualité",
                "criticite": "Haute",
                "code": "QGG004"
            },
            {
                "id": "qualite_couleur_anormale",
                "libelle": "Couleur anormale du produit",
                "description": "Le produit présente une coloration non conforme aux standards",
                "categorie": "Qualité",
                "criticite": "Moyenne",
                "code": "QCA005"
            },
            {
                "id": "qualite_odeur_anormale",
                "libelle": "Odeur anormale ou désagréable",
                "description": "Le produit dégage une odeur suspecte ou désagréable",
                "categorie": "Qualité",
                "criticite": "Haute",
                "code": "QOA006"
            },
            {
                "id": "qualite_insectes",
                "libelle": "Présence d'insectes vivants ou morts",
                "description": "Le produit contient des insectes ou des traces d'infestation",
                "categorie": "Qualité",
                "criticite": "Haute",
                "code": "QIN007"
            },
            {
                "id": "qualite_moisissures",
                "libelle": "Présence de moisissures",
                "description": "Le produit présente des signes de moisissure",
                "categorie": "Qualité",
                "criticite": "Haute",
                "code": "QMO008"
            },
            {
                "id": "emballage_sacs_dechires",
                "libelle": "Sacs déchirés ou endommagés",
                "description": "Les sacs de conditionnement sont déchirés ou endommagés",
                "categorie": "Emballage",
                "criticite": "Moyenne",
                "code": "ESD009"
            },
            {
                "id": "emballage_etiquetage_manquant",
                "libelle": "Étiquetage manquant ou incorrect",
                "description": "Les étiquettes sont manquantes ou contiennent des informations incorrectes",
                "categorie": "Emballage",
                "criticite": "Moyenne",
                "code": "EEM010"
            },
            {
                "id": "emballage_poids_non_conforme",
                "libelle": "Poids des sacs non conforme",
                "description": "Le poids des sacs ne correspond pas aux spécifications",
                "categorie": "Emballage",
                "criticite": "Moyenne",
                "code": "EPN011"
            },
            {
                "id": "documentation_manquante",
                "libelle": "Documentation manquante",
                "description": "Les documents requis (certificats, factures, etc.) sont manquants",
                "categorie": "Documentation",
                "criticite": "Haute",
                "code": "DM012"
            },
            {
                "id": "documentation_incorrecte",
                "libelle": "Documentation incorrecte ou incohérente",
                "description": "Les documents présentent des erreurs ou des incohérences",
                "categorie": "Documentation",
                "criticite": "Haute",
                "code": "DI013"
            },
            {
                "id": "documentation_expiree",
                "libelle": "Documents expirés",
                "description": "Les certificats ou documents ont dépassé leur date de validité",
                "categorie": "Documentation",
                "criticite": "Haute",
                "code": "DE014"
            },
            {
                "id": "transport_vehicule_non_conforme",
                "libelle": "Véhicule de transport non conforme",
                "description": "Le véhicule ne respecte pas les normes de transport alimentaire",
                "categorie": "Transport",
                "criticite": "Haute",
                "code": "TVN015"
            },
            {
                "id": "transport_temperature_inadequate",
                "libelle": "Température de transport inadéquate",
                "description": "Le produit a été transporté à une température inappropriée",
                "categorie": "Transport",
                "criticite": "Haute",
                "code": "TTI016"
            },
            {
                "id": "transport_hygiene_insuffisante",
                "libelle": "Hygiène du véhicule insuffisante",
                "description": "Le véhicule de transport ne respecte pas les normes d'hygiène",
                "categorie": "Transport",
                "criticite": "Haute",
                "code": "THI017"
            },
            {
                "id": "reglementaire_origine_non_tracee",
                "libelle": "Origine non traçable",
                "description": "L'origine du produit ne peut pas être tracée correctement",
                "categorie": "Réglementaire",
                "criticite": "Haute",
                "code": "RON018"
            },
            {
                "id": "reglementaire_normes_non_respectees",
                "libelle": "Normes réglementaires non respectées",
                "description": "Le produit ne respecte pas les normes réglementaires en vigueur",
                "categorie": "Réglementaire",
                "criticite": "Haute",
                "code": "RNR019"
            },
            {
                "id": "reglementaire_autorisation_manquante",
                "libelle": "Autorisation d'importation/exportation manquante",
                "description": "Les autorisations nécessaires pour l'importation/exportation sont manquantes",
                "categorie": "Réglementaire",
                "criticite": "Haute",
                "code": "RAM020"
            },
            {
                "id": "quantite_non_conforme",
                "libelle": "Quantité non conforme à la commande",
                "description": "La quantité livrée ne correspond pas à la commande",
                "categorie": "Quantité",
                "criticite": "Moyenne",
                "code": "QNC021"
            },
            {
                "id": "quantite_manquante",
                "libelle": "Quantité manquante",
                "description": "Une partie de la commande est manquante",
                "categorie": "Quantité",
                "criticite": "Moyenne",
                "code": "QMA022"
            },
            {
                "id": "quantite_excedentaire",
                "libelle": "Quantité excédentaire non autorisée",
                "description": "La quantité livrée dépasse celle autorisée",
                "categorie": "Quantité",
                "criticite": "Faible",
                "code": "QEA023"
            },
            {
                "id": "delai_livraison_depasse",
                "libelle": "Délai de livraison dépassé",
                "description": "La livraison a été effectuée après le délai convenu",
                "categorie": "Délai",
                "criticite": "Moyenne",
                "code": "DLD024"
            },
            {
                "id": "delai_planification_incorrecte",
                "libelle": "Planification de livraison incorrecte",
                "description": "La livraison n'était pas planifiée pour cette date",
                "categorie": "Délai",
                "criticite": "Moyenne",
                "code": "DPI025"
            },
            {
                "id": "securite_contamination_suspecte",
                "libelle": "Contamination suspecte",
                "description": "Suspicion de contamination du produit",
                "categorie": "Sécurité",
                "criticite": "Critique",
                "code": "SCS026"
            },
            {
                "id": "securite_substances_interdites",
                "libelle": "Présence de substances interdites",
                "description": "Le produit contient des substances interdites ou dangereuses",
                "categorie": "Sécurité",
                "criticite": "Critique",
                "code": "SSI027"
            },
            {
                "id": "securite_manipulation_dangereuse",
                "libelle": "Manipulation dangereuse",
                "description": "Le produit a été manipulé de manière dangereuse",
                "categorie": "Sécurité",
                "criticite": "Critique",
                "code": "SMD028"
            },
            {
                "id": "client_fournisseur_non_autorise",
                "libelle": "Client/Fournisseur non autorisé",
                "description": "Le client ou le fournisseur n'est pas autorisé pour ce type de produit",
                "categorie": "Autorisation",
                "criticite": "Haute",
                "code": "CFN029"
            },
            {
                "id": "client_fournisseur_suspendu",
                "libelle": "Client/Fournisseur suspendu",
                "description": "Le client ou le fournisseur est temporairement suspendu",
                "categorie": "Autorisation",
                "criticite": "Haute",
                "code": "CFS030"
            },
            {
                "id": "technique_equipement_defaillant",
                "libelle": "Équipement de pesée défaillant",
                "description": "L'équipement de pesée présente des dysfonctionnements",
                "categorie": "Technique",
                "criticite": "Moyenne",
                "code": "TED031"
            },
            {
                "id": "technique_calibration_incorrecte",
                "libelle": "Calibration incorrecte",
                "description": "L'équipement de pesée n'est pas correctement calibré",
                "categorie": "Technique",
                "criticite": "Moyenne",
                "code": "TCI032"
            },
            {
                "id": "technique_communication_echec",
                "libelle": "Échec de communication avec l'équipement",
                "description": "Impossible de communiquer avec l'équipement de pesée",
                "categorie": "Technique",
                "criticite": "Moyenne",
                "code": "TCE033"
            },
            {
                "id": "autre_raison_non_precisee",
                "libelle": "Autre raison non précisée",
                "description": "Motif de refoulement non spécifié dans les catégories existantes",
                "categorie": "Autre",
                "criticite": "Faible",
                "code": "ARN034"
            },
            {
                "id": "autre_erreur_humaine",
                "libelle": "Erreur humaine",
                "description": "Erreur commise par le personnel lors de la manipulation",
                "categorie": "Autre",
                "criticite": "Moyenne",
                "code": "AEH035"
            },
            {
                "id": "autre_force_majeure",
                "libelle": "Force majeure",
                "description": "Événement de force majeure empêchant la réception normale",
                "categorie": "Autre",
                "criticite": "Faible",
                "code": "AFM036"
            }
    ]


class Command(BaseCommand):
    help = 'Ajoute les motifs de refoulement dans PbSettings'

    def handle(self, *args, **options):
        motifs_refoulement = get_motifs_refoulement()

        # Créer uniquement si absent, sans écraser une personnalisation.
        setting, created = PbSettings.objects.get_or_create(
            setting_name='motif_refoulee',
            defaults={
                'autoload': True,
                'setting_value': json.dumps(motifs_refoulement, ensure_ascii=False, indent=2)
            }
        )

        if not created:
            self.stdout.write('Motifs de refoulement déjà présents: personnalisation conservée.')
            return

        self.stdout.write(
            self.style.SUCCESS(
                f'✅ Motifs de refoulement ajoutés avec succès ! '
                f'{"Créé" if created else "Mis à jour"} {len(motifs_refoulement)} motifs.'
            )
        )

        # Afficher un résumé par catégorie
        categories = {}
        for motif in motifs_refoulement:
            cat = motif['categorie']
            if cat not in categories:
                categories[cat] = 0
            categories[cat] += 1

        self.stdout.write('\n📊 Répartition par catégorie :')
        for cat, count in categories.items():
            self.stdout.write(f'  - {cat}: {count} motifs')

        self.stdout.write('\n🎯 Criticité :')
        criticites = {}
        for motif in motifs_refoulement:
            crit = motif['criticite']
            if crit not in criticites:
                criticites[crit] = 0
            criticites[crit] += 1

        for crit, count in criticites.items():
            color = {
                'Critique': self.style.ERROR,
                'Haute': self.style.WARNING,
                'Moyenne': self.style.NOTICE,
                'Faible': self.style.SUCCESS
            }.get(crit, self.style.SUCCESS)
            self.stdout.write(f'  - {crit}: {count} motifs', color)
