# Guide des Noms d'Utilisateur

## 🎯 **Objectif**
Remplacer l'email obligatoire par un nom d'utilisateur unique pour l'identification des utilisateurs.

## 📋 **Règles de Validation**

### **Caractères autorisés :**
- ✅ **Lettres** : a-z, A-Z
- ✅ **Chiffres** : 0-9
- ✅ **Points** : . (pour séparer prénom et nom)

### **Caractères interdits :**
- ❌ **Espaces** : pas d'espaces
- ❌ **Tirets** : pas de tirets (-)
- ❌ **Caractères spéciaux** : pas de @, #, $, %, etc.
- ❌ **Accents** : pas d'accents (é, è, à, etc.)

### **Longueur :**
- ✅ **Minimum** : 5 caractères
- ✅ **Maximum** : 50 caractères (recommandé)

## 🏗️ **Structure Recommandée**

### **Format principal :**
```
prenom.nom
```

### **Exemples :**
- `jean.dupont`
- `marie.martin`
- `pierre.durand`
- `sophie.leroy`

### **Cas particuliers :**
- **Nom composé** : `jean-pierre.dupont` → `jeanpierre.dupont`
- **Nom avec espaces** : `Jean Pierre Dupont` → `jean.dupont`
- **Nom court** : `Li Wang` → `li.wang`

## 🔧 **Génération Automatique**

### **Algorithme :**
1. **Récupérer** le prénom et le nom de famille (champs séparés)
2. **Nettoyer** chaque champ (supprimer caractères spéciaux)
3. **Convertir** en minuscules
4. **Combiner** avec un point : `prenom.nom`
5. **Valider** la longueur minimale (5 caractères)

### **Exemple :**
```
Prénom : "Jean-Pierre" → "jeanpierre"
Nom : "Dupont-Martin" → "dupontmartin"
→ Résultat : "jeanpierre.dupontmartin"
```

## 🚫 **Restrictions Techniques**

### **Base de données :**
- **Contrainte unique** : chaque username doit être unique
- **Index** : index sur le champ username pour les recherches rapides
- **Validation** : trigger ou contrainte CHECK pour la validation

### **API :**
- **Endpoint de vérification** : `/api/users/check-username/{username}`
- **Réponse** : `{ available: boolean, suggestions: string[] }`

## 📱 **Interface Utilisateur**

### **Champs de saisie :**
- **Prénom** : Champ obligatoire pour le prénom
- **Nom de famille** : Champ obligatoire pour le nom de famille
- **Nom d'utilisateur** : Champ obligatoire avec placeholder "prenom.nom"
- **Aide** : "Format recommandé: prenom.nom (min 5 caractères)"

### **Bouton de suggestion :**
- **Action** : Génère automatiquement le username
- **Style** : Bouton bleu avec icône d'ampoule
- **Texte** : "Suggérer"

### **Validation en temps réel :**
- **Vérification** : Disponibilité du username
- **Feedback** : Message d'erreur ou de succès
- **Suggestions** : Alternatives si le username est pris

## 🔍 **Vérification de Disponibilité**

### **Règles métier :**
1. **Username unique** : pas de doublon dans le système
2. **Réservation** : username réservé pendant la création
3. **Libération** : username libéré si création échoue

### **Gestion des conflits :**
- **Username pris** : suggérer des alternatives
- **Alternatives** : ajouter un numéro (jean.dupont2)
- **Fallback** : générer un username aléatoire

## 📝 **Migration des Données**

### **Utilisateurs existants :**
1. **Diviser** le nom complet en prénom et nom de famille
2. **Générer** un username basé sur ces champs séparés
3. **Vérifier** l'unicité
4. **Mettre à jour** la base de données
5. **Notifier** les utilisateurs du changement

### **Plan de migration :**
- **Phase 1** : Ajouter le champ username
- **Phase 2** : Générer les usernames pour les utilisateurs existants
- **Phase 3** : Rendre le username obligatoire
- **Phase 4** : Rendre l'email optionnel

## 🎨 **Design et UX**

### **Couleurs :**
- **Succès** : Vert (#10B981)
- **Erreur** : Rouge (#EF4444)
- **Avertissement** : Orange (#F59E0B)
- **Info** : Bleu (#3B82F6)

### **Icônes :**
- **Ampoule** : 💡 pour les suggestions
- **Vérification** : ✅ pour la disponibilité
- **Erreur** : ❌ pour les problèmes
- **Aide** : ℹ️ pour les informations

### **Messages :**
- **Succès** : "Nom d'utilisateur disponible !"
- **Erreur** : "Ce nom d'utilisateur est déjà pris"
- **Suggestion** : "Essayez : jean.dupont2"
- **Aide** : "Format recommandé : prenom.nom"
