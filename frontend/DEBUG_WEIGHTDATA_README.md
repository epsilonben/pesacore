# 🔍 Debug de weightData - Guide d'utilisation

## 📋 **Vue d'ensemble**

Ce guide explique comment utiliser les logs de debug ajoutés au composant `WeightCapture` pour tracer le contenu de la variable `weightData` qui reçoit les données du Scale Agent.

## 🚀 **Logs automatiques ajoutés**

### **1. Log au montage du composant**
```typescript
// Se déclenche une seule fois au chargement de la page
🚀 Composant WeightCapture monté
📊 État initial de weightData: [valeur]
📊 État initial de currentWeight: [valeur]
📊 État initial de weightStable: [valeur]
📊 État initial de isConnected: [valeur]
📊 État initial de connectivityStatus: [valeur]
```

### **2. Log à chaque changement de weightData**
```typescript
// Se déclenche à chaque fois que weightData change
🔄 weightData a changé: [nouvelle_valeur]
📊 Structure complète de weightData:
   - Type: [type]
   - Clés disponibles: [liste_des_clés]
   - Contenu brut: [JSON_complet]
   - Poids brut (gross_weight): [valeur]
   - Unité: [valeur]
   - Statut: [valeur]
   - Timestamp: [valeur]
   - Appareil: [valeur]
   - Stable: [valeur]
   - Erreur: [valeur]
   - Raw: [valeur]
   - Autres propriétés: [propriétés_non_standard]
```

### **3. Log dans getFormattedWeight**
```typescript
// Se déclenche à chaque appel de getFormattedWeight
🔍 getFormattedWeight - weightData complet: [valeur]
🔍 getFormattedWeight - raw: [valeur]
🔍 getFormattedWeight - gross_weight: [valeur]
🔍 getFormattedWeight - unit: [valeur]
🔍 getFormattedWeight - status: [valeur]
🔍 getFormattedWeight - stable: [valeur]
```

### **4. Log dans refreshWeight**
```typescript
// Se déclenche quand les données sont reçues de l'API
✅ Données de poids reçues: [données]
📊 Analyse détaillée des données reçues:
   - Type de données: [type]
   - Clés disponibles: [liste_des_clés]
   - Contenu brut: [JSON_complet]
   - Poids brut (gross_weight): [valeur]
   - Unité: [valeur]
   - Statut: [valeur]
   - Timestamp: [valeur]
   - Appareil: [valeur]
   - Stable: [valeur]
   - Erreur: [valeur]
   - Raw: [valeur]
🔄 setWeightData appelé avec: [données]
```

### **5. Log dans isWeightStable**
```typescript
// Se déclenche à chaque vérification de stabilité
🔍 isWeightStable appelé avec weightData: [valeur]
✅ isWeightStable: status = [valeur] → stable = [booléen]
```

## 🎯 **Comment utiliser ces logs**

### **Étape 1: Ouvrir la console du navigateur**
- Appuyer sur `F12` ou `Ctrl+Shift+I`
- Aller dans l'onglet `Console`

### **Étape 2: Recharger la page**
- Les logs de montage apparaîtront automatiquement
- Vérifier l'état initial de `weightData`

### **Étape 3: Interagir avec le composant**
- Cliquer sur "Rafraîchir" pour déclencher `refreshWeight`
- Les logs de réception de données apparaîtront
- Observer les changements de `weightData`

### **Étape 4: Utiliser le bouton Debug**
- Cliquer sur le bouton "Debug" (jaune)
- Vérifier les valeurs actuelles dans la console

## 🔍 **Interface de debug visuelle**

Le composant affiche maintenant un panneau de debug qui montre :
- **Type** de `weightData`
- **Clés disponibles**
- **Valeurs principales** (poids, unité, statut, etc.)
- **Contenu complet JSON** (dépliable)

## 📊 **Structure attendue de weightData**

```typescript
interface WeightData {
  weight: number;        // Poids mesuré
  unit: string;          // Unité (kg, g, etc.)
  stable: boolean;       // Si le poids est stable
  timestamp: string;     // Horodatage
  device: string;        // Nom de l'appareil
  status: 'ok' | 'error' | 'unstable';
  error?: string;        // Message d'erreur si applicable
  raw?: string;          // Format brut du poids
  gross_weight?: number; // Poids brut alternatif
}
```

## 🚨 **Problèmes courants à vérifier**

### **weightData est null/undefined**
- Vérifier la connexion au Scale Agent
- Vérifier que l'endpoint de lecture est configuré
- Vérifier les logs d'erreur de l'API

### **Structure de données incorrecte**
- Vérifier le format des données reçues du Scale Agent
- Comparer avec la structure attendue
- Vérifier les transformations de données

### **Données non mises à jour**
- Vérifier que `setWeightData` est appelé
- Vérifier les événements WebSocket
- Vérifier la logique de mise à jour

## 🧪 **Tests recommandés**

1. **Test de connexion** : Vérifier que le Scale Agent répond
2. **Test de données** : Vérifier le format des données reçues
3. **Test de mise à jour** : Vérifier que `weightData` change
4. **Test de stabilité** : Vérifier la logique de stabilité du poids

## 📝 **Notes importantes**

- Les logs sont très verbeux pour faciliter le debug
- En production, certains logs peuvent être supprimés
- Le composant de debug visuel peut être désactivé
- Tous les logs utilisent des emojis pour faciliter la lecture

## 🔧 **Personnalisation des logs**

Pour modifier le niveau de détail des logs, éditer le fichier :
```typescript
frontend/src/components/WeightCapture.tsx
```

Les logs peuvent être :
- **Réduits** : Garder seulement les logs essentiels
- **Étendus** : Ajouter des logs pour d'autres propriétés
- **Conditionnels** : Ajouter des conditions pour certains logs
- **Formatés** : Modifier le format d'affichage
