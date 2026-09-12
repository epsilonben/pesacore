import React, { useState, useEffect } from 'react';
import { ChevronDownIcon, MagnifyingGlassIcon } from '@heroicons/react/24/outline';
import weighingService from '@/services/weighing';
import { Produit } from '@/types/weighing';

interface ProductSelectProps {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  className?: string;
  disabled?: boolean;
}

const ProductSelect: React.FC<ProductSelectProps> = ({
  value,
  onChange,
  placeholder = "Sélectionner un produit",
  className = "",
  disabled = false
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const [products, setProducts] = useState<Produit[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    loadProducts();
  }, []);

  const loadProducts = async () => {
    setLoading(true);
    try {
      const response = await weighingService.getProduits();
      if (response.results) {
        setProducts(response.results);
      }
    } catch (error) {
      console.error('Erreur lors du chargement des produits:', error);
    } finally {
      setLoading(false);
    }
  };

  const selectedProduct = products.find(p => p.id.toString() === value);

  const filteredProducts = products.filter(product =>
    product.nom.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (product.type && product.type.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  const handleSelect = (productId: string) => {
    onChange(productId);
    setIsOpen(false);
    setSearchTerm('');
  };

  const getTypeDisplay = (type: string) => {
    const types: { [key: string]: string } = {
      'cereales': 'Céréales',
      'legumes': 'Légumes',
      'fruits': 'Fruits',
      'autres': 'Autres'
    };
    return types[type] || type;
  };

  return (
    <div className={`relative ${className}`}>
      <button
        type="button"
        onClick={() => !disabled && setIsOpen(!isOpen)}
        disabled={disabled}
        className={`relative w-full bg-white border border-gray-300 rounded-lg px-3 py-2 text-left cursor-pointer focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent ${
          disabled ? 'bg-gray-100 cursor-not-allowed' : 'hover:border-gray-400'
        }`}
      >
        <span className={`block truncate ${selectedProduct ? 'text-gray-900' : 'text-gray-500'}`}>
          {selectedProduct ? (
            <div>
              <div className="font-medium">{selectedProduct.nom}</div>
              <div className="text-sm text-gray-500">
                {selectedProduct.type ? getTypeDisplay(selectedProduct.type) : 'N/A'} - {selectedProduct.poids_moyen}kg
              </div>
            </div>
          ) : (
            placeholder
          )}
        </span>
        <span className="absolute inset-y-0 right-0 flex items-center pr-2">
          <ChevronDownIcon className="h-5 w-5 text-gray-400" />
        </span>
      </button>

      {isOpen && (
        <div className="absolute z-10 w-full mt-1 bg-white border border-gray-300 rounded-lg shadow-lg">
          {/* Barre de recherche */}
          <div className="p-2 border-b border-gray-200">
            <div className="relative">
              <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <input
                type="text"
                placeholder="Rechercher un produit..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent text-sm"
                autoFocus
              />
            </div>
          </div>

          {/* Liste des produits */}
          <div className="max-h-60 overflow-auto">
            {loading ? (
              <div className="p-4 text-center text-gray-500">
                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-orange-500 mx-auto"></div>
                <p className="mt-2">Chargement...</p>
              </div>
            ) : filteredProducts.length === 0 ? (
              <div className="p-4 text-center text-gray-500">
                {searchTerm ? 'Aucun produit trouvé' : 'Aucun produit disponible'}
              </div>
            ) : (
              filteredProducts.map((product) => (
                <button
                  key={product.id}
                  onClick={() => handleSelect(product.id.toString())}
                  className="w-full text-left px-3 py-2 hover:bg-orange-50 focus:bg-orange-50 focus:outline-none"
                >
                  <div className="font-medium text-gray-900">{product.nom}</div>
                  <div className="text-sm text-gray-500">
                    {product.type ? getTypeDisplay(product.type) : 'N/A'} - {product.poids_moyen}kg
                    {product.conditionnement && ` - ${product.conditionnement}`}
                  </div>
                </button>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ProductSelect;
