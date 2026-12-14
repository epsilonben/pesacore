import React from 'react';
import { useNavigate } from 'react-router-dom';
import LotCreateForm from '@/components/traceability/LotCreateForm';

const NouveauLotPage: React.FC = () => {
  const navigate = useNavigate();

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold text-core-navy tracking-tight">Nouveau lot</h1>
      <LotCreateForm
        onCancel={() => navigate('/lots')}
        onCreated={(lot) => navigate(`/lots/${lot.id}`)}
      />
    </div>
  );
};

export default NouveauLotPage;
