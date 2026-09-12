#!/usr/bin/env python3
"""
Script pour nettoyer les caractères accentués dans l'app accounts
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
        
        # Remplacer les accents dans les chaînes de caractères françaises
        french_strings = [
            'Informations personnelles',
            'Permissions',
            'Dates importantes',
            'Informations de l\'appareil',
            'Localisation',
            'Appareil',
            'Expirée',
            'Ordinateur de bureau',
            'Appareil mobile',
            'Tablette',
            'Appareil inconnu',
            'À l\'instant',
            'Il y a',
            'jour',
            'jours',
            'heure',
            'heures',
            'minute',
            'minutes',
            'Session terminée avec succès',
            'session(s) terminée(s) avec succès',
            'Activité mise à jour',
            'Session actuelle non trouvée',
            'session(s) expirée(s) nettoyée(s)',
            'Vous ne pouvez pas terminer votre session actuelle',
            'Aucune session active trouvée',
            'Erreur lors de la recherche de session',
            'Session non trouvée',
            'Méthode non autorisée'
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
    print("🧹 Nettoyage des caractères accentués dans l'app accounts...")
    
    accounts_dir = Path("src/accounts")
    
    if not accounts_dir.exists():
        print("❌ Répertoire src/accounts non trouvé!")
        return
    
    # Fichiers à traiter
    files_to_process = [
        "models.py",
        "admin.py", 
        "serializers.py",
        "views.py",
        "permissions.py",
        "urls.py"
    ]
    
    # Traiter les fichiers Python
    for filename in files_to_process:
        file_path = accounts_dir / filename
        if file_path.exists():
            clean_file(file_path)
    
    # Traiter les migrations
    migrations_dir = accounts_dir / "migrations"
    if migrations_dir.exists():
        print(f"\nTraitement des migrations dans {migrations_dir}...")
        for migration_file in migrations_dir.glob("*.py"):
            if migration_file.name != "__init__.py":
                clean_file(migration_file)
    
    print("\n✅ Nettoyage terminé!")

if __name__ == "__main__":
    main()
