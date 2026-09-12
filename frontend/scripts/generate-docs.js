#!/usr/bin/env node

/**
 * Script de génération automatique de documentation
 * Pesacore - Frontend
 */

import fs from 'fs';
import path from 'path';
import { execSync } from 'child_process';

// Configuration
const CONFIG = {
  srcDir: './src',
  docsDir: './docs',
  outputDir: './docs/generated',
  excludePatterns: [
    '**/*.test.ts',
    '**/*.test.tsx',
    '**/*.spec.ts',
    '**/*.spec.tsx',
    '**/__tests__/**',
    '**/node_modules/**'
  ]
};

// Types pour la documentation
interface ComponentDoc {
  name: string;
  file: string;
  props?: string[];
  description?: string;
  examples?: string[];
}

interface ServiceDoc {
  name: string;
  file: string;
  methods: string[];
  description?: string;
}

interface HookDoc {
  name: string;
  file: string;
  returns: string[];
  description?: string;
}

class DocumentationGenerator {
  private components: ComponentDoc[] = [];
  private services: ServiceDoc[] = [];
  private hooks: HookDoc[] = [];

  constructor() {
    this.ensureOutputDir();
  }

  private ensureOutputDir(): void {
    if (!fs.existsSync(CONFIG.outputDir)) {
      fs.mkdirSync(CONFIG.outputDir, { recursive: true });
    }
  }

  /**
   * Génère la documentation complète
   */
  async generate(): Promise<void> {
    console.log('🚀 Génération de la documentation...');

    try {
      // Analyser les composants
      await this.analyzeComponents();
      
      // Analyser les services
      await this.analyzeServices();
      
      // Analyser les hooks
      await this.analyzeHooks();
      
      // Générer les fichiers de documentation
      await this.generateComponentDocs();
      await this.generateServiceDocs();
      await this.generateHookDocs();
      
      // Générer l'index
      await this.generateIndex();
      
      console.log('✅ Documentation générée avec succès!');
      
    } catch (error) {
      console.error('❌ Erreur lors de la génération:', error);
      process.exit(1);
    }
  }

  /**
   * Analyse les composants React
   */
  private async analyzeComponents(): Promise<void> {
    console.log('📦 Analyse des composants...');
    
    const componentsDir = path.join(CONFIG.srcDir, 'components');
    const files = this.getFiles(componentsDir, ['.tsx']);
    
    for (const file of files) {
      const content = fs.readFileSync(file, 'utf-8');
      const componentName = this.extractComponentName(content);
      
      if (componentName) {
        this.components.push({
          name: componentName,
          file: path.relative(CONFIG.srcDir, file),
          props: this.extractProps(content),
          description: this.extractDescription(content)
        });
      }
    }
    
    console.log(`   Trouvé ${this.components.length} composants`);
  }

  /**
   * Analyse les services
   */
  private async analyzeServices(): Promise<void> {
    console.log('⚙️ Analyse des services...');
    
    const servicesDir = path.join(CONFIG.srcDir, 'services');
    const files = this.getFiles(servicesDir, ['.ts']);
    
    for (const file of files) {
      const content = fs.readFileSync(file, 'utf-8');
      const serviceName = this.extractServiceName(content);
      
      if (serviceName) {
        this.services.push({
          name: serviceName,
          file: path.relative(CONFIG.srcDir, file),
          methods: this.extractMethods(content),
          description: this.extractDescription(content)
        });
      }
    }
    
    console.log(`   Trouvé ${this.services.length} services`);
  }

  /**
   * Analyse les hooks
   */
  private async analyzeHooks(): Promise<void> {
    console.log('🎣 Analyse des hooks...');
    
    const hooksDir = path.join(CONFIG.srcDir, 'hooks');
    const files = this.getFiles(hooksDir, ['.ts']);
    
    for (const file of files) {
      const content = fs.readFileSync(file, 'utf-8');
      const hookName = this.extractHookName(content);
      
      if (hookName) {
        this.hooks.push({
          name: hookName,
          file: path.relative(CONFIG.srcDir, file),
          returns: this.extractReturns(content),
          description: this.extractDescription(content)
        });
      }
    }
    
    console.log(`   Trouvé ${this.hooks.length} hooks`);
  }

  /**
   * Génère la documentation des composants
   */
  private async generateComponentDocs(): Promise<void> {
    const outputFile = path.join(CONFIG.outputDir, 'COMPONENTS_AUTO.md');
    let content = '# 🎨 Composants - Documentation Automatique\n\n';
    content += '*Généré automatiquement le ' + new Date().toLocaleString() + '*\n\n';

    for (const component of this.components) {
      content += `## ${component.name}\n\n`;
      
      if (component.description) {
        content += `${component.description}\n\n`;
      }
      
      content += `**Fichier:** \`${component.file}\`\n\n`;
      
      if (component.props && component.props.length > 0) {
        content += `**Props:**\n`;
        for (const prop of component.props) {
          content += `- \`${prop}\`\n`;
        }
        content += '\n';
      }
      
      content += '---\n\n';
    }

    fs.writeFileSync(outputFile, content);
    console.log('   📄 Documentation des composants générée');
  }

  /**
   * Génère la documentation des services
   */
  private async generateServiceDocs(): Promise<void> {
    const outputFile = path.join(CONFIG.outputDir, 'SERVICES_AUTO.md');
    let content = '# ⚙️ Services - Documentation Automatique\n\n';
    content += '*Généré automatiquement le ' + new Date().toLocaleString() + '*\n\n';

    for (const service of this.services) {
      content += `## ${service.name}\n\n`;
      
      if (service.description) {
        content += `${service.description}\n\n`;
      }
      
      content += `**Fichier:** \`${service.file}\`\n\n`;
      
      if (service.methods && service.methods.length > 0) {
        content += `**Méthodes:**\n`;
        for (const method of service.methods) {
          content += `- \`${method}\`\n`;
        }
        content += '\n';
      }
      
      content += '---\n\n';
    }

    fs.writeFileSync(outputFile, content);
    console.log('   📄 Documentation des services générée');
  }

  /**
   * Génère la documentation des hooks
   */
  private async generateHookDocs(): Promise<void> {
    const outputFile = path.join(CONFIG.outputDir, 'HOOKS_AUTO.md');
    let content = '# 🎣 Hooks - Documentation Automatique\n\n';
    content += '*Généré automatiquement le ' + new Date().toLocaleString() + '*\n\n';

    for (const hook of this.hooks) {
      content += `## ${hook.name}\n\n`;
      
      if (hook.description) {
        content += `${hook.description}\n\n`;
      }
      
      content += `**Fichier:** \`${hook.file}\`\n\n`;
      
      if (hook.returns && hook.returns.length > 0) {
        content += `**Retourne:**\n`;
        for (const ret of hook.returns) {
          content += `- \`${ret}\`\n`;
        }
        content += '\n';
      }
      
      content += '---\n\n';
    }

    fs.writeFileSync(outputFile, content);
    console.log('   📄 Documentation des hooks générée');
  }

  /**
   * Génère l'index de la documentation
   */
  private async generateIndex(): Promise<void> {
    const outputFile = path.join(CONFIG.outputDir, 'INDEX_AUTO.md');
    let content = '# 📚 Index de la Documentation Automatique\n\n';
    content += '*Généré automatiquement le ' + new Date().toLocaleString() + '*\n\n';

    content += `## 📊 Statistiques\n\n`;
    content += `- **Composants:** ${this.components.length}\n`;
    content += `- **Services:** ${this.services.length}\n`;
    content += `- **Hooks:** ${this.hooks.length}\n\n`;

    content += `## 📁 Fichiers Générés\n\n`;
    content += `- [Composants](./COMPONENTS_AUTO.md)\n`;
    content += `- [Services](./SERVICES_AUTO.md)\n`;
    content += `- [Hooks](./HOOKS_AUTO.md)\n\n`;

    content += `## 🔗 Liens Utiles\n\n`;
    content += `- [Documentation Manuelle](../README.md)\n`;
    content += `- [Guide Développeur](../DEVELOPER_GUIDE.md)\n`;
    content += `- [API Reference](../API_REFERENCE.md)\n\n`;

    fs.writeFileSync(outputFile, content);
    console.log('   📄 Index généré');
  }

  // Méthodes utilitaires
  private getFiles(dir: string, extensions: string[]): string[] {
    const files: string[] = [];
    
    if (!fs.existsSync(dir)) {
      return files;
    }
    
    const items = fs.readdirSync(dir);
    
    for (const item of items) {
      const fullPath = path.join(dir, item);
      const stat = fs.statSync(fullPath);
      
      if (stat.isDirectory()) {
        files.push(...this.getFiles(fullPath, extensions));
      } else if (extensions.some(ext => item.endsWith(ext))) {
        files.push(fullPath);
      }
    }
    
    return files;
  }

  private extractComponentName(content: string): string | null {
    const match = content.match(/export\s+(?:const|function)\s+(\w+)/);
    return match ? match[1] : null;
  }

  private extractServiceName(content: string): string | null {
    const match = content.match(/class\s+(\w+)/);
    return match ? match[1] : null;
  }

  private extractHookName(content: string): string | null {
    const match = content.match(/export\s+const\s+(use\w+)/);
    return match ? match[1] : null;
  }

  private extractProps(content: string): string[] {
    const props: string[] = [];
    const interfaceMatch = content.match(/interface\s+\w+Props\s*\{([^}]+)\}/s);
    
    if (interfaceMatch) {
      const propsContent = interfaceMatch[1];
      const propMatches = propsContent.matchAll(/(\w+)(\?)?\s*:\s*([^;]+)/g);
      
      for (const match of propMatches) {
        const propName = match[1];
        const optional = match[2] ? '?' : '';
        const type = match[3].trim();
        props.push(`${propName}${optional}: ${type}`);
      }
    }
    
    return props;
  }

  private extractMethods(content: string): string[] {
    const methods: string[] = [];
    const methodMatches = content.matchAll(/(\w+)\s*\([^)]*\)\s*:\s*([^{]+)/g);
    
    for (const match of methodMatches) {
      const methodName = match[1];
      const returnType = match[2].trim();
      methods.push(`${methodName}(): ${returnType}`);
    }
    
    return methods;
  }

  private extractReturns(content: string): string[] {
    const returns: string[] = [];
    const interfaceMatch = content.match(/interface\s+Use\w+Return\s*\{([^}]+)\}/s);
    
    if (interfaceMatch) {
      const returnsContent = interfaceMatch[1];
      const returnMatches = returnsContent.matchAll(/(\w+)\s*:\s*([^;]+)/g);
      
      for (const match of returnMatches) {
        const returnName = match[1];
        const returnType = match[2].trim();
        returns.push(`${returnName}: ${returnType}`);
      }
    }
    
    return returns;
  }

  private extractDescription(content: string): string | null {
    const match = content.match(/\/\*\*\s*\n\s*\*\s*(.+?)\s*\n\s*\*\//s);
    return match ? match[1].trim() : null;
  }
}

// Exécution du script
if (require.main === module) {
  const generator = new DocumentationGenerator();
  generator.generate().catch(console.error);
}

export default DocumentationGenerator;
