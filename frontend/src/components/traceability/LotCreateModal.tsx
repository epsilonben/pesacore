import React, { Fragment } from 'react';
import { Dialog, Transition } from '@headlessui/react';
import { XMarkIcon } from '@heroicons/react/24/outline';
import LotCreateForm from '@/components/traceability/LotCreateForm';
import type { Lot, TypeOperation } from '@/services/lotService';

type Props = {
  open: boolean;
  onClose: () => void;
  lockedTypeOperation?: TypeOperation | string;
  pathId?: string;
  onCreated: (lot: Lot) => void | Promise<void>;
};

const LotCreateModal: React.FC<Props> = ({
  open,
  onClose,
  lockedTypeOperation,
  pathId,
  onCreated,
}) => {
  return (
    <Transition appear show={open} as={Fragment}>
      <Dialog as="div" className="relative z-[80]" onClose={onClose}>
        <Transition.Child
          as={Fragment}
          enter="ease-out duration-200"
          enterFrom="opacity-0"
          enterTo="opacity-100"
          leave="ease-in duration-150"
          leaveFrom="opacity-100"
          leaveTo="opacity-0"
        >
          <div className="fixed inset-0 bg-core-navy/40" />
        </Transition.Child>

        <div className="fixed inset-0 overflow-y-auto">
          <div className="flex min-h-full items-start justify-center p-4 sm:p-6">
            <Transition.Child
              as={Fragment}
              enter="ease-out duration-200"
              enterFrom="opacity-0 translate-y-2"
              enterTo="opacity-100 translate-y-0"
              leave="ease-in duration-150"
              leaveFrom="opacity-100 translate-y-0"
              leaveTo="opacity-0 translate-y-2"
            >
              <Dialog.Panel className="w-full max-w-4xl transform overflow-hidden rounded-2xl bg-slate-50 text-left shadow-xl transition-all">
                <div className="flex items-center justify-between border-b border-slate-200 bg-white px-5 py-4">
                  <Dialog.Title className="text-lg font-semibold text-core-navy">
                    Nouveau lot
                  </Dialog.Title>
                  <button
                    type="button"
                    onClick={onClose}
                    className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
                    aria-label="Fermer"
                  >
                    <XMarkIcon className="h-5 w-5" />
                  </button>
                </div>
                <div className="max-h-[min(80vh,720px)] overflow-y-auto px-5 py-4">
                  <LotCreateForm
                    lockedTypeOperation={lockedTypeOperation}
                    pathId={pathId}
                    submitLabel="Créer et continuer"
                    onCancel={onClose}
                    onCreated={async (lot) => {
                      await onCreated(lot);
                      onClose();
                    }}
                  />
                </div>
              </Dialog.Panel>
            </Transition.Child>
          </div>
        </div>
      </Dialog>
    </Transition>
  );
};

export default LotCreateModal;
