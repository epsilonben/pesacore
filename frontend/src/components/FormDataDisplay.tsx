import React from 'react';

interface FormDataDisplayProps {
  formData: any;
  isVisible: boolean;
}

const FormDataDisplay: React.FC<FormDataDisplayProps> = ({ formData, isVisible }) => {
  if (!isVisible) return null;

  return (
    <div className="fixed bottom-4 right-4 bg-white border border-gray-300 rounded-lg shadow-lg p-4 max-w-md max-h-96 overflow-y-auto z-50">
      <h4 className="font-medium text-gray-900 mb-2 text-sm">Données du formulaire</h4>
      <pre className="text-xs text-gray-600 whitespace-pre-wrap">
        {JSON.stringify(formData, null, 2)}
      </pre>
    </div>
  );
};

export default FormDataDisplay;
