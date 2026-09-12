import React, { useState, useEffect } from 'react';
import { 
  PrinterIcon, 
  DocumentArrowDownIcon, 
  EnvelopeIcon, 
  ArchiveBoxIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';
import { generateRefoulementPDF, printPDF, downloadPDF, emailPDF } from '@/services/pdfService';
import {
  formatPeseeCodeWithGlobalSequence,
  formatSecondarySequences,
} from '@/utils/ticketSequences';
import QRCode from 'qrcode';

export interface WeighingTicketData {
  id: string;
  code: string;
  sequenceGenerale?: number | null;
  sequenceAnnuelle?: number | null;
  sequenceMensuelle?: number | null;
  sequenceJournaliere?: number | null;
  grossWeight: number;
  tareWeight: number;
  netWeight: number;
  vehicle: string;
  driver: string;
  product: string;
  site: string;
  tenant: string;
  grossAt: string;
  tareAt: string;
  grossUser: string;
  tareUser: string;
  analysisUser?: string;
  observations?: string;
  
  // NOUVEAUX CHAMPS POUR LE TICKET CAJOU
  
  // En-tête du ticket
  weighingDate?: string; // Date pesee
  campaignYear?: string; // Année campagne
  ticketNumber?: string; // N°Ticket NUMEROTICK
  typePesee?: string; // Type de pesée (reception, expedition, transfert)
  
  // Section Fournisseur
  supplierIdentity?: string; // Identite NOM DE L'ENTITE
  supplierCode?: string; // Code fournisseur
  clientCode?: string; // Nom client (libellé)
  clientCodeValue?: string; // Code client
  exporterName?: string; // Nom exportateur
  exporterCode?: string; // Code exportateur
  chauffeurCode?: string; // Code chauffeur (permis, etc.)
  productNature?: string; // Nature
  productOrigin?: string; // Origine
  bushLotNumber?: string; // N_Lot Brousse
  
  // Section Identification
  trailerRegistration?: string; // Remorque N° IMMATRICULATION
  transferSheetNumber?: string; // N° fiche transfert
  transporterName?: string; // Transporteur NOM TRANSPORTEUR
  destination?: string; // Destination NOM DESTINATION
  provenance?: string; // Provenance NOM LOCALITE
  stickerNumber?: string; // N° sticker
  
  // Section Poids et Sacherie
  firstWeighingWeight?: number; // Poids 1e Pesee Valeur Poids
  firstWeighingDateTime?: string; // Poids 1e Pesee Date 1 xx/xx/xxxx xxhxx min
  secondWeighingWeight?: number; // Poids 2e Pesee Valeur Poids
  secondWeighingDateTime?: string; // Poids 2e Pesee Date 2 xx/xx/xxxx xxhxx min
  humidityRateKOR?: string; // Taux humidit : VALEUR % KOR : Valeur KOR
  qualityRefraction?: number; // Refraction Qlt
  packagingType?: string; // Emballage TYPE EMBALLAGE
  humidityRefraction?: number; // Refraction Hum
  bagWeight?: number; // Poids Sac VALEUR POIDS SACS
  
  // Comptage des sacs étendu
  sacsCount?: {
    nb_sacs_declares?: number;
    nb_sacs_sains?: number;
    nb_sacs_recond?: number;
    nb_sacs_humides?: number;
    nb_sacs_dechires?: number;
    nb_sacs_rejetes?: number; // NOUVEAU: Nbre Sacs Rejetes
    nb_sacs_acceptes?: number; // NOUVEAU: Nbre Sacs Acceptes
  };
  
  // Données d'analyse qualité
  qualityAnalysis?: {
    quality_decision?: string;
    quality_numbers?: string;
    moisture?: number;
    proteins?: number;
    hectoliter_weight?: number;
    impurities?: number;
    broken_grains?: number;
    germinated_grains?: number;
    observations?: string;
  };
  
  // Nouveaux champs pour le ticket
  qualityLevel?: string; // Quality Level
  grainnage?: string; // Grainnage
  quality?: number; // Quality
  humidite?: number; // Humidite
  poidsAcceptes?: number; // Poids Acceptes
  
  // Signatures
  weighingAgentSignature?: string; // AGENT PESEUR
  clientSupplierSignature?: string; // VISA CLIENT / FOURNISSEUR
  
  // Analyse qualité complète
  analyse_qualite?: {
    grainnage?: string;
    humidite?: number;
    quality?: number;
    quality_level?: string;
    quality_decision?: string;
    quality_score?: number;
    observations?: string;
    analysed_by_username?: string;
    analysed_at?: string;
  };
  
  // Données de refoulement
  refoulement?: {
    numero_refoulement: string;
    date_refoulement: string;
    motifs: Array<{
      libelle: string;
      description: string;
      categorie: string;
      criticite: string;
      code?: string;
    }>;
    observations?: string;
    agent_refoulement: string;
  };
}

interface WeighingTicketProps {
  ticketData: WeighingTicketData;
  onArchive: (shouldArchive: boolean) => void;
  onPrint: () => void;
  onExport: () => void;
  onEmail: () => void;
  className?: string;
}

// Fonction pour obtenir le sous-titre selon le type de pesée
const getTicketSubtitle = (typePesee?: string): string => {
  switch (typePesee?.toLowerCase()) {
    case 'reception':
      return 'RECEPTION';
    case 'expedition':
      return 'EXPEDITION';
    case 'transfert':
      return 'TRANSFERT';
    default:
      return 'RECEPTION'; // Par défaut
  }
};

const WeighingTicket: React.FC<WeighingTicketProps> = ({
  ticketData,
  onArchive,
  onPrint,
  onExport,
  onEmail,
  className = ''
}) => {
  const [showArchivePrompt, setShowArchivePrompt] = useState(false);
  const [isArchiving, setIsArchiving] = useState(false);
  const [qrCodeDataURL, setQrCodeDataURL] = useState<string>('');
  const ticketSubtitle = getTicketSubtitle(ticketData.typePesee);
  const peseeCodeDisplay = formatPeseeCodeWithGlobalSequence(
    ticketData.code,
    ticketData.sequenceGenerale
  );
  const secondarySequences = formatSecondarySequences(
    ticketData.sequenceAnnuelle,
    ticketData.sequenceMensuelle,
    ticketData.sequenceJournaliere
  );

  // Fonction pour générer le QR code avec les informations essentielles
  const generateQRCode = async () => {
    try {
      const qrData = {
        id: ticketData.id,
        code: ticketData.code,
        date: ticketData.weighingDate || new Date(ticketData.grossAt).toLocaleDateString('fr-FR'),
        grossWeight: ticketData.grossWeight,
        tareWeight: ticketData.tareWeight,
        netWeight: ticketData.netWeight,
        vehicle: ticketData.vehicle,
        driver: ticketData.driver,
        product: ticketData.product,
        site: ticketData.site,
        tenant: ticketData.tenant,
        grossAt: ticketData.grossAt,
        tareAt: ticketData.tareAt,
        grossUser: ticketData.grossUser,
        tareUser: ticketData.tareUser,
        analysisUser: ticketData.analysisUser
      };

      const qrString = JSON.stringify(qrData);
      const dataURL = await QRCode.toDataURL(qrString, {
        width: 200,
        margin: 2,
        color: {
          dark: '#000000',
          light: '#FFFFFF'
        }
      });
      
      setQrCodeDataURL(dataURL);
    } catch (error) {
      console.error('Erreur lors de la génération du QR code:', error);
    }
  };

  // Générer le QR code au montage du composant
  useEffect(() => {
    generateQRCode();
  }, [ticketData]);

  const handleArchive = async (shouldArchive: boolean) => {
    setIsArchiving(true);
    try {
      await onArchive(shouldArchive);
      setShowArchivePrompt(false);
    } finally {
      setIsArchiving(false);
    }
  };

  const handlePrintRefoulement = async () => {
    if (!ticketData.refoulement) return;
    
    const pdfData = {
      numero_refoulement: ticketData.refoulement.numero_refoulement,
      date_refoulement: ticketData.refoulement.date_refoulement,
      pesee_reference: ticketData.code,
      agent_refoulement: ticketData.refoulement.agent_refoulement,
      motifs: ticketData.refoulement.motifs,
      observations: ticketData.refoulement.observations || '',
      peseeData: {
        reference: ticketData.code,
        grossWeight: ticketData.grossWeight,
        tareWeight: ticketData.tareWeight,
        netWeight: ticketData.netWeight,
        vehicle: ticketData.vehicle,
        driver: ticketData.driver,
        product: ticketData.product,
        site: ticketData.site,
        grossAt: ticketData.grossAt,
        tareAt: ticketData.tareAt
      }
    };
    
    const doc = await generateRefoulementPDF(pdfData);
    printPDF(doc);
  };

  const handleExportRefoulement = async () => {
    if (!ticketData.refoulement) return;
    
    const pdfData = {
      numero_refoulement: ticketData.refoulement.numero_refoulement,
      date_refoulement: ticketData.refoulement.date_refoulement,
      pesee_reference: ticketData.code,
      agent_refoulement: ticketData.refoulement.agent_refoulement,
      motifs: ticketData.refoulement.motifs,
      observations: ticketData.refoulement.observations || '',
      peseeData: {
        reference: ticketData.code,
        grossWeight: ticketData.grossWeight,
        tareWeight: ticketData.tareWeight,
        netWeight: ticketData.netWeight,
        vehicle: ticketData.vehicle,
        driver: ticketData.driver,
        product: ticketData.product,
        site: ticketData.site,
        grossAt: ticketData.grossAt,
        tareAt: ticketData.tareAt
      }
    };
    
    const doc = await generateRefoulementPDF(pdfData);
    const filename = `refoulement_${ticketData.refoulement.numero_refoulement}.pdf`;
    downloadPDF(doc, filename);
  };

  const handleEmailRefoulement = async () => {
    if (!ticketData.refoulement) return;
    
    const pdfData = {
      numero_refoulement: ticketData.refoulement.numero_refoulement,
      date_refoulement: ticketData.refoulement.date_refoulement,
      pesee_reference: ticketData.code,
      agent_refoulement: ticketData.refoulement.agent_refoulement,
      motifs: ticketData.refoulement.motifs,
      observations: ticketData.refoulement.observations || '',
      peseeData: {
        reference: ticketData.code,
        grossWeight: ticketData.grossWeight,
        tareWeight: ticketData.tareWeight,
        netWeight: ticketData.netWeight,
        vehicle: ticketData.vehicle,
        driver: ticketData.driver,
        product: ticketData.product,
        site: ticketData.site,
        grossAt: ticketData.grossAt,
        tareAt: ticketData.tareAt
      }
    };
    
    const doc = await generateRefoulementPDF(pdfData);
    const filename = `refoulement_${ticketData.refoulement.numero_refoulement}.pdf`;
    emailPDF(doc, filename);
  };

  const formatWeight = (weight: number) => `${weight.toLocaleString()} kg`;
  const formatDate = (dateString: string) => new Date(dateString).toLocaleDateString('fr-FR');
  const formatDateTime = (dateString: string) => new Date(dateString).toLocaleString('fr-FR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
console.log(ticketData);

  return (
    <div className={`bg-white rounded-xl shadow-lg p-6 ${className}`}>
      {/* En-tête du ticket CAJOU */}
      <div className="text-center border-b-2 border-gray-300 pb-4 mb-6">
        {/* Logo et organisation */}
        <div className="flex justify-between items-start mb-4">
          <div className="text-left">
            <div className="flex items-center mb-2">
              <img 
                src="/images/pesacore-logo.svg" 
                alt="Logo Pesacore" 
                className="h-8 w-auto mr-3"
                onError={(e) => {
                  // Fallback si l'image n'est pas trouvée
                  e.currentTarget.style.display = 'none';
                  const nextElement = e.currentTarget.nextElementSibling as HTMLElement;
                  if (nextElement) {
                    nextElement.style.display = 'flex';
                  }
                }}
              />
              <div className="w-8 h-8 bg-green-600 rounded-full mr-2 flex items-center justify-center" style={{display: 'none'}}>
                <span className="text-white text-xs font-bold">PG</span>
              </div>
              <div>
                <h3 className="text-sm font-bold text-gray-900">Pesacore</h3>
                <p className="text-xs text-gray-600">Plateforme de pesage</p>
              </div>
            </div>
          </div>
          
          {/* QR Code */}
          <div className="text-center">
            {qrCodeDataURL && (
              <div className="mb-2">
                <img 
                  src={qrCodeDataURL} 
                  alt="QR Code" 
                  className="w-20 h-20 mx-auto border border-gray-300 rounded"
                />
                <p className="text-xs text-gray-600 mt-1">QR Code</p>
              </div>
            )}
          </div>
          
          {/* Logo Pesacore */}
          <div className="text-right">
            <img 
              src="/images/logo-pesacore.png" 
              alt="Logo Pesacore" 
              className="h-12 w-auto mx-auto"
              onError={(e) => {
                // Fallback si l'image n'est pas trouvée
                e.currentTarget.style.display = 'none';
                const nextElement = e.currentTarget.nextElementSibling as HTMLElement;
                if (nextElement) {
                  nextElement.style.display = 'flex';
                }
              }}
            />
            <div className="w-12 h-12 bg-signal-teal rounded-full mx-auto flex items-center justify-center" style={{display: 'none'}}>
              <span className="text-white text-xs font-bold">PC</span>
            </div>
            <p className="text-xs text-gray-600 mt-1">Pesacore</p>
          </div>
        </div>
        
        {/* Informations de date et campagne */}
        <div className="text-center text-sm mb-4">
          <div className="space-y-1">
            <div><span className="text-red-600 font-medium">Date pesee:</span> {ticketData.weighingDate || formatDate(ticketData.grossAt)}</div>
            <div><span className="text-red-600 font-medium">Campagne:</span> {ticketData.campaignYear || new Date().getFullYear()}</div>
            <div>
              <span className="text-red-600 font-medium">Code pesée:</span>{' '}
              {peseeCodeDisplay}
            </div>
            {secondarySequences && (
              <div className="text-[10px] text-gray-400 font-normal tracking-wide">
                {secondarySequences}
              </div>
            )}
          </div>
        </div>
        
        {/* Titre principal */}
        <h1 className="text-3xl font-bold text-gray-900 mb-2">TICKET DE PESEE CAJOU</h1>
        <div className="text-lg font-semibold text-gray-700 mb-2">
          <span className="mr-4">BON</span>
          <span>{ticketSubtitle}</span>
        </div>
        
        {/* Numéro de ticket */}
        <div className="text-2xl font-mono text-red-600 font-bold">
          {ticketData.ticketNumber || 'NUMEROTICK'}
        </div>
      </div>

      {/* Section Fournisseur */}
      <div className="mb-6">
        <h2 className="text-lg font-bold text-gray-900 mb-3 border-b border-gray-300 pb-1">Fournisseur</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Informations Fournisseur/Client/Exportateur */}
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-600 font-medium">Identite:</span>
              <span className="text-red-600 font-medium">
                {ticketData.supplierIdentity || 'NOM DE L\'ENTITE'}
                {ticketData.supplierCode ? `/${ticketData.supplierCode}` : ''}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Client:</span>
              <span className="font-medium">
                {ticketData.clientCode || 'XXXX-XXXX'}
                {ticketData.clientCodeValue ? `/${ticketData.clientCodeValue}` : ''}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Exportateur:</span>
              <span className="font-medium">
                {(ticketData.exporterName || ticketData.exporterCode)
                  ? `${ticketData.exporterName || ''}${ticketData.exporterCode ? `/${ticketData.exporterCode}` : ''}`
                  : '01'}
              </span>
            </div>
          </div>
          
          {/* Informations Produit */}
          <div className="border border-gray-300 p-3 rounded">
            <h4 className="font-bold text-gray-900 mb-2">Produit : {ticketData.product.toString().toUpperCase() || 'NOIX DE CAJOU'}</h4>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Nature :</span>
                <span className="font-medium">{ticketData.productNature || ''}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Origine:</span>
                <span className="font-medium">{ticketData.productOrigin || ''}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">N_Lot Brousse:</span>
                <span className="font-medium">{ticketData.bushLotNumber || ''}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Section Identification */}
      <div className="mb-6">
        <h2 className="text-lg font-bold text-gray-900 mb-3 border-b border-gray-300 pb-1">Identification</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Colonne de gauche */}
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-600">Vehicule:</span>
              <span className="text-red-600 font-medium">{ticketData.vehicle || ''}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Remorque:</span>
              <span className="text-red-600 font-medium">{ticketData.trailerRegistration || ''}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Provenance:</span>
              <span className="text-red-600 font-medium">{ticketData.provenance || ''}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">N° fiche transfert:</span>
              <span className="text-red-600 font-medium">{ticketData.transferSheetNumber || ''}</span>
            </div>
          </div>
          
          {/* Colonne de droite */}
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-600">Transporteur:</span>
              <span className="text-red-600 font-medium">{ticketData.transporterName || ''}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Destination:</span>
              <span className="text-red-600 font-medium">{ticketData.destination || 'NOM DESTINATION'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Chauffeur:</span>
              <span className="text-red-600 font-medium">
                {ticketData.driver || 'NOM CHAUFFEUR'}
                {ticketData.chauffeurCode ? `/${ticketData.chauffeurCode}` : ''}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">N° sticker:</span>
              <span className="text-red-600 font-medium">{ticketData.stickerNumber || 'N° STICKER'}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Section Poids et Sacherie */}
      <div className="mb-6">
        <h2 className="text-lg font-bold text-gray-900 mb-3 border-b border-gray-300 pb-1">Poids et Sacherie</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Colonne de gauche - Détails de Poids et Qualité */}
          <div className="space-y-3">
            <div>
              <div className="flex justify-between">
                <span className="text-gray-600">Poids 1e Pesee:</span>
                <span className="font-medium">{ticketData.firstWeighingWeight ? formatWeight(ticketData.firstWeighingWeight) : 'Valeur Poids'}</span>
              </div>
              <div className="text-xs text-gray-500 text-right">
                {ticketData.firstWeighingDateTime ? formatDateTime(ticketData.firstWeighingDateTime) : 'Date 1 xx/xx/xxxx xxhxx min'}
              </div>
            </div>
            
            <div>
              <div className="flex justify-between">
                <span className="text-gray-600">Poids 2e Pesee:</span>
                <span className="font-medium">{ticketData.secondWeighingWeight ? formatWeight(ticketData.secondWeighingWeight) : 'Valeur Poids'}</span>
              </div>
              <div className="text-xs text-gray-500 text-right">
                {ticketData.secondWeighingDateTime ? formatDateTime(ticketData.secondWeighingDateTime) : 'Date 2 xx/xx/xxxx xxhxx min'}
              </div>
            </div>
            
            <div className="flex justify-between">
              <span className="text-gray-600">Poids BRUT:</span>
              <span className="text-red-600 font-bold text-lg">{formatWeight(ticketData.grossWeight)}</span>
            </div>
            
            {ticketData.analyse_qualite && (
              <>
                <div className="flex justify-between">
                  <span className="text-gray-600">Taux humidit :</span>
                  <span className="text-red-600 font-medium">
                    {ticketData.analyse_qualite.humidite !== undefined && ticketData.analyse_qualite.humidite !== null
                      ? `${parseFloat(ticketData.analyse_qualite.humidite.toString()).toFixed(2)}%`
                      : (ticketData.humidite !== undefined && ticketData.humidite !== null
                          ? `${parseFloat(ticketData.humidite.toString()).toFixed(2)}%`
                          : (ticketData.humidityRateKOR || 'N/A'))}
                  </span>
                </div>
                
                <div className="flex justify-between">
                  <span className="text-gray-600">Niveau de qualité:</span>
                  <span className="font-medium">
                    {ticketData.analyse_qualite.quality_level && ticketData.analyse_qualite.quality_level !== ''
                      ? ticketData.analyse_qualite.quality_level
                      : (ticketData.qualityLevel && ticketData.qualityLevel !== '' ? ticketData.qualityLevel : 'N/A')}
                  </span>
                </div>
                
                <div className="flex justify-between">
                  <span className="text-gray-600">Grainnage:</span>
                  <span className="font-medium">
                    {ticketData.analyse_qualite.grainnage && ticketData.analyse_qualite.grainnage !== ''
                      ? ticketData.analyse_qualite.grainnage
                      : (ticketData.grainnage && ticketData.grainnage !== '' ? ticketData.grainnage : 'N/A')}
                  </span>
                </div>
                
                <div className="flex justify-between">
                  <span className="text-gray-600">Qualité:</span>
                  <span className="font-medium">
                    {ticketData.analyse_qualite.quality !== undefined && ticketData.analyse_qualite.quality !== null
                      ? parseFloat(ticketData.analyse_qualite.quality.toString()).toFixed(2)
                      : (ticketData.quality !== undefined && ticketData.quality !== null
                          ? parseFloat(ticketData.quality.toString()).toFixed(2)
                          : 'N/A')}
                  </span>
                </div>
              </>
            )}
            
            <div className="flex justify-between">
              <span className="text-gray-600">Refraction Qlt:</span>
              <span className="font-medium">{ticketData.qualityRefraction || '0'}</span>
            </div>
            
            <div className="flex justify-between">
              <span className="text-gray-600">Emballage:</span>
              <span className="text-red-600 font-medium">{ticketData.packagingType || 'TYPE EMBALLAGE'}</span>
            </div>
            
            <div className="flex justify-between">
              <span className="text-gray-600">Refraction Hum:</span>
              <span className="font-medium">{ticketData.humidityRefraction || ''}</span>
            </div>
            
            <div className="flex justify-between">
              <span className="text-gray-600">Poids Sac:</span>
              <span className="text-red-600 font-medium">{ticketData.bagWeight ? formatWeight(ticketData.bagWeight) : 'VALEUR POIDS SACS'}</span>
            </div>
            
            <div className="flex justify-between border-t-2 border-gray-300 pt-2">
              <span className="text-gray-900 font-bold text-lg">Poids Net :</span>
              <span className="text-red-600 font-bold text-xl">{formatWeight(ticketData.netWeight)}</span>
            </div>
          </div>
          
          {/* Colonne de droite - Comptage des Sacs */}
          <div className="space-y-3">
            <h4 className="font-bold text-gray-900 mb-3">Comptage des Sacs</h4>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Nbre Sacs Declares:</span>
                <span className="text-red-600 font-medium">{ticketData.sacsCount?.nb_sacs_declares || 'XXXX'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Nbre Sacs Sains:</span>
                <span className="text-red-600 font-medium">{ticketData.sacsCount?.nb_sacs_sains || 'XXXX'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Nbre Sacs Recond.:</span>
                <span className="text-red-600 font-medium">{ticketData.sacsCount?.nb_sacs_recond || 'XXXX'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Nbre sacs humides:</span>
                <span className="text-red-600 font-medium">{ticketData.sacsCount?.nb_sacs_humides || 'XXXX'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Nbre Sacs Dechires:</span>
                <span className="text-red-600 font-medium">{ticketData.sacsCount?.nb_sacs_dechires || 'XXXX'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Nbre Sacs Rejetes:</span>
                <span className="text-red-600 font-medium">{ticketData.sacsCount?.nb_sacs_rejetes || 'XXXX'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Nbre Sacs Acceptes:</span>
                <span className="text-red-600 font-medium">{ticketData.sacsCount?.nb_sacs_acceptes || 'XXXX'}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Informations de refoulement si applicable */}
      {ticketData.refoulement && (
        <div className="mt-8 pt-6 border-t-2 border-red-300">
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <div className="flex items-center mb-3">
              <ExclamationTriangleIcon className="h-6 w-6 text-red-600 mr-2" />
              <h3 className="text-lg font-bold text-red-800">PESEE REFOULEE</h3>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
              <div>
                <p><span className="font-medium text-red-700">N° Refoulement:</span> {ticketData.refoulement.numero_refoulement}</p>
                <p><span className="font-medium text-red-700">Date:</span> {formatDate(ticketData.refoulement.date_refoulement)}</p>
                <p><span className="font-medium text-red-700">Agent:</span> {ticketData.refoulement.agent_refoulement}</p>
              </div>
              <div>
                <p><span className="font-medium text-red-700">Motifs:</span> {ticketData.refoulement.motifs.length} motif(s)</p>
                {ticketData.refoulement.observations && (
                  <p><span className="font-medium text-red-700">Observations:</span> {ticketData.refoulement.observations}</p>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Signatures */}
      <div className="mt-8 pt-6 border-t-2 border-gray-300">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="text-center">
            <div className="border-t-2 border-gray-400 pt-2 w-32 mx-auto mb-2"></div>
            <p className="font-bold text-gray-900">AGENT PESEUR</p>
            <p className="text-sm text-gray-600">{ticketData.weighingAgentSignature || ''}</p>
          </div>
          <div className="text-center">
            <div className="border-t-2 border-gray-400 pt-2 w-32 mx-auto mb-2"></div>
            <p className="font-bold text-gray-900">VISA CLIENT / FOURNISSEUR</p>
            <p className="text-sm text-gray-600">{ticketData.clientSupplierSignature || ''}</p>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="border-t border-gray-200 pt-6 mt-6">
        <h3 className="font-medium text-gray-900 mb-4">Actions disponibles</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <button
            onClick={onPrint}
            className="flex flex-col items-center p-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
          >
            <PrinterIcon className="w-5 h-5 mb-1" />
            <span className="text-xs">Imprimer</span>
          </button>

          <button
            onClick={onExport}
            className="flex flex-col items-center p-3 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors"
          >
            <DocumentArrowDownIcon className="w-5 h-5 mb-1" />
            <span className="text-xs">Exporter PDF</span>
          </button>

          <button
            onClick={onEmail}
            className="flex flex-col items-center p-3 bg-purple-600 hover:bg-purple-700 text-white rounded-lg transition-colors"
          >
            <EnvelopeIcon className="w-5 h-5 mb-1" />
            <span className="text-xs">Envoyer Email</span>
          </button>

          <button
            onClick={() => setShowArchivePrompt(true)}
            className="flex flex-col items-center p-3 bg-signal-teal hover:bg-signal-teal-dark text-white rounded-lg transition-colors"
          >
            <ArchiveBoxIcon className="w-5 h-5 mb-1" />
            <span className="text-xs">Archiver</span>
          </button>
        </div>

        {/* Actions spécifiques au refoulement */}
        {ticketData.refoulement && (
          <div className="mt-4 pt-4 border-t border-gray-200">
            <h4 className="font-medium text-red-700 mb-3">Actions de refoulement</h4>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
              <button
                onClick={handlePrintRefoulement}
                className="flex flex-col items-center p-3 bg-red-600 hover:bg-red-700 text-white rounded-lg transition-colors"
              >
                <ExclamationTriangleIcon className="w-5 h-5 mb-1" />
                <span className="text-xs">Imprimer Refoulement</span>
              </button>

              <button
                onClick={handleExportRefoulement}
                className="flex flex-col items-center p-3 bg-red-500 hover:bg-red-600 text-white rounded-lg transition-colors"
              >
                <DocumentArrowDownIcon className="w-5 h-5 mb-1" />
                <span className="text-xs">Exporter Refoulement</span>
              </button>

              <button
                onClick={handleEmailRefoulement}
                className="flex flex-col items-center p-3 bg-red-400 hover:bg-red-500 text-white rounded-lg transition-colors"
              >
                <EnvelopeIcon className="w-5 h-5 mb-1" />
                <span className="text-xs">Email Refoulement</span>
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Prompt d'archivage */}
      {showArchivePrompt && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-[10000]">
          <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
            <h3 className="text-lg font-medium text-gray-900 mb-4">
              Archiver cette pesée ?
            </h3>
            <p className="text-sm text-gray-600 mb-6">
              L'archivage verrouillera les modifications. Cette action est réversible par un administrateur.
            </p>
            
            <div className="flex space-x-3">
              <button
                onClick={() => setShowArchivePrompt(false)}
                disabled={isArchiving}
                className="flex-1 px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors disabled:opacity-50"
              >
                Annuler
              </button>
              
              <button
                onClick={() => handleArchive(true)}
                disabled={isArchiving}
                className="flex-1 px-4 py-2 bg-signal-teal hover:bg-signal-teal-dark text-white rounded-lg transition-colors disabled:opacity-50 flex items-center justify-center"
              >
                {isArchiving ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Archivage...
                  </>
                ) : (
                  <>
                    <ArchiveBoxIcon className="w-4 h-4 mr-2" />
                    Oui, archiver
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default WeighingTicket;
