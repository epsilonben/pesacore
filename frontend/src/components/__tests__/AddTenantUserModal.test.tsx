import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import AddTenantUserModal from '../AddTenantUserModal';

// Mock des services
jest.mock('../../services/tenantUserService', () => ({
  getAvailableUsers: jest.fn().mockResolvedValue([
    { id: 1, username: 'testuser', email: 'test@example.com', first_name: 'Test', last_name: 'User' }
  ]),
  addUserToTenant: jest.fn().mockResolvedValue({ success: true })
}));

jest.mock('../../services/users', () => ({
  createUser: jest.fn().mockResolvedValue({ id: '2', username: 'newuser' }),
  selectUser: jest.fn().mockResolvedValue({ id: '1', username: 'testuser' })
}));

describe('AddTenantUserModal', () => {
  const defaultProps = {
    isOpen: true,
    onClose: jest.fn(),
    tenantId: 1,
    tenantName: 'Test Tenant',
    onUserAdded: jest.fn()
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders modal when open', () => {
    render(<AddTenantUserModal {...defaultProps} />);
    
    expect(screen.getByText('Ajouter un utilisateur')).toBeInTheDocument();
    expect(screen.getByText('au tenant Test Tenant')).toBeInTheDocument();
  });

  test('switches between select and create modes', () => {
    render(<AddTenantUserModal {...defaultProps} />);
    
    const createButton = screen.getByText('Créer un utilisateur');
    fireEvent.click(createButton);
    
    expect(screen.getByText('Prénom *')).toBeInTheDocument();
    expect(screen.getByText('Nom *')).toBeInTheDocument();
  });

  test('validates required fields in create mode', async () => {
    render(<AddTenantUserModal {...defaultProps} />);
    
    // Passer en mode création
    fireEvent.click(screen.getByText('Créer un utilisateur'));
    
    // Essayer de soumettre sans remplir les champs
    const submitButton = screen.getByText('Créer et ajouter l\'utilisateur');
    fireEvent.click(submitButton);
    
    // Vérifier que le bouton est désactivé
    expect(submitButton).toBeDisabled();
  });

  test('validates email format', async () => {
    render(<AddTenantUserModal {...defaultProps} />);
    
    // Passer en mode création
    fireEvent.click(screen.getByText('Créer un utilisateur'));
    
    // Saisir un email invalide
    const emailInput = screen.getByLabelText('Email *');
    fireEvent.change(emailInput, { target: { value: 'invalid-email' } });
    
    // Vérifier que l'erreur apparaît
    await waitFor(() => {
      expect(screen.getByText('Format d\'email invalide')).toBeInTheDocument();
    });
  });

  test('validates phone format', async () => {
    render(<AddTenantUserModal {...defaultProps} />);
    
    // Passer en mode création
    fireEvent.click(screen.getByText('Créer un utilisateur'));
    
    // Saisir un téléphone invalide
    const phoneInput = screen.getByLabelText('Téléphone (optionnel)');
    fireEvent.change(phoneInput, { target: { value: '123' } });
    
    // Vérifier que l'erreur apparaît
    await waitFor(() => {
      expect(screen.getByText('Format de téléphone invalide. Utilisez le format +225XXXXXXXX')).toBeInTheDocument();
    });
  });

  test('formats phone number correctly', async () => {
    render(<AddTenantUserModal {...defaultProps} />);
    
    // Passer en mode création
    fireEvent.click(screen.getByText('Créer un utilisateur'));
    
    // Saisir un téléphone au format local
    const phoneInput = screen.getByLabelText('Téléphone (optionnel)');
    fireEvent.change(phoneInput, { target: { value: '0700000000' } });
    
    // Vérifier que le format est correct
    await waitFor(() => {
      expect(phoneInput).toHaveValue('+2250700000000');
    });
  });

  test('closes modal when close button is clicked', () => {
    const onClose = jest.fn();
    render(<AddTenantUserModal {...defaultProps} onClose={onClose} />);
    
    const closeButton = screen.getByRole('button', { name: /fermer/i });
    fireEvent.click(closeButton);
    
    expect(onClose).toHaveBeenCalled();
  });

  test('does not render when closed', () => {
    render(<AddTenantUserModal {...defaultProps} isOpen={false} />);
    
    expect(screen.queryByText('Ajouter un utilisateur')).not.toBeInTheDocument();
  });
});
