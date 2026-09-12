// Script de test pour vérifier l'authentification et les notifications
// À exécuter dans la console du navigateur sur http://localhost:3000

console.log('🔍 Test de l\'authentification et des notifications');

// 1. Vérifier le token dans localStorage
const token = localStorage.getItem('access_token');
console.log('Token présent:', !!token);
if (token) {
  console.log('Token (premiers caractères):', token.substring(0, 50) + '...');
}

// 2. Vérifier les informations utilisateur
const userInfo = localStorage.getItem('user');
console.log('Informations utilisateur:', userInfo);

// 3. Test de l'API des notifications
async function testNotificationsAPI() {
  try {
    console.log('🔔 Test de l\'API des notifications...');
    
    const response = await fetch('http://localhost:8000/api/v1/notifications/notifications/unread_count/', {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    });
    
    if (response.ok) {
      const data = await response.json();
      console.log('✅ API des notifications fonctionne:', data);
    } else {
      console.error('❌ Erreur API:', response.status, response.statusText);
      const errorText = await response.text();
      console.error('Détails de l\'erreur:', errorText);
    }
  } catch (error) {
    console.error('❌ Erreur lors du test API:', error);
  }
}

// 4. Test du contexte de notification
function testNotificationContext() {
  console.log('🔔 Test du contexte de notification...');
  
  // Vérifier si le contexte est disponible
  const notificationElements = document.querySelectorAll('[data-testid="notification-icon"], .notification-icon, [class*="notification"]');
  console.log('Éléments de notification trouvés:', notificationElements.length);
  
  // Vérifier l'icône de notification dans le header
  const bellIcon = document.querySelector('svg[class*="h-6 w-6"]');
  console.log('Icône de cloche trouvée:', !!bellIcon);
  
  if (bellIcon) {
    const parent = bellIcon.closest('button');
    console.log('Bouton de notification trouvé:', !!parent);
    
    if (parent) {
      const badge = parent.querySelector('span[class*="bg-red-500"]');
      console.log('Badge de notification trouvé:', !!badge);
      if (badge) {
        console.log('Texte du badge:', badge.textContent);
      }
    }
  }
}

// Exécuter les tests
if (token) {
  testNotificationsAPI();
} else {
  console.log('❌ Pas de token d\'authentification. Veuillez vous connecter d\'abord.');
}

testNotificationContext();

console.log('🔍 Tests terminés. Vérifiez les résultats ci-dessus.');
