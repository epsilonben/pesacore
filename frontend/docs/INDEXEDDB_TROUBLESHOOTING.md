# 🔧 Résolution des Problèmes IndexedDB

## Vue d'ensemble

Ce guide aide à résoudre les erreurs courantes liées à IndexedDB dans l'application Pesacore.

## 🚨 Erreurs Courantes

### 1. "Failed to execute 'put' on 'IDBObjectStore': Evaluating the object store's key path did not yield a value"

**Cause** : L'objet à sauvegarder n'a pas de propriété `id` valide ou cette propriété est `undefined`/`null`.

**Solution** : 
- ✅ **Corrigé** : Le service `offlineStorage.ts` génère automatiquement un ID si nécessaire
- ✅ **Corrigé** : Utilise `add()` au lieu de `put()` quand l'ID n'est pas valide
- ✅ **Corrigé** : Validation des données avant sauvegarde

### 2. "Transaction was aborted"

**Cause** : Une erreur dans une transaction IndexedDB a causé son abandon.

**Solution** :
```typescript
// Gestion d'erreur améliorée
request.onerror = () => {
  console.error('❌ Erreur transaction:', {
    error: request.error,
    operation: 'put/add',
    storeName,
    data: dataToSave
  });
  reject(request.error);
};
```

### 3. "Database connection failed"

**Cause** : IndexedDB n'est pas supporté ou la base de données est corrompue.

**Solution** :
```typescript
// Vérification du support IndexedDB
if (!window.indexedDB) {
  throw new Error('IndexedDB n\'est pas supporté par ce navigateur');
}
```

## 🔍 Diagnostic

### Logs de Debug

Le service `offlineStorage.ts` inclut maintenant des logs détaillés :

```typescript
console.log(`🔍 Debug sauvegarde ${storeName}:`, {
  storeName,
  dataType: typeof data,
  isArray: Array.isArray(data),
  hasId: data?.id !== undefined,
  idValue: data?.id,
  dataKeys: data && typeof data === 'object' ? Object.keys(data) : 'N/A'
});
```

### Vérification des Données

```typescript
// Avant sauvegarde
console.log(`💾 Tentative de sauvegarde dans ${storeName}:`, {
  originalData: data,
  processedData: dataToSave,
  hasValidId: dataToSave.id && dataToSave.id !== undefined && dataToSave.id !== null
});
```

## 🛠️ Solutions Implémentées

### 1. Génération Automatique d'ID

```typescript
private ensureValidKey(data: any, storeName: string): any {
  if (data && typeof data === 'object') {
    const dataCopy = { ...data };
    
    // Générer un ID si nécessaire
    if (!dataCopy.id) {
      dataCopy.id = this.generateId();
    }
    
    // Vérifier que l'ID n'est pas undefined ou null
    if (dataCopy.id === undefined || dataCopy.id === null) {
      dataCopy.id = this.generateId();
    }
    
    return dataCopy;
  }
}
```

### 2. Opération Adaptative

```typescript
// Utiliser add si l'ID n'est pas valide, sinon put
const request = (dataToSave.id && dataToSave.id !== undefined && dataToSave.id !== null) 
  ? store.put(dataToSave) 
  : store.add(dataToSave);
```

### 3. Validation des Données

```typescript
private shouldCacheResponse(data: any): boolean {
  // Ne pas mettre en cache les données vides ou nulles
  if (!data) return false;
  
  // Ne pas mettre en cache les erreurs
  if (data.error || data.message?.includes('error')) return false;
  
  return true;
}
```

## 🧪 Tests

### Test Manuel

```javascript
// Ouvrir la console du navigateur et exécuter :
import { offlineStorage } from './src/services/offlineStorage';

// Test avec ID
await offlineStorage.saveData('pesees', { id: 'test_123', weight: 1500 });

// Test sans ID
await offlineStorage.saveData('pesees', { weight: 2000 });

// Test avec ID undefined
await offlineStorage.saveData('pesees', { id: undefined, weight: 3000 });
```

### Test Automatique

```bash
# Exécuter le fichier de test
node test-offline-storage.js
```

## 📊 Monitoring

### Métriques à Surveiller

1. **Taux de succès des sauvegardes**
2. **Erreurs IndexedDB par type**
3. **Temps de réponse des opérations**
4. **Taille de la base de données**

### Logs à Surveiller

```typescript
// Succès
console.log(`✅ Données sauvegardées dans ${storeName}:`, dataToSave.id);

// Erreurs
console.error(`❌ Erreur sauvegarde ${storeName}:`, {
  error: request.error,
  dataToSave,
  storeName,
  operation: 'put/add'
});
```

## 🔄 Récupération d'Erreur

### Stratégie de Fallback

```typescript
try {
  await offlineStorage.saveData(storeName, data);
} catch (error) {
  console.warn('⚠️ Sauvegarde offline échouée, utilisation du cache local');
  
  // Fallback vers localStorage
  localStorage.setItem(`offline_${storeName}_${Date.now()}`, JSON.stringify(data));
}
```

### Nettoyage de la Base

```typescript
// En cas de corruption
async function clearCorruptedData() {
  const deleteReq = indexedDB.deleteDatabase('PontBasculeOffline');
  deleteReq.onsuccess = () => {
    console.log('✅ Base de données supprimée, redémarrage nécessaire');
    location.reload();
  };
}
```

## 🚀 Prévention

### Bonnes Pratiques

1. **Toujours valider les données** avant sauvegarde
2. **Gérer les erreurs** de manière gracieuse
3. **Utiliser des transactions** appropriées
4. **Nettoyer régulièrement** les données obsolètes
5. **Tester sur différents navigateurs**

### Code Defensif

```typescript
// Vérification des prérequis
if (!this.db) {
  await this.init();
}

if (!data || typeof data !== 'object') {
  throw new Error('Données invalides pour la sauvegarde');
}

// Validation des types
if (Array.isArray(data)) {
  return data.map(item => this.ensureValidKey(item, storeName));
}
```

---

*Ce guide est maintenu à jour avec les corrections apportées au système.*
