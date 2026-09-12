#!/usr/bin/env python3
"""
Script pour corriger les doublons de relations dans les modèles Django
"""

import os
import re
from pathlib import Path

def fix_duplicate_relations():
    """Corrige les doublons de related_name dans les modèles"""
    
    # Fichier principal à corriger
    models_file = "src/weighing/models.py"
    
    if not os.path.exists(models_file):
        print(f"❌ Fichier {models_file} non trouvé")
        return
    
    print(f"🔧 Correction des doublons de relations dans {models_file}...")
    
    with open(models_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Corrections pour le modèle Pesee
    corrections = [
        # Magasin
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Magasin'\)", 
         "related_name='magasin_pesees',\n        verbose_name=_('Magasin')"),
        
        # Camion  
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Camion'\)",
         "related_name='camion_pesees',\n        verbose_name=_('Camion')"),
        
        # Chauffeur
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Chauffeur'\)",
         "related_name='chauffeur_pesees',\n        verbose_name=_('Chauffeur')"),
        
        # Produit
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Produit'\)",
         "related_name='produit_pesees',\n        verbose_name=_('Produit')"),
        
        # Fournisseur
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Fournisseur'\)",
         "related_name='fournisseur_pesees',\n        verbose_name=_('Fournisseur')"),
        
        # Pont Bascule
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Pont bascule'\)",
         "related_name='pont_bascule_pesees',\n        verbose_name=_('Pont bascule')"),
        
        # Remorque
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Remorque'\)",
         "related_name='remorque_pesees',\n        verbose_name=_('Remorque')"),
        
        # Transporteur
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Transporteur'\)",
         "related_name='transporteur_pesees',\n        verbose_name=_('Transporteur')"),
        
        # Client
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Client'\)",
         "related_name='client_pesees',\n        verbose_name=_('Client')"),
        
        # Exportateur
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Exportateur'\)",
         "related_name='exportateur_pesees',\n        verbose_name=_('Exportateur')"),
        
        # Convoyeur
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Convoyeur'\)",
         "related_name='convoyeur_pesees',\n        verbose_name=_('Convoyeur')"),
        
        # Fiche
        (r"related_name='pesees',\s*\n\s*verbose_name=_\('Fiche'\)",
         "related_name='fiche_pesees',\n        verbose_name=_('Fiche')"),
    ]
    
    for pattern, replacement in corrections:
        content = re.sub(pattern, replacement, content, flags=re.MULTILINE)
    
    # Corriger le nom de table avec accent
    content = re.sub(
        r"db_table = 'weighing_pesée'",
        "db_table = 'weighing_pesee'",
        content
    )
    
    if content != original_content:
        with open(models_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print("✅ Corrections appliquées avec succès")
        
        # Afficher les changements
        print("\n📋 Changements appliqués :")
        print("- Magasin: related_name='magasin_pesees'")
        print("- Camion: related_name='camion_pesees'")
        print("- Chauffeur: related_name='chauffeur_pesees'")
        print("- Produit: related_name='produit_pesees'")
        print("- Fournisseur: related_name='fournisseur_pesees'")
        print("- Pont Bascule: related_name='pont_bascule_pesees'")
        print("- Remorque: related_name='remorque_pesees'")
        print("- Transporteur: related_name='transporteur_pesees'")
        print("- Client: related_name='client_pesees'")
        print("- Exportateur: related_name='exportateur_pesees'")
        print("- Convoyeur: related_name='convoyeur_pesees'")
        print("- Fiche: related_name='fiche_pesees'")
        print("- Table: db_table = 'weighing_pesee' (sans accent)")
    else:
        print("⏭️  Aucun changement nécessaire")

def fix_administration_relations():
    """Corrige les doublons dans l'app administration"""
    
    models_file = "src/administration/models.py"
    
    if not os.path.exists(models_file):
        print(f"❌ Fichier {models_file} non trouvé")
        return
    
    print(f"\n🔧 Correction des doublons dans {models_file}...")
    
    with open(models_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Corrections pour les sessions
    corrections = [
        # UserSiteAssignment sessions
        (r"related_name='sessions'",
         "related_name='assignment_sessions'"),
        
        # UserSession created_by
        (r"related_name='sessions_created'",
         "related_name='user_sessions_created'"),
    ]
    
    for pattern, replacement in corrections:
        content = re.sub(pattern, replacement, content)
    
    if content != original_content:
        with open(models_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print("✅ Corrections appliquées dans administration")
    else:
        print("⏭️  Aucun changement nécessaire dans administration")

def main():
    """Fonction principale"""
    print("🔧 Correction des doublons de relations dans les modèles Django...")
    
    # Corriger weighing
    fix_duplicate_relations()
    
    # Corriger administration
    fix_administration_relations()
    
    print("\n🎉 Correction des doublons terminée !")
    print("\n⚠️  IMPORTANT: Vous devez maintenant créer une migration pour appliquer ces changements :")
    print("   docker exec backend-web-1 python manage.py makemigrations weighing --name fix_duplicate_relations")
    print("   docker exec backend-web-1 python manage.py makemigrations administration --name fix_duplicate_relations")

if __name__ == "__main__":
    main()
