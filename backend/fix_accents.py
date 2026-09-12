#!/usr/bin/env python3
"""
Script pour remplacer tous les caractères accentués dans les fichiers du backend
"""

import os
import re

def replace_in_file(file_path, replacements):
    """Remplacer les caractères dans un fichier."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        for old, new in replacements.items():
            content = content.replace(old, new)
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Modifié: {file_path}")
        else:
            print(f"⏭️  Aucun changement: {file_path}")
            
    except Exception as e:
        print(f"❌ Erreur avec {file_path}: {e}")

def main():
    """Fonction principale."""
    print("🔧 Remplacement des caractères accentués dans le backend...")
    
    # Définir les remplacements
    replacements = {
        'Pesée': 'Pesee',
        'StatutPesée': 'StatutPesee',
        'pesées': 'pesees',
        'pesée': 'pesee',
        'Pesées': 'Pesees',
        'Pesée': 'Pesee',
        'historique_pesées': 'historique_pesees',
        'en_attente_tare': 'en-attente-tare',
        'nouvelle_pesée': 'nouvelle-pesee',
        'marquer_complétée': 'marquer-completee',
        'ajouter_observation': 'ajouter-observation',
        'refuser_pesée': 'refuser',
        'en_attente_tare': 'en-attente-tare',
        'statistiques': 'statistiques'
    }
    
    # Fichiers à traiter
    files_to_process = [
        'src/weighing/models.py',
        'src/weighing/serializers.py',
        'src/weighing/views.py',
        'src/weighing/urls.py',
        'src/weighing/admin.py',
        'src/weighing/apps.py'
    ]
    
    for file_path in files_to_process:
        if os.path.exists(file_path):
            replace_in_file(file_path, replacements)
        else:
            print(f"⚠️  Fichier non trouvé: {file_path}")
    
    print("\n🎉 Remplacement terminé!")

if __name__ == "__main__":
    main()
