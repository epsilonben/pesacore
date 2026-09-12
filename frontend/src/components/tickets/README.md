# Composants de Tickets

Ce dossier contient les composants réutilisables pour la gestion des tickets de pesée.

## Composants

### TicketActions

Composant réutilisable pour les actions d'impression, d'export PDF et d'envoi par email des tickets.

#### Props

- `ticketData?: WeighingTicketData` - Données du ticket (format WeighingTicketData)
- `ticket?: Ticket` - Données du ticket (format Ticket)
- `onPrint?: () => void` - Callback appelé lors de l'impression
- `onExport?: () => void` - Callback appelé lors de l'export PDF
- `onEmail?: () => void` - Callback appelé lors de l'envoi par email
- `className?: string` - Classes CSS supplémentaires
- `showLabels?: boolean` - Afficher les labels des boutons (défaut: true)
- `variant?: 'default' | 'compact' | 'minimal'` - Variante d'affichage (défaut: 'default')

#### Exemples d'utilisation

```tsx
// Variante par défaut avec labels
<TicketActions
  ticketData={ticketData}
  onPrint={() => console.log('Impression')}
  onExport={() => console.log('Export')}
  onEmail={() => console.log('Email')}
/>

// Variante compacte sans labels
<TicketActions
  ticket={ticket}
  variant="compact"
  showLabels={false}
  className="justify-center"
/>

// Variante minimale (icônes seulement)
<TicketActions
  ticketData={ticketData}
  variant="minimal"
  className="space-x-1"
/>
```

### EmailModal

Modal pour l'envoi d'emails avec sélection de destinataires.

#### Props

- `ticketData: WeighingTicketData` - Données du ticket
- `emailData: object` - Données de l'email (recipients, subject, message, cc, bcc)
- `onEmailDataChange: (data: any) => void` - Callback pour les changements de données
- `onSend: () => void` - Callback appelé lors de l'envoi
- `onClose: () => void` - Callback appelé lors de la fermeture

## Services

### ticketActionsService

Service unifié pour toutes les actions sur les tickets.

#### Méthodes

- `printTicket(ticketData, options?)` - Imprime un ticket
- `exportTicketPDF(ticketData, options?)` - Exporte un ticket en PDF
- `sendTicketEmail(ticketData, recipients, ...)` - Envoie un ticket par email
- `sendTicketEmailFromApp(ticketData, recipients, ...)` - Envoie un ticket depuis l'app
- `copyTicketInfo(ticketData, options?)` - Copie les informations du ticket

#### Exemple d'utilisation

```tsx
import ticketActionsService from '@/services/ticketActionsService';

// Impression
await ticketActionsService.printTicket(ticketData, {
  onSuccess: () => console.log('Impression réussie'),
  onError: (error) => console.error('Erreur:', error)
});

// Export PDF
await ticketActionsService.exportTicketPDF(ticketData);

// Envoi email
await ticketActionsService.sendTicketEmail(
  ticketData,
  'destinataire@email.com',
  'Sujet du ticket',
  'Message personnalisé'
);
```

## Utilitaires

### ticketUtils

Fonctions utilitaires pour la génération de contenu de tickets.

#### Fonctions

- `generatePrintHTML(ticketData)` - Génère le HTML d'impression
- `generatePDF(ticketData)` - Génère un PDF téléchargeable
- `generateEmailTemplate(ticketData)` - Génère le template d'email
- `blobToBase64(blob)` - Convertit un blob en base64

## Intégration

### Dans NouvellePeseePage.tsx

```tsx
import TicketActions from '@/components/tickets/TicketActions';

// Dans l'étape 4
<TicketActions
  ticketData={getTicketData()}
  onPrint={handlePrint}
  onExport={handleExport}
  onEmail={handleEmail}
  variant="default"
  className="justify-center"
/>
```

### Dans TicketsPage.tsx

```tsx
import TicketActions from '@/components/tickets/TicketActions';

// Dans le tableau
<TicketActions
  ticket={ticket}
  variant="compact"
  showLabels={false}
  onPrint={() => handlePrintTicket(ticket)}
  onExport={() => handleExportPDF(ticket)}
  onEmail={() => handleSendEmail(ticket)}
/>

// Dans la section de détail
<TicketActions
  ticket={selectedTicket}
  variant="default"
  showLabels={true}
  className="flex-col space-y-2"
  onPrint={() => handlePrintTicket(selectedTicket)}
  onExport={() => handleExportPDF(selectedTicket)}
  onEmail={() => handleSendEmail(selectedTicket)}
/>
```

## Avantages

1. **Réutilisabilité** : Les composants peuvent être utilisés dans différentes pages
2. **Cohérence** : Interface uniforme pour toutes les actions de tickets
3. **Maintenabilité** : Code centralisé et facile à maintenir
4. **Flexibilité** : Différentes variantes d'affichage selon le contexte
5. **Type Safety** : Support TypeScript complet
