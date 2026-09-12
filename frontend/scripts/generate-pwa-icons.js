const fs = require('fs');
const path = require('path');

// Script simple pour créer des icônes PWA basiques
// En production, vous devriez utiliser des outils comme PWA Builder ou des générateurs d'icônes

const sizes = [192, 512];
const publicDir = path.join(__dirname, '../public');

// Créer des icônes PWA basiques (carrés colorés avec le texte "PB")
sizes.forEach(size => {
  const svgContent = `
<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" xmlns="http://www.w3.org/2000/svg">
  <rect width="${size}" height="${size}" fill="#13B8A6"/>
  <text x="50%" y="50%" font-family="Arial, sans-serif" font-size="${size * 0.3}" font-weight="bold" fill="white" text-anchor="middle" dominant-baseline="middle">PB</text>
</svg>`;

  fs.writeFileSync(path.join(publicDir, `pwa-${size}x${size}.png`), svgContent);
  console.log(`✅ Icône PWA ${size}x${size} créée`);
});

// Créer aussi les icônes pour le manifest
const manifestSizes = [192, 512];
manifestSizes.forEach(size => {
  const svgContent = `
<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" xmlns="http://www.w3.org/2000/svg">
  <rect width="${size}" height="${size}" fill="#13B8A6"/>
  <text x="50%" y="50%" font-family="Arial, sans-serif" font-size="${size * 0.3}" font-weight="bold" fill="white" text-anchor="middle" dominant-baseline="middle">PB</text>
</svg>`;

  fs.writeFileSync(path.join(publicDir, `pwa-${size}x${size}.png`), svgContent);
});

console.log('🎉 Icônes PWA générées avec succès !');
