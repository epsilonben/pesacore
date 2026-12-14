import React from 'react';
import SearchableSelect from '@/components/SearchableSelect';
import VehicleInfoSection from '@/components/VehicleInfoSection';
import ClientSupplierSection from '@/components/ClientSupplierSection';
import TransferStickerSection from '@/components/TransferStickerSection';
import OriginSection from '@/components/OriginSection';
import DestinationSection from '@/components/DestinationSection';
import type { WeighingFormData } from '@/hooks/useWeighingWorkflow';
import { OPERATION_TYPE_SELECT_OPTIONS } from '@/constants/operationTypes';

type DestinationSlice = {
  destination: string;
  magasin: string;
  numeroLot: string;
  lotId?: string;
};

type Props = {
  formData: WeighingFormData;
  destinationFormData: DestinationSlice;
  onInputChange: (field: string, value: unknown) => void;
  onDestinationChange: (field: string, value: unknown) => void;
  productOptions: Array<{ value: string; label: string }>;
  conditionnementOptions: Array<{ value: string; label: string }>;
  productsLoading?: boolean;
  conditionnementsLoading?: boolean;
  destinationMode?: 'weighing' | 'lot';
  /** Verrouille le champ Type (ex. type imposé par le parcours) */
  typeDisabled?: boolean;
};

const WeighingIdentityForm: React.FC<Props> = ({
  formData,
  destinationFormData,
  onInputChange,
  onDestinationChange,
  productOptions,
  conditionnementOptions,
  productsLoading,
  conditionnementsLoading,
  destinationMode = 'weighing',
  typeDisabled = false,
}) => (
  <div className="space-y-4">
    <div className="rounded-xl border border-slate-200 bg-white p-4">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <SearchableSelect
          value={formData.typePesee}
          onChange={(value) => onInputChange('typePesee', value)}
          options={OPERATION_TYPE_SELECT_OPTIONS.map(({ value, label }) => ({ value, label }))}
          placeholder="Sélectionner le type"
          label="Type *"
          className="w-full"
          disabled={typeDisabled}
        />
        <div>
          <SearchableSelect
            value={formData.produit}
            onChange={(value) => onInputChange('produit', value)}
            options={productOptions}
            placeholder={productsLoading ? 'Chargement...' : 'Sélectionner un produit'}
            label="Produit *"
            className="w-full"
            disabled={productsLoading}
          />
        </div>
        <div>
          <SearchableSelect
            value={formData.conditionnement}
            onChange={(value) => onInputChange('conditionnement', value)}
            options={conditionnementOptions}
            placeholder={conditionnementsLoading ? 'Chargement...' : 'Sélectionner un conditionnement'}
            label="Conditionnement *"
            className="w-full"
            disabled={conditionnementsLoading}
          />
        </div>
      </div>
    </div>

    <div className="flex flex-col lg:flex-row gap-4">
      <div className="w-full lg:w-[65%] space-y-4">
        <div className="rounded-xl border border-orange-200 bg-gradient-to-r from-orange-50 to-amber-50 p-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <VehicleInfoSection
              formData={{
                vehicule: formData.vehicule,
                remorque: formData.remorque,
                transporteur: formData.transporteur,
                chauffeur: formData.chauffeur,
                convoyeur: formData.convoyeur,
              }}
              onInputChange={onInputChange}
            />
            <ClientSupplierSection
              formData={{
                client: formData.client,
                fournisseur: formData.fournisseur,
                exportateur: formData.exportateur,
              }}
              onInputChange={onInputChange}
            />
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-3">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Nb de sacs déclarés *</label>
                <input
                  type="number"
                  min="0"
                  step="1"
                  value={formData.nbSacsDeclares || ''}
                  onChange={(e) => onInputChange('nbSacsDeclares', parseInt(e.target.value, 10) || 0)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                  placeholder="Nombre de sacs déclarés"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Poids déclarés (kg) *</label>
                <input
                  type="number"
                  min="0"
                  step="0.01"
                  value={formData.poidsDeclares || ''}
                  onChange={(e) => onInputChange('poidsDeclares', parseFloat(e.target.value) || 0)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-signal-teal focus:border-transparent"
                  placeholder="Poids déclaré en kg"
                />
              </div>
            </div>
            <TransferStickerSection
              formData={{
                numeroTransfert: formData.numeroTransfert,
                sticker: formData.sticker,
              }}
              onInputChange={onInputChange}
            />
          </div>
        </div>
      </div>

      <div className="w-full lg:w-[35%] space-y-4">
        <OriginSection
          formData={{
            provenance: formData.provenance,
            connaissement: formData.connaissement,
          }}
          onInputChange={onInputChange}
        />
        <DestinationSection
          mode={destinationMode}
          formData={{
            destination: destinationFormData.destination,
            magasin: destinationFormData.magasin,
            numeroLot: destinationFormData.numeroLot,
            lotId: destinationFormData.lotId,
          }}
          onInputChange={onDestinationChange}
        />
      </div>
    </div>
  </div>
);

export default WeighingIdentityForm;
