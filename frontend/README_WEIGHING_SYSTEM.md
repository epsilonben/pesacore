# 🏗️ **Système de Pesée Multi-Étapes - Documentation Technique**

## 📋 **Vue d'ensemble**

Le système de pesée implémente un workflow complet en 4 étapes, depuis la première pesée (poids brut) jusqu'à l'édition et l'archivage du ticket, avec capture du poids via un service local (WebSocket) et traçabilité par étape.

## 🔄 **Workflow des 4 Étapes**

### **Étape 1: Première pesée (Poids brut)**
- **Objectif**: Saisie des informations générales et capture du poids brut
- **Composants**: Formulaire complet + `WeightCapture` pour la balance
- **Validation**: Véhicule, produit et poids brut obligatoires
- **Résultat**: Création de la pesée avec code unique généré

### **Étape 2: Analyse qualité**
- **Objectif**: Saisie des paramètres de qualité et observations
- **Composants**: `QualityAnalysisSection` avec validation
- **Validation**: Analyse qualité obligatoire avant progression
- **Résultat**: Mise à jour du statut à "analyse_enregistree"

### **Étape 3: Seconde pesée (Tare)**
- **Objectif**: Capture du poids tare et calcul automatique du poids net
- **Composants**: `WeightCapture` + calcul automatique
- **Validation**: Poids tare obligatoire
- **Résultat**: Calcul automatique du poids net et finalisation

### **Étape 4: Ticket final**
- **Objectif**: Affichage du ticket avec options d'impression et archivage
- **Composants**: `WeighingTicket` avec actions complètes
- **Actions**: Impression, export PDF, email, archivage
- **Résultat**: Pesée complète et archivée

## 🧩 **Composants Principaux**

### **1. WeighingStepper**
```typescript
interface WeighingStep {
  id: number;
  title: string;
  description: string;
  status: 'pending' | 'active' | 'completed' | 'error';
}
```
- **Rôle**: Navigation visuelle entre les étapes
- **Fonctionnalités**: Indicateurs de statut, navigation cliquable
- **Utilisation**: Affiché sur toutes les pages des étapes

### **2. WeightCapture**
```typescript
interface WeightData {
  weight: number;
  unit: string;
  stable: boolean;
  timestamp: string;
  device: string;
}
```
- **Rôle**: Capture du poids en temps réel via WebSocket
- **Fonctionnalités**: Connexion à la balance, stabilité du poids, boutons d'action
- **Connexion**: WebSocket vers `ws://127.0.0.1:9090/weight`

### **3. WeighingCodeDisplay**
- **Rôle**: Affichage du code de pesée généré par le système
- **Fonctionnalités**: Copie dans le presse-papiers, informations système
- **Apparition**: Après enregistrement réussi du poids brut

### **4. WeighingTicket**
```typescript
interface WeighingTicketData {
  id: string;
  code: string;
  grossWeight: number;
  tareWeight: number;
  netWeight: number;
  // ... autres champs
}
```
- **Rôle**: Affichage final du ticket de pesée
- **Actions**: Impression, export PDF, email, archivage
- **Archivage**: Prompt de confirmation avec verrouillage

## 🎯 **Hook useWeighingWorkflow**

### **État du workflow**
```typescript
interface WeighingWorkflowState {
  currentStep: number;
  weighingId?: string;
  weighingCode?: string;
  tenantId?: string;
  siteId?: string;
  grossWeight?: number;
  tareWeight?: number;
  netWeight?: number;
  analysisData?: any;
  isCompleted: boolean;
  isArchived: boolean;
}
```

### **Actions principales**
- `saveGrossWeight(weight)`: Créer/mettre à jour la pesée avec poids brut
- `saveQualityAnalysis(data)`: Enregistrer l'analyse qualité
- `saveTareWeight(weight)`: Enregistrer le poids tare et calculer le net
- `archiveWeighing(shouldArchive)`: Archiver la pesée

### **Navigation**
- `goToStep(step)`: Aller à une étape spécifique
- `nextStep()`: Passer à l'étape suivante
- `previousStep()`: Retourner à l'étape précédente
- `canProceedToNextStep(step)`: Vérifier si on peut progresser

## 🔌 **Service Scale Agent (WebSocket)**

### **Configuration par défaut**
```typescript
{
  wsUrl: 'ws://127.0.0.1:9090/weight',
  reconnectInterval: 5000,
  maxReconnectAttempts: 10
}
```

### **Commandes supportées**
- `{ action: 'refresh' }`: Actualiser la capture
- `{ action: 'tare' }`: Effectuer un tarage
- `{ action: 'calibrate' }`: Lancer un calibrage
- `{ action: 'ping' }`: Vérifier la santé de la connexion
- `{ action: 'getDeviceInfo' }`: Obtenir les infos de l'appareil

### **Gestion des erreurs**
- Reconnexion automatique en cas de déconnexion
- Limitation du nombre de tentatives de reconnexion
- Logs détaillés des erreurs et événements

## 📊 **Modèle de données**

### **Structure de la pesée**
```typescript
interface Weighing {
  id: string;
  code: string;
  tenant_id: string;
  site_id: string;
  
  // Informations générales
  type_pesee: string;
  produit: string;
  vehicule: string;
  chauffeur: string;
  
  // Poids
  poids_brut: number;
  poids_tare: number;
  poids_net: number;
  
  // Analyse qualité
  analyse_qualite: any;
  
  // Workflow
  statut: 'draft' | 'brut_enregistre' | 'analyse_enregistree' | 'net_enregistre' | 'archive';
  
  // Audit
  created_by: string;
  updated_by: string;
  created_at: string;
  updated_at: string;
}
```

### **Statuts du workflow**
1. **`draft`**: Brouillon initial
2. **`brut_enregistre`**: Poids brut enregistré
3. **`analyse_enregistree`**: Analyse qualité enregistrée
4. **`net_enregistre`**: Poids net calculé et enregistré
5. **`archive`**: Pesée archivée et verrouillée

## 🚀 **Utilisation**

### **1. Initialisation**
```typescript
const {
  workflowState,
  formData,
  saveGrossWeight,
  nextStep,
  // ... autres méthodes
} = useWeighingWorkflow();
```

### **2. Capture du poids**
```typescript
const handleWeightCapture = async (weight: number) => {
  const success = await saveGrossWeight(weight);
  if (success) {
    // Poids enregistré avec succès
    console.log('Poids brut enregistré:', weight);
  }
};
```

### **3. Navigation entre étapes**
```typescript
// Vérifier si on peut progresser
if (canProceedToNextStep(1)) {
  nextStep();
}

// Aller à une étape spécifique
goToStep(3);
```

### **4. Gestion des erreurs**
```typescript
// Les erreurs sont automatiquement gérées par le hook
if (workflowError) {
  // Afficher l'erreur à l'utilisateur
  console.error('Erreur workflow:', workflowError);
}
```

## 🔧 **Configuration et Personnalisation**

### **Variables d'environnement**
```bash
# Configuration WebSocket Scale Agent
REACT_APP_SCALE_AGENT_WS_URL=ws://127.0.0.1:9090/weight
REACT_APP_SCALE_AGENT_RECONNECT_INTERVAL=5000
REACT_APP_SCALE_AGENT_MAX_RECONNECT_ATTEMPTS=10
```

### **Personnalisation du stepper**
```typescript
const customSteps: WeighingStep[] = [
  {
    id: 1,
    title: 'Pesée brut',
    description: 'Description personnalisée',
    status: 'active'
  },
  // ... autres étapes
];
```

### **Thèmes et styles**
- Utilisation de Tailwind CSS pour la cohérence visuelle
- Classes conditionnelles basées sur le statut des étapes
- Responsive design pour mobile et desktop

## 📱 **Responsive et Accessibilité**

### **Breakpoints**
- **Mobile**: `< 768px` - Layout en colonne unique
- **Tablet**: `768px - 1024px` - Layout adaptatif
- **Desktop**: `> 1024px` - Layout en grille complète

### **Accessibilité**
- Navigation au clavier supportée
- Messages d'erreur clairs et descriptifs
- Indicateurs visuels de statut
- Support des lecteurs d'écran

## 🧪 **Tests et Débogage**

### **Mode développement**
```typescript
// Activer les logs détaillés
if (process.env.NODE_ENV === 'development') {
  console.log('Workflow state:', workflowState);
  console.log('Form data:', formData);
}
```

### **Simulation de la balance**
```typescript
// Pour les tests sans balance physique
const mockWeightData: WeightData = {
  weight: 15240,
  unit: 'kg',
  stable: true,
  timestamp: new Date().toISOString(),
  device: 'Mettler-Test'
};
```

## 🔮 **Évolutions Futures**

### **Fonctionnalités prévues**
- Mode hors-ligne avec synchronisation
- Notifications push pour les poids stables
- Historique des pesées avec filtres avancés
- Intégration avec d'autres systèmes (ERP, WMS)

### **Améliorations techniques**
- Support des WebSockets sécurisés (WSS)
- Compression des données de poids
- Cache local pour les données fréquemment utilisées
- Métriques de performance et monitoring

## 📚 **Ressources et Références**

- [Documentation WebSocket MDN](https://developer.mozilla.org/fr/docs/Web/API/WebSocket)
- [Guide Tailwind CSS](https://tailwindcss.com/docs)
- [React Hooks Patterns](https://react.dev/reference/react/hooks)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

---

**Version**: 1.0.0  
**Dernière mise à jour**: 2025-01-23  
**Auteur**: Équipe de développement Pont Bascule
