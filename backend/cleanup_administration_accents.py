#!/usr/bin/env python3
"""
Script pour nettoyer les caractères accentués dans l'app administration
"""

import os
import re
from pathlib import Path

def remove_accents(text):
    """Remplace les caractères accentués par leurs équivalents sans accents"""
    replacements = {
        'à': 'a', 'á': 'a', 'â': 'a', 'ã': 'a', 'ä': 'a', 'å': 'a', 'æ': 'ae',
        'ç': 'c',
        'è': 'e', 'é': 'e', 'ê': 'e', 'ë': 'e',
        'ì': 'i', 'í': 'i', 'î': 'i', 'ï': 'i',
        'ñ': 'n',
        'ò': 'o', 'ó': 'o', 'ô': 'o', 'õ': 'o', 'ö': 'o', 'ø': 'o',
        'ù': 'u', 'ú': 'u', 'û': 'u', 'ü': 'u',
        'ý': 'y', 'ÿ': 'y',
        'À': 'A', 'Á': 'A', 'Â': 'A', 'Ã': 'A', 'Ä': 'A', 'Å': 'A', 'Æ': 'AE',
        'Ç': 'C',
        'È': 'E', 'É': 'E', 'Ê': 'E', 'Ë': 'E',
        'Ì': 'I', 'Í': 'I', 'Î': 'I', 'Ï': 'I',
        'Ñ': 'N',
        'Ò': 'O', 'Ó': 'O', 'Ô': 'O', 'Õ': 'O', 'Ö': 'O', 'Ø': 'O',
        'Ù': 'U', 'Ú': 'U', 'Û': 'U', 'Ü': 'U',
        'Ý': 'Y', 'Ÿ': 'Y'
    }
    
    for accent, replacement in replacements.items():
        text = text.replace(accent, replacement)
    return text

def clean_file(file_path):
    """Nettoie un fichier en remplaçant les accents"""
    print(f"Traitement de {file_path}...")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Remplacer les accents dans les verbose_name
        content = re.sub(
            r'verbose_name="([^"]*)"',
            lambda m: f'verbose_name="{remove_accents(m.group(1))}"',
            content
        )
        
        # Remplacer les accents dans les help_text
        content = re.sub(
            r'help_text="([^"]*)"',
            lambda m: f'help_text="{remove_accents(m.group(1))}"',
            content
        )
        
        # Remplacer les accents dans les choices
        content = re.sub(
            r'choices=\[([^\]]*)\]',
            lambda m: f'choices=[{remove_accents(m.group(1))}]',
            content
        )
        
        # Remplacer les accents dans les messages d'erreur
        content = re.sub(
            r'error_messages=\{[^}]*\}',
            lambda m: remove_accents(m.group(0)),
            content
        )
        
        # Remplacer les accents dans les chaînes de caractères françaises spécifiques à administration
        french_strings = [
            # Messages d'erreur et de validation
            "L'utilisateur a déjà accès à ce site avec ce rôle",
            "Les dates de début et de fin sont requises pour une session temporaire",
            "La date de fin doit être postérieure à la date de début",
            "Données invalides",
            "L'utilisateur a déjà accès à ce site avec ce rôle",
            "Assignation créée avec succès",
            "Assignation mise à jour avec succès",
            "Assignation supprimée avec succès",
            "Assignation activée avec succès",
            "Assignation désactivée avec succès",
            "Site défini comme site par défaut",
            "Site par défaut supprimé",
            "Session créée avec succès",
            "Session mise à jour avec succès",
            "Session supprimée avec succès",
            "Session activée avec succès",
            "Session désactivée avec succès",
            "Permission mise à jour avec succès",
            "Email de bienvenue envoyé avec succès",
            "Erreur lors de l'envoi de l'email de bienvenue",
            "Mot de passe réinitialisé avec succès",
            "Erreur lors de la réinitialisation du mot de passe",
            "Utilisateur non trouvé",
            "Site non trouvé",
            "Rôle non trouvé",
            "Assignation non trouvée",
            "Session non trouvée",
            "Email de bienvenue non trouvé",
            "Accès refusé",
            "Permission insuffisante",
            "Données manquantes",
            "Format de données invalide",
            "Erreur de validation",
            "Erreur interne du serveur",
            "Opération réussie",
            "Opération échouée",
            "Créé avec succès",
            "Mis à jour avec succès",
            "Supprimé avec succès",
            "Activé avec succès",
            "Désactivé avec succès",
            "Assignation de site",
            "Suppression d'assignation",
            "Modification de rôle",
            "Modification de session",
            "Blocage d'utilisateur",
            "Déblocage d'utilisateur",
            "Session permanente",
            "Session temporaire",
            "En attente",
            "Envoyé",
            "Échec",
            "Bienvenue sur Pesacore",
            "Sujet de l'email de bienvenue",
            "Nom du template d'email à utiliser",
            "Données contextuelles pour le template",
            "Statut de l'envoi",
            "Date et heure d'envoi",
            "Message d'erreur en cas d'échec",
            "Nombre de tentatives d'envoi",
            "Utilisateur destinataire",
            "Utilisateur qui a créé l'email de bienvenue",
            "Email de bienvenue pour",
            "Type de session (permanent ou temporaire)",
            "Nombre maximum de sessions simultanées",
            "Timeout de la session en minutes (0 = permanent)",
            "Heure de début d'accès",
            "Heure de fin d'accès",
            "Permission de lecture (surcharge du rôle)",
            "Permission d'écriture (surcharge du rôle, null = utiliser le rôle)",
            "Permission de suppression (surcharge du rôle, null = utiliser le rôle)",
            "Permission d'administration (surcharge du rôle, null = utiliser le rôle)",
            "Nombre maximum d'appareils autorisés",
            "Autoriser les sessions simultanées",
            "Liste des IPs autorisées (vide = toutes autorisées)",
            "Session active ou non",
            "Utilisateur de la session",
            "Site de la session",
            "Utilisateur qui a créé la session",
            "Sessions simultanées max",
            "Timeout session (minutes)",
            "Heure de début",
            "Heure de fin",
            "Lecture",
            "Écriture",
            "Suppression",
            "Administration",
            "Limite d'appareils",
            "Sessions simultanées",
            "IPs autorisées",
            "Actif",
            "Créé par",
            "Créé le",
            "Mis à jour le",
            "Type de session",
            "Sujet",
            "Template",
            "Données de contexte",
            "Statut",
            "Envoyé le",
            "Message d'erreur",
            "Nombre de tentatives",
            "Utilisateur",
            "Site",
            "Session utilisateur",
            "Sessions utilisateur",
            "Email de bienvenue",
            "Emails de bienvenue",
            "Assignation utilisateur-site",
            "Assignations utilisateur-site",
            "Session utilisateur-site",
            "Sessions utilisateur-site",
            "Log d'audit",
            "Logs d'audit",
            "Indique si c'est le site par défaut pour l'utilisateur",
            "Vérifier si une session temporaire est expirée",
            "Validation des données",
            "La date de début ne peut pas être dans le passé",
            "Gérer la logique de site par défaut",
            "Si ce site est défini comme site par défaut, désactiver les autres sites par défaut pour cet utilisateur",
            "Désactiver tous les autres sites par défaut pour cet utilisateur",
            "Vérifier si la session est expirée",
            "Obtient la permission effective en combinant rôle et session",
            "Si la permission de session est définie, l'utiliser",
            "Sinon, utiliser la permission du rôle",
            "Ici on pourrait implémenter la logique pour récupérer les permissions du rôle",
            "Pour l'instant, retourner une valeur par défaut",
            "Vérifie si l'heure actuelle est dans la plage autorisée",
            "Vérifie si une nouvelle session peut être démarrée",
            "Vérifier la limite de sessions simultanées",
            "Marque l'email comme envoyé",
            "Marque l'email comme échoué",
            "Vérifie si l'email peut être réessayé",
            "Modèle pour les assignations utilisateur-site-rôle",
            "Modèle pour les sessions utilisateur sur un site",
            "Modèle pour les logs d'audit des assignations",
            "Modèle pour la gestion des sessions utilisateur par site",
            "Modèle pour la gestion des emails de bienvenue"
        ]
        
        for french_string in french_strings:
            content = content.replace(french_string, remove_accents(french_string))
        
        # Remplacer les accents dans les commentaires français
        content = re.sub(
            r'# ([^\n]*)',
            lambda m: f'# {remove_accents(m.group(1))}',
            content
        )
        
        # Remplacer les accents dans les docstrings
        content = re.sub(
            r'"""[^"]*"""',
            lambda m: remove_accents(m.group(0)),
            content
        )
        
        # Remplacer les accents dans les chaînes simples
        content = re.sub(
            r"'([^']*)'",
            lambda m: f"'{remove_accents(m.group(1))}'",
            content
        )
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  ✓ Fichier modifié: {file_path}")
        else:
            print(f"  - Aucune modification nécessaire: {file_path}")
            
    except Exception as e:
        print(f"  ✗ Erreur lors du traitement de {file_path}: {e}")

def main():
    """Fonction principale"""
    print("🧹 Nettoyage des caractères accentués dans l'app administration...")
    
    administration_dir = Path("src/administration")
    
    if not administration_dir.exists():
        print("❌ Répertoire src/administration non trouvé!")
        return
    
    # Fichiers à traiter
    files_to_process = [
        "models.py",
        "admin.py", 
        "serializers.py",
        "views.py",
        "urls.py"
    ]
    
    # Traiter les fichiers Python
    for filename in files_to_process:
        file_path = administration_dir / filename
        if file_path.exists():
            clean_file(file_path)
    
    # Traiter les migrations
    migrations_dir = administration_dir / "migrations"
    if migrations_dir.exists():
        print(f"\nTraitement des migrations dans {migrations_dir}...")
        for migration_file in migrations_dir.glob("*.py"):
            if migration_file.name != "__init__.py":
                clean_file(migration_file)
    
    print("\n✅ Nettoyage terminé!")

if __name__ == "__main__":
    main()
