/**
 * Générateur de codes uniques pour les ponts bascule
 * Structure: PB-{TENANT_CODE}-{SITE_CODE}-{SEQUENCE_NUMBER}
 * Exemple: PB-PESACORE-ABJ-001, PB-PESACORE-ABJ-002, etc.
 */

export interface PontBasculeCodeConfig {
  tenantCode: string;
  siteCode: string;
  existingCodes?: string[];
}

export class PontBasculeCodeGenerator {
  /**
   * Génère un code unique pour un pont bascule
   */
  static generateCode(config: PontBasculeCodeConfig): string {
    const { tenantCode, siteCode, existingCodes = [] } = config;
    
    // Format: PB-{TENANT_CODE}-{SITE_CODE}-{SEQUENCE_NUMBER}
    const prefix = `PB-${tenantCode.toUpperCase()}-${siteCode.toUpperCase()}`;
    
    // Trouver le prochain numéro de séquence disponible
    let sequenceNumber = 1;
    const maxSequence = 999; // Limite à 999 ponts par site
    
    while (sequenceNumber <= maxSequence) {
      const candidateCode = `${prefix}-${sequenceNumber.toString().padStart(3, '0')}`;
      
      // Vérifier si le code existe déjà
      if (!existingCodes.includes(candidateCode)) {
        return candidateCode;
      }
      
      sequenceNumber++;
    }
    
    // Si tous les numéros sont utilisés, générer un code avec timestamp
    const timestamp = Date.now().toString().slice(-6);
    return `${prefix}-T${timestamp}`;
  }

  /**
   * Valide un code de pont bascule
   */
  static validateCode(code: string): { valid: boolean; error?: string } {
    // Format attendu: PB-{TENANT_CODE}-{SITE_CODE}-{SEQUENCE_NUMBER}
    const pattern = /^PB-[A-Z0-9]{2,6}-[A-Z0-9]{2,6}-\d{3,6}$/;
    
    if (!pattern.test(code)) {
      return {
        valid: false,
        error: 'Format invalide. Attendu: PB-{TENANT_CODE}-{SITE_CODE}-{SEQUENCE_NUMBER}'
      };
    }
    
    return { valid: true };
  }

  /**
   * Extrait les composants d'un code de pont bascule
   */
  static parseCode(code: string): { tenantCode: string; siteCode: string; sequenceNumber: string } | null {
    const parts = code.split('-');
    
    if (parts.length !== 4 || parts[0] !== 'PB') {
      return null;
    }
    
    return {
      tenantCode: parts[1],
      siteCode: parts[2],
      sequenceNumber: parts[3]
    };
  }

  /**
   * Génère des exemples de codes pour différents scénarios
   */
  static getExamples(): string[] {
    return [
      'PB-PESACORE-ABJ-001', // Pesacore - Abidjan - Pont 1
      'PB-PESACORE-ABJ-002', // Pesacore - Abidjan - Pont 2
      'PB-PESACORE-SAN-001', // Pesacore - San Pedro - Pont 1
      'PB-PESACORE-BOU-001', // Pesacore - Bouake - Pont 1
      'PB-CCI-ABJ-001', // Chambre de Commerce - Abidjan - Pont 1
      'PB-CCI-YAM-001'  // Chambre de Commerce - Yamoussoukro - Pont 1
    ];
  }
}

export default PontBasculeCodeGenerator;
