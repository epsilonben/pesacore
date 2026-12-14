import React from 'react';

const Footer: React.FC = () => {
  return (
    <footer className="bg-core-navy text-white py-8 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col md:flex-row justify-between items-center">
          {/* Logo Pesacore (dark mode) */}
          <div className="flex items-center mb-4 md:mb-0">
            <img
              src="/images/logo-pesacore-dark-sf.png"
              alt="Logo Pesacore"
              className="h-10 w-auto mr-4"
              onError={(e) => {
                const img = e.currentTarget;
                if (img.dataset.fallbackApplied === '1') return;
                img.dataset.fallbackApplied = '1';
                img.src = '/images/logo-pesacore-dark.png';
              }}
            />
            <div>
              <h3 className="text-lg font-bold tracking-wide">
                <span className="text-light-mist">PESA</span><span className="text-signal-teal">CORE</span>
              </h3>
              <p className="text-sm text-gray-300">Pesées · Stocks · Traçabilité</p>
            </div>
          </div>

          {/* Informations de contact */}
          <div className="text-center md:text-right">
            <p className="text-sm text-gray-300 mb-2">
              © {new Date().getFullYear()} Pesacore
            </p>
            <p className="text-xs text-gray-400">
              Plateforme de Gestion des Pesées - Tous droits réservés
            </p>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
