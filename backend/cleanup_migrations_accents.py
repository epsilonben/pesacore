#!/usr/bin/env python3
"""
Script pour nettoyer les accents dans les migrations Django
Remplace tous les noms de modèles et champs contenant des accents
"""

import os
import re
from pathlib import Path

# Mapping des remplacements d'accents
ACCENT_REPLACEMENTS = {
    # Modèles
    'pesée': 'pesee',
    'Pesée': 'Pesee',
    'PESÉE': 'PESEE',
    
    # Champs avec accents
    'référence': 'reference',
    'référen': 'referen',
    'prénom': 'prenom',
    'téléphone': 'telephone',
    'capacité': 'capacite',
    'modèle': 'modele',
    'propriétaire': 'proprietaire',
    'catégorie': 'categorie',
    'qualité': 'qualite',
    'unité': 'unite',
    'coopérative': 'cooperative',
    'tare_théorique': 'tare_theorique',
    'dernière': 'derniere',
    'déclaré': 'declare',
    'déchiré': 'dechire',
    'reconditionné': 'reconditionne',
    'génération': 'generation',
    'entrée': 'entree',
    'sortie': 'sortie',  # pas d'accent
    'observations': 'observations',  # pas d'accent
    'durée': 'duree',
    'pesée': 'pesee',
    'pesee': 'pesee',  # déjà correct
    
    # Variantes avec majuscules
    'RÉFÉRENCE': 'REFERENCE',
    'PRÉNOM': 'PRENOM',
    'TÉLÉPHONE': 'TELEPHONE',
    'CAPACITÉ': 'CAPACITE',
    'MODÈLE': 'MODELE',
    'PROPRIÉTAIRE': 'PROPRIETAIRE',
    'CATÉGORIE': 'CATEGORIE',
    'QUALITÉ': 'QUALITE',
    'UNITÉ': 'UNITE',
    'COOPÉRATIVE': 'COOPERATIVE',
    'TARE_THÉORIQUE': 'TARE_THEORIQUE',
    'DERNIÈRE': 'DERNIERE',
    'DÉCLARÉ': 'DECLARE',
    'DÉCHIRÉ': 'DECHIRE',
    'RECONDITIONNÉ': 'RECONDITIONNE',
    'GÉNÉRATION': 'GENERATION',
    'ENTRÉE': 'ENTREE',
    'DURÉE': 'DUREE',
    'PESÉE': 'PESEE',
}

def clean_migration_file(file_path):
    """Nettoie un fichier de migration en remplaçant les accents"""
    print(f"Traitement de {file_path}")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Appliquer tous les remplacements
        for old, new in ACCENT_REPLACEMENTS.items():
            content = content.replace(old, new)
        
        # Si le contenu a changé, sauvegarder
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  ✓ Fichier modifié: {file_path}")
            return True
        else:
            print(f"  - Aucun changement nécessaire: {file_path}")
            return False
            
    except Exception as e:
        print(f"  ✗ Erreur lors du traitement de {file_path}: {e}")
        return False

def main():
    """Fonction principale"""
    migrations_dir = Path("src/weighing/migrations")
    
    if not migrations_dir.exists():
        print(f"Erreur: Le répertoire {migrations_dir} n'existe pas")
        return
    
    print("🧹 Nettoyage des accents dans les migrations...")
    print(f"📁 Répertoire: {migrations_dir}")
    print()
    
    modified_files = 0
    total_files = 0
    
    # Traiter tous les fichiers .py dans le répertoire migrations
    for file_path in migrations_dir.glob("*.py"):
        if file_path.name == "__init__.py":
            continue
            
        total_files += 1
        if clean_migration_file(file_path):
            modified_files += 1
    
    print()
    print(f"📊 Résumé:")
    print(f"  - Fichiers traités: {total_files}")
    print(f"  - Fichiers modifiés: {modified_files}")
    print(f"  - Fichiers inchangés: {total_files - modified_files}")
    
    if modified_files > 0:
        print()
        print("⚠️  ATTENTION: Des fichiers ont été modifiés.")
        print("   Vous devrez peut-être:")
        print("   1. Vérifier que les migrations fonctionnent correctement")
        print("   2. Recréer les migrations si nécessaire")
        print("   3. Tester la base de données")

if __name__ == "__main__":
    main()
