import type { TypeOperation } from '@/services/lotService';

/** Options du champ Type (fiche identité / lot) — une seule source */
export const OPERATION_TYPE_SELECT_OPTIONS: Array<{
  value: string;
  label: string;
  typeOperation: TypeOperation;
}> = [
  { value: 'reception', label: 'Réception', typeOperation: 'RECEPTION' },
  { value: 'transfert', label: 'Transfert', typeOperation: 'TRANSFERT' },
  { value: 'expedition', label: 'Expédition', typeOperation: 'EXPEDITION' },
  { value: 'vente', label: 'Vente', typeOperation: 'VENTE' },
  { value: 'export', label: 'Export', typeOperation: 'EXPORT' },
];

export function typePeseeToOperation(typePesee: string): TypeOperation {
  const found = OPERATION_TYPE_SELECT_OPTIONS.find((o) => o.value === typePesee);
  return found?.typeOperation || 'RECEPTION';
}

export function operationToTypePesee(typeOperation?: string | null): string {
  const found = OPERATION_TYPE_SELECT_OPTIONS.find(
    (o) => o.typeOperation === (typeOperation || 'RECEPTION')
  );
  return found?.value || 'reception';
}

export function isClientRequiredType(typePesee: string): boolean {
  return ['expedition', 'vente', 'export'].includes(typePesee);
}

export function isSupplierRequiredType(typePesee: string): boolean {
  return typePesee === 'reception';
}
