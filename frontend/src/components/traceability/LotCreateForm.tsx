import React, { useEffect, useState } from 'react';
import weighingService from '@/services/weighing';
import lotService, { Lot, TypeOperation } from '@/services/lotService';
import WeighingIdentityForm from '@/components/weighing/WeighingIdentityForm';
import type { WeighingFormData } from '@/hooks/useWeighingWorkflow';
import { Produit } from '@/types';
import { useTenant } from '@/contexts/TenantContext';
import {
  isClientRequiredType,
  isSupplierRequiredType,
  operationToTypePesee,
  typePeseeToOperation,
} from '@/constants/operationTypes';
import {
  ErrorBanner,
  btnPrimary,
  btnSecondary,
  traceabilityApiError,
} from '@/components/traceability/TraceabilityUi';

const emptyForm = (typePesee = 'reception'): WeighingFormData => ({
  typePesee,
  produit: '',
  conditionnement: '',
  vehicule: '',
  remorque: '',
  transporteur: '',
  chauffeur: '',
  convoyeur: '',
  provenance: '',
  connaissement: '',
  destination: '',
  magasin: '',
  numeroLot: '',
  lotId: '',
  client: '',
  fournisseur: '',
  exportateur: '',
  numeroTransfert: '',
  sticker: '',
  nbSacsDeclares: 0,
  poidsDeclares: 0,
  nbSacsSains: 0,
  nbSacsRecond: 0,
  nbSacsHumides: 0,
  nbSacsDechires: 0,
  nbSacsRejetes: 0,
  nbSacsAcceptes: 0,
  poidsAcceptes: 0,
  refractionHum: 0,
  refractionQlt: 0,
  observations: '',
});

export type LotCreateFormProps = {
  lockedTypeOperation?: TypeOperation | string;
  pathId?: string;
  submitLabel?: string;
  cancelLabel?: string;
  onCancel?: () => void;
  onCreated: (lot: Lot) => void | Promise<void>;
};

const LotCreateForm: React.FC<LotCreateFormProps> = ({
  lockedTypeOperation,
  pathId,
  submitLabel = 'Créer le lot',
  cancelLabel = 'Annuler',
  onCancel,
  onCreated,
}) => {
  const { activeSite } = useTenant();
  const [formData, setFormData] = useState<WeighingFormData>(() =>
    emptyForm(operationToTypePesee(lockedTypeOperation))
  );
  const [destinationFormData, setDestinationFormData] = useState({
    destination: '',
    magasin: '',
    numeroLot: '',
    lotId: '',
  });
  const [products, setProducts] = useState<Produit[]>([]);
  const [productsLoading, setProductsLoading] = useState(false);
  const [conditionnements, setConditionnements] = useState<any[]>([]);
  const [conditionnementsLoading, setConditionnementsLoading] = useState(false);
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!lockedTypeOperation) return;
    const typePesee = operationToTypePesee(lockedTypeOperation);
    setFormData((prev) => ({ ...prev, typePesee }));
  }, [lockedTypeOperation]);

  useEffect(() => {
    (async () => {
      try {
        setProductsLoading(true);
        const response = await weighingService.getProduits();
        setProducts(response.results || []);
      } catch {
        setProducts([]);
      } finally {
        setProductsLoading(false);
      }
    })();
    (async () => {
      try {
        setConditionnementsLoading(true);
        const response = await weighingService.getConditionnements({
          page_size: 100,
          statut: 'ACTIF',
        });
        setConditionnements(response.results || []);
      } catch {
        setConditionnements([]);
      } finally {
        setConditionnementsLoading(false);
      }
    })();
  }, []);

  const handleInputChange = (field: string, value: unknown) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const handleDestinationChange = (field: string, value: unknown) => {
    setDestinationFormData((prev) => ({ ...prev, [field]: value }));
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const validate = (): string | null => {
    if (!formData.typePesee) return 'Le type est obligatoire.';
    if (!formData.produit) return 'Le produit est obligatoire.';
    if (!formData.conditionnement) return 'Le conditionnement est obligatoire.';
    if (!formData.vehicule) return 'Le véhicule est obligatoire.';
    if (!formData.transporteur) return 'Le transporteur est obligatoire.';
    if (!formData.chauffeur) return 'Le chauffeur est obligatoire.';
    if (isClientRequiredType(formData.typePesee) && !formData.client) {
      return 'Le client est obligatoire.';
    }
    if (isSupplierRequiredType(formData.typePesee) && !formData.fournisseur) {
      return 'Le fournisseur est obligatoire.';
    }
    if (!formData.provenance?.trim()) return 'La provenance est obligatoire.';
    if (!destinationFormData.destination?.trim()) return 'La destination est obligatoire.';
    if (!destinationFormData.magasin) return 'Le magasin est obligatoire.';
    if (!formData.nbSacsDeclares) return 'Le nombre de sacs déclarés est obligatoire.';
    if (!formData.poidsDeclares) return 'Le poids déclaré est obligatoire.';
    if (!activeSite?.id) {
      return 'Aucun site actif. Sélectionnez un site dans le bandeau.';
    }
    return null;
  };

  const handleSubmit = async () => {
    const msg = validate();
    if (msg) {
      setError(msg);
      return;
    }
    setError('');
    setSaving(true);
    try {
      const typeOperation = typePeseeToOperation(formData.typePesee);
      const lot = await lotService.createLot({
        produit_id: Number(formData.produit),
        fournisseur_id: formData.fournisseur ? Number(formData.fournisseur) : null,
        provenance: formData.provenance,
        quantite_initiale_kg: formData.poidsDeclares,
        type_operation: typeOperation,
        ...(pathId ? { path_id: pathId } : {}),
        ouverture: {
          type_pesee: formData.typePesee,
          conditionnement_id: formData.conditionnement
            ? Number(formData.conditionnement)
            : null,
          vehicule: formData.vehicule,
          remorque: formData.remorque,
          transporteur_id: formData.transporteur || null,
          chauffeur_id: formData.chauffeur || null,
          convoyeur: formData.convoyeur,
          client_id: formData.client || null,
          exportateur_id: formData.exportateur || null,
          connaissement: formData.connaissement,
          destination: destinationFormData.destination,
          magasin_id: destinationFormData.magasin
            ? Number(destinationFormData.magasin)
            : null,
          numero_transfert: formData.numeroTransfert,
          sticker: formData.sticker,
          nb_sacs_declares: formData.nbSacsDeclares,
          poids_declares: formData.poidsDeclares,
        },
      });
      await onCreated(lot);
    } catch (e: unknown) {
      setError(traceabilityApiError(e, 'Création du lot impossible'));
    } finally {
      setSaving(false);
    }
  };

  const productOptions = products.map((product) => ({
    value: product.id.toString(),
    label: `${product.nom} - ${product.type_display || product.type || ''}`,
  }));
  const conditionnementOptions = conditionnements.map((c) => ({
    value: c.id.toString(),
    label: `${c.nom} - ${c.poids || ''}kg`,
  }));

  return (
    <div className="space-y-4">
      {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}

      <WeighingIdentityForm
        formData={formData}
        destinationFormData={destinationFormData}
        onInputChange={handleInputChange}
        onDestinationChange={handleDestinationChange}
        productOptions={productOptions}
        conditionnementOptions={conditionnementOptions}
        productsLoading={productsLoading}
        conditionnementsLoading={conditionnementsLoading}
        destinationMode="lot"
        typeDisabled={!!lockedTypeOperation}
      />

      <div className="flex flex-wrap justify-between gap-3 pt-1">
        {onCancel ? (
          <button type="button" className={btnSecondary} onClick={onCancel} disabled={saving}>
            {cancelLabel}
          </button>
        ) : (
          <span />
        )}
        <button type="button" className={btnPrimary} disabled={saving} onClick={handleSubmit}>
          {saving ? 'Enregistrement…' : submitLabel}
        </button>
      </div>
    </div>
  );
};

export default LotCreateForm;
