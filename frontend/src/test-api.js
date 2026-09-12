// Script de test pour l'API d'assignation de sites
// À exécuter dans la console du navigateur

console.log('🧪 Démarrage des tests API...');

// Test 1: Vérifier la configuration API
console.log('📋 Test 1: Configuration API');
console.log('Base URL:', import.meta.env?.VITE_API_BASE_URL || 'https://api.local.ci');
console.log('API Version:', 'v1');

// Test 2: Tester l'endpoint des sites
console.log('\n📋 Test 2: Endpoint des sites');
fetch('https://api.local.ci/api/v1/sites/')
  .then(response => {
    console.log('✅ Sites - Status:', response.status);
    return response.json();
  })
  .then(data => {
    console.log('✅ Sites - Données:', data);
  })
  .catch(error => {
    console.error('❌ Sites - Erreur:', error);
  });

// Test 3: Tester l'endpoint des rôles
console.log('\n📋 Test 3: Endpoint des rôles');
fetch('https://api.local.ci/api/v1/auth/roles/')
  .then(response => {
    console.log('✅ Rôles - Status:', response.status);
    return response.json();
  })
  .then(data => {
    console.log('✅ Rôles - Données:', data);
  })
  .catch(error => {
    console.error('❌ Rôles - Erreur:', error);
  });

// Test 4: Tester l'endpoint des utilisateurs
console.log('\n📋 Test 4: Endpoint des utilisateurs');
fetch('http://localhost:8000/api/v1/users/')
  .then(response => {
    console.log('✅ Utilisateurs - Status:', response.status);
    return response.json();
  })
  .then(data => {
    console.log('✅ Utilisateurs - Données:', data);
  })
  .catch(error => {
    console.error('❌ Utilisateurs - Erreur:', error);
  });

// Test 5: Tester l'endpoint d'assignation (POST)
console.log('\n📋 Test 5: Endpoint d\'assignation (simulation)');
const testAssignment = {
  user_id: '5',
  site_id: 1,
  role_id: 'admin',
  session_type: 'PERMANENTE'
};

console.log('📤 Données de test:', testAssignment);
console.log('ℹ️ Note: Ce test simule un appel POST vers /api/v1/auth/users/5/assign-site/');

console.log('\n🎯 Tests terminés. Vérifiez la console pour les résultats.');
console.log('💡 Pour tester l\'assignation complète, utilisez le composant TestAssignSite');
