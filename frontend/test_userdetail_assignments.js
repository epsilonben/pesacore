// Script de test pour vérifier que UserDetail récupère correctement les assignations
console.log('🧪 Test de UserDetail avec les assignations...');

const testUserDetail = async () => {
  try {
    const accessToken = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzU4ODQ1NDgzLCJpYXQiOjE3NTg4NDQ1ODMsImp0aSI6ImE3Njc0OTJiNmJjMjRmNGE4NGZjMjg5OWMyNjQ5ZTg0IiwidXNlcl9pZCI6IjEifQ.IBbTx0BYzsfwnXdSoxmTolOPql9OVW-O5qEzbVtvD0s';
    
    console.log('🔍 Test 1: Récupération des données utilisateur...');
    const userResponse = await fetch('http://localhost:8000/api/v1/users/89/', {
      headers: {
        'Authorization': `Bearer ${accessToken}`,
        'Content-Type': 'application/json',
      },
    });
    
    if (!userResponse.ok) {
      throw new Error(`Erreur HTTP: ${userResponse.status} ${userResponse.statusText}`);
    }
    
    const userData = await userResponse.json();
    console.log('✅ Données utilisateur récupérées:', userData);
    
    console.log('🔍 Test 2: Récupération des assignations...');
    const assignmentsResponse = await fetch('http://localhost:8000/api/v1/admin/users/89/assignments/', {
      headers: {
        'Authorization': `Bearer ${accessToken}`,
        'Content-Type': 'application/json',
      },
    });
    
    if (!assignmentsResponse.ok) {
      throw new Error(`Erreur HTTP: ${assignmentsResponse.status} ${assignmentsResponse.statusText}`);
    }
    
    const assignmentsData = await assignmentsResponse.json();
    console.log('✅ Assignations récupérées:', assignmentsData.count);
    console.log('📋 Détails des assignations:', assignmentsData.results);
    
    console.log('🔍 Test 3: Simulation du formatage comme dans UserDetail...');
    const formattedSites = assignmentsData.results
      .filter((assignment) => assignment.is_active)
      .map((assignment) => ({
        id: assignment.site,
        name: assignment.site_name || 'Site non défini',
        code: assignment.site_code || 'N/A',
        role: assignment.role_label || 'Rôle non défini',
        assigned_at: assignment.created_at || new Date().toISOString(),
        is_default: assignment.is_default || false
      }));
    
    console.log('✅ Sites formatés pour UserDetail:', formattedSites);
    
    // Vérifier que les données sont correctes
    if (formattedSites.length === 2) {
      console.log('🎉 SUCCÈS: Les 2 assignations de barima.konate sont correctement formatées !');
      console.log('📋 Résumé:');
      formattedSites.forEach((site, index) => {
        console.log(`  ${index + 1}. ${site.name} (${site.code}) - ${site.role}${site.is_default ? ' [SITE PAR DÉFAUT]' : ''}`);
      });
    } else {
      console.log('❌ PROBLÈME: Nombre d\'assignations incorrect:', formattedSites.length);
    }
    
  } catch (error) {
    console.error('❌ Erreur lors du test:', error);
  }
};

// Exécuter le test
testUserDetail();

