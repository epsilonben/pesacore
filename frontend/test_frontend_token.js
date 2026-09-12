// Script de test pour le frontend - à exécuter dans la console du navigateur
console.log('🧪 Test des exportateurs dans le frontend...');

// Token généré par le backend
const testToken = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzU5NDg5Mjg4LCJpYXQiOjE3NTk0ODgzODgsImp0aSI6ImNhMGVkNjVhY2Q1ODRjNWVhNjFiNzViN2M0Y2IxMWM1IiwidXNlcl9pZCI6IjEifQ.fDJhxce_beQoFFL0xoW0CQD7ClzeQ-KIabTGvAsYfdI';

// Sauvegarder le token temporairement
localStorage.setItem('access_token', testToken);

// Tester l'API
fetch('http://localhost:8000/api/v1/weighing/api/exportateurs/', {
  headers: {
    'Authorization': `Bearer ${testToken}`,
    'Content-Type': 'application/json'
  }
})
.then(response => {
  console.log('📡 Status:', response.status);
  return response.json();
})
.then(data => {
  console.log('📊 Data:', data);
  if (data.results) {
    console.log('✅ Exportateurs trouvés:', data.results.length);
    data.results.forEach(exporter => {
      console.log(`- ${exporter.nom} (Type: ${exporter.type || 'N/A'})`);
    });
  } else {
    console.log('❌ Pas de résultats');
  }
})
.catch(error => {
  console.error('❌ Erreur API:', error);
});

console.log('🔑 Token sauvegardé dans localStorage');
