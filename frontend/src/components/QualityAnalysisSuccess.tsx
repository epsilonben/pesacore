import React from 'react';

interface QualityAnalysisSuccessProps {
  qualityDecision: 'ACCEPTE' | 'ACCEPTE_RESERVE' | 'REFUSE';
  onContinue: () => void;
  onFinish: () => void;
  className?: string;
}

const QualityAnalysisSuccess: React.FC<QualityAnalysisSuccessProps> = ({
  qualityDecision,
  onContinue,
  onFinish,
  className = ''
}) => {
  const info =
    qualityDecision === 'ACCEPTE'
      ? { title: 'Accepté', icon: 'fas fa-check-circle', color: 'text-green-600', bg: 'bg-green-100' }
      : qualityDecision === 'ACCEPTE_RESERVE'
        ? { title: 'Accepté avec réserve', icon: 'fas fa-exclamation-triangle', color: 'text-amber-600', bg: 'bg-amber-100' }
        : { title: 'Refusé', icon: 'fas fa-times-circle', color: 'text-red-600', bg: 'bg-red-100' };

  return (
    <div className={`text-center p-2 ${className}`}>
      <div className={`mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full ${info.bg}`}>
        <i className={`${info.icon} text-xl ${info.color}`} />
      </div>
      <h2 className={`text-lg font-semibold ${info.color}`}>{info.title}</h2>
      <p className="mt-1 text-sm text-slate-600">Analyse qualité enregistrée</p>

      <div className="mt-5 flex gap-2 justify-center">
        {qualityDecision !== 'REFUSE' && (
          <button
            type="button"
            onClick={onContinue}
            className="flex-1 px-3 py-2 rounded-lg bg-signal-teal text-white hover:bg-signal-teal-dark text-sm font-medium"
          >
            Continuer
          </button>
        )}
        <button
          type="button"
          onClick={onFinish}
          className={`flex-1 px-3 py-2 rounded-lg text-sm font-medium text-white ${
            qualityDecision === 'REFUSE'
              ? 'bg-red-600 hover:bg-red-700'
              : 'bg-slate-600 hover:bg-slate-700'
          }`}
        >
          {qualityDecision === 'REFUSE' ? 'Terminer' : 'Tableau de bord'}
        </button>
      </div>
    </div>
  );
};

export default QualityAnalysisSuccess;
