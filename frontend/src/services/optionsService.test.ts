// Test simple pour vérifier que le service d'options fonctionne
import optionsService from './optionsService';

// Test de chargement des options
const testOptionsService = async () => {
  try {
    // Test de chargement de toutes les options
    const allOptions = await optionsService.getAllOptions();
    
    // Vérifier que des options ont été chargées
    if (!allOptions || Object.keys(allOptions).length === 0) {
      console.warn('⚠️ Aucune option chargée');
      return false;
    }
    
    return true;
  } catch (error) {
    console.error('❌ Erreur lors du chargement des options:', error);
    return false;
  }
};

// Exporter la fonction de test pour utilisation dans la console
export { testOptionsService };

