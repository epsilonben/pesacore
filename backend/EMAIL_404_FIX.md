# Résolution de l'erreur 404 - Envoi d'email

## 🔍 **Problème identifié**

L'erreur 404 (Not Found) était causée par une **URL incorrecte** dans le service frontend.

### ❌ **URL incorrecte utilisée :**
```
/weighing/emails/send_email/
```

### ✅ **URL correcte :**
```
/weighing/api/emails/send_email/
```

## 🔧 **Correction appliquée**

Le fichier `frontend/src/services/ticketActionsService.ts` a été corrigé :

```typescript
// AVANT (incorrect)
await apiService.post('/weighing/emails/send_email/', emailDataToSend);

// APRÈS (correct)
await apiService.post('/weighing/api/emails/send_email/', emailDataToSend);
```

## 📋 **Structure des URLs Django**

L'URL complète est construite comme suit :

1. **Base API** : `/api/v1/` (défini dans `core/urls.py`)
2. **App weighing** : `weighing/` (inclus dans `core/urls.py`)
3. **Router API** : `api/` (défini dans `weighing/urls.py`)
4. **ViewSet emails** : `emails/` (enregistré dans le router)
5. **Action send_email** : `send_email/` (action du ViewSet)

**URL finale** : `/api/v1/weighing/api/emails/send_email/`

## ✅ **Résultat attendu**

Maintenant que l'URL est corrigée :

1. ✅ L'endpoint sera trouvé (plus d'erreur 404)
2. ✅ L'API recevra les données d'email
3. ✅ Le service d'envoi d'email sera appelé
4. ✅ L'email sera envoyé (si SMTP configuré) ou affiché dans la console

## 🧪 **Test**

Pour tester la correction :

1. Ouvrez le modal d'envoi d'email dans l'historique des pesées
2. Remplissez les destinataires et le message
3. Cliquez sur "Envoyer"
4. Vous devriez voir "Envoi de l'email en cours..." puis un message de confirmation

**L'erreur 404 est maintenant résolue !** 🚀
