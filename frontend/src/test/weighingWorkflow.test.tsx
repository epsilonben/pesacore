import '@testing-library/jest-dom';

declare global {
  const describe: any;
  const it: any;
  const test: any;
  const expect: any;
  const beforeEach: any;
  const afterEach: any;
  const beforeAll: any;
  const afterAll: any;
  const jest: any;
}
import React from 'react';
// @ts-ignore
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import NouvellePeseePage from '../pages/NouvellePeseePage';

// Mock des services
jest.mock('../services/weighing', () => ({
  __esModule: true,
  default: {
    createPesée: jest.fn(),
    updatePesée: jest.fn(),
    getPeséesEnAttenteTare: jest.fn(),
  },
}));

jest.mock('../hooks/useWeighingWorkflow', () => ({
  __esModule: true,
  default: () => ({
    workflowState: {
      currentStep: 1,
      isCompleted: false,
      isArchived: false,
    },
    formData: {
      typePesee: 'reception',
      produit: '',
      vehicule: '',
      chauffeur: '',
      observations: '',
    },
    isLoading: false,
    error: null,
    saveGrossWeight: jest.fn(),
    saveQualityAnalysis: jest.fn(),
    saveTareWeight: jest.fn(),
    archiveWeighing: jest.fn(),
    goToStep: jest.fn(),
    nextStep: jest.fn(),
    previousStep: jest.fn(),
    updateFormData: jest.fn(),
    resetWorkflow: jest.fn(),
    canProceedToNextStep: jest.fn(() => true),
  }),
}));

// Mock des composants
jest.mock('../components/WeighingStepper', () => ({
  __esModule: true,
  default: ({ steps }: any) => (
    <div data-testid="weighing-stepper">
      {steps.map((step: any) => (
        <div key={step.id} data-testid={`step-${step.id}`}>
          {step.title} - {step.status}
        </div>
      ))}
    </div>
  ),
}));

jest.mock('../components/WeightCapture', () => ({
  __esModule: true,
  default: ({ onWeightCapture, currentWeight }: any) => (
    <div data-testid="weight-capture">
      <button onClick={() => onWeightCapture(15240)}>
        Capturer poids: {currentWeight || 'Aucun'}
      </button>
    </div>
  ),
}));

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('NouvellePeseePage - Workflow de pesée', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('affiche le stepper avec 4 étapes', () => {
    renderWithRouter(<NouvellePeseePage />);
    
    expect(screen.getByTestId('weighing-stepper')).toBeInTheDocument();
    expect(screen.getByTestId('step-1')).toBeInTheDocument();
    expect(screen.getByTestId('step-2')).toBeInTheDocument();
    expect(screen.getByTestId('step-3')).toBeInTheDocument();
    expect(screen.getByTestId('step-4')).toBeInTheDocument();
  });

  test('affiche l\'étape 1 par défaut', () => {
    renderWithRouter(<NouvellePeseePage />);
    
    expect(screen.getByText('Nouvelle pesée - Étape 1/4')).toBeInTheDocument();
    expect(screen.getByText('Étape 1/4')).toBeInTheDocument();
  });

  test('affiche le composant de capture de poids', () => {
    renderWithRouter(<NouvellePeseePage />);
    
    expect(screen.getByTestId('weight-capture')).toBeInTheDocument();
  });

  test('permet la capture du poids brut', async () => {
    renderWithRouter(<NouvellePeseePage />);
    
    const captureButton = screen.getByText(/Capturer poids:/);
    fireEvent.click(captureButton);
    
    await waitFor(() => {
      expect(screen.getByText('Capturer poids: 15240')).toBeInTheDocument();
    });
  });

  test('affiche les onglets de navigation', () => {
    renderWithRouter(<NouvellePeseePage />);
    
    expect(screen.getByText('Nouvelle pesée')).toBeInTheDocument();
    expect(screen.getByText('Pesées en attente')).toBeInTheDocument();
  });

  test('affiche le bouton d\'affichage des données', () => {
    renderWithRouter(<NouvellePeseePage />);
    
    expect(screen.getByText('Afficher données')).toBeInTheDocument();
  });

  test('affiche le poids actuel dans le header', () => {
    renderWithRouter(<NouvellePeseePage />);
    
    expect(screen.getByText('Poids actuel')).toBeInTheDocument();
    expect(screen.getByText('-- kg')).toBeInTheDocument();
  });
});

describe('Workflow de pesée - Navigation', () => {
  test('bouton étape suivante est désactivé si validation échoue', () => {
    // Mock pour simuler une validation qui échoue
    jest.mocked(require('../hooks/useWeighingWorkflow').default).mockReturnValue({
      ...jest.mocked(require('../hooks/useWeighingWorkflow').default)(),
      canProceedToNextStep: jest.fn(() => false),
    });

    renderWithRouter(<NouvellePeseePage />);
    
    const nextButton = screen.getByText('Étape suivante');
    expect(nextButton).toBeDisabled();
  });

  test('bouton étape suivante est activé si validation réussit', () => {
    // Mock pour simuler une validation qui réussit
    jest.mocked(require('../hooks/useWeighingWorkflow').default).mockReturnValue({
      ...jest.mocked(require('../hooks/useWeighingWorkflow').default)(),
      canProceedToNextStep: jest.fn(() => true),
    });

    renderWithRouter(<NouvellePeseePage />);
    
    const nextButton = screen.getByText('Étape suivante');
    expect(nextButton).not.toBeDisabled();
  });
});

describe('Composants de pesée', () => {
  test('WeighingStepper affiche le statut des étapes', () => {
    renderWithRouter(<NouvellePeseePage />);
    
    const stepper = screen.getByTestId('weighing-stepper');
    expect(stepper).toBeInTheDocument();
    
    // Vérifier que les étapes sont affichées
    expect(screen.getByText(/Pesée brut - active/)).toBeInTheDocument();
    expect(screen.getByText(/Analyse qualité - pending/)).toBeInTheDocument();
    expect(screen.getByText(/Pesée tare - pending/)).toBeInTheDocument();
    expect(screen.getByText(/Ticket final - pending/)).toBeInTheDocument();
  });

  test('WeightCapture permet la capture du poids', async () => {
    renderWithRouter(<NouvellePeseePage />);
    
    const weightCapture = screen.getByTestId('weight-capture');
    expect(weightCapture).toBeInTheDocument();
    
    const captureButton = screen.getByText(/Capturer poids:/);
    fireEvent.click(captureButton);
    
    await waitFor(() => {
      expect(screen.getByText('Capturer poids: 15240')).toBeInTheDocument();
    });
  });
});

describe('Gestion des erreurs', () => {
  test('affiche les erreurs du workflow', () => {
    // Mock pour simuler une erreur
    jest.mocked(require('../hooks/useWeighingWorkflow').default).mockReturnValue({
      ...jest.mocked(require('../hooks/useWeighingWorkflow').default)(),
      error: 'Erreur de validation du poids',
    });

    renderWithRouter(<NouvellePeseePage />);
    
    expect(screen.getByText('Erreur de validation du poids')).toBeInTheDocument();
  });
});

describe('Responsive design', () => {
  test('layout s\'adapte aux différentes tailles d\'écran', () => {
    renderWithRouter(<NouvellePeseePage />);
    
    // Vérifier que la grille responsive est présente
    const mainContainer = screen.getByText('Nouvelle pesée - Étape 1/4').closest('.lg\\:col-span-2');
    expect(mainContainer).toBeInTheDocument();
    
    const sidebar = screen.getByText('Pesées récentes').closest('.space-y-6');
    expect(sidebar).toBeInTheDocument();
  });
});
