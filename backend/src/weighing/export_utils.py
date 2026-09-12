"""
Utilitaires pour l'export de rapports en PDF, Excel et CSV.
"""
import io
import csv
from datetime import datetime
from typing import Dict, List, Any, Union
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch


class ReportExporter:
    """Classe pour exporter les rapports dans différents formats."""
    
    def __init__(self, report_data: Dict[str, Any]):
        self.report_data = report_data
        self.title = report_data.get('title', 'Rapport')
        self.description = report_data.get('description', '')
        self.data_type = report_data.get('data_type', 'general')
        
        # Gérer le cas où data peut être une liste ou un dict
        raw_data = report_data.get('data', {})
        if isinstance(raw_data, list):
            self.data = raw_data
        elif isinstance(raw_data, dict):
            self.data = raw_data
        else:
            self.data = {}
        
    def export_pdf(self) -> HttpResponse:
        """Exporte le rapport en PDF."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=18)
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        
        # Contenu
        story = []
        
        # Titre
        story.append(Paragraph(self.title, title_style))
        story.append(Spacer(1, 12))
        
        # Description
        if self.description:
            story.append(Paragraph(self.description, styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Date de génération
        story.append(Paragraph(f"Généré le: {datetime.now().strftime('%d/%m/%Y à %H:%M')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Données selon le type
        if self.data_type == 'general':
            story.extend(self._create_general_pdf_content())
        elif self.data_type in ['product', 'client', 'quality_kor', 'humidity']:
            story.extend(self._create_table_pdf_content())
        else:
            story.append(Paragraph("Type de rapport non supporté", styles['Normal']))
        
        # Génération du PDF
        doc.build(story)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{self._get_filename()}.pdf"'
        return response
    
    def export_excel(self) -> HttpResponse:
        """Exporte le rapport en Excel."""
        wb = Workbook()
        ws = wb.active
        ws.title = "Rapport"
        
        # Styles
        title_font = Font(bold=True, size=16)
        header_font = Font(bold=True, size=12)
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        row = 1
        
        # Titre
        ws.merge_cells(f'A{row}:D{row}')
        ws[f'A{row}'] = self.title
        ws[f'A{row}'].font = title_font
        ws[f'A{row}'].alignment = Alignment(horizontal='center')
        row += 2
        
        # Description
        if self.description:
            ws[f'A{row}'] = self.description
            row += 1
        
        # Date de génération
        ws[f'A{row}'] = f"Généré le: {datetime.now().strftime('%d/%m/%Y à %H:%M')}"
        row += 2
        
        # Données selon le type
        if self.data_type == 'general':
            row = self._create_general_excel_content(ws, row)
        elif self.data_type in ['product', 'client', 'quality_kor', 'humidity']:
            row = self._create_table_excel_content(ws, row)
        
        # Ajustement de la largeur des colonnes
        for column in ws.columns:
            max_length = 0
            column_letter = None
            for cell in column:
                try:
                    if hasattr(cell, 'column_letter'):
                        column_letter = cell.column_letter
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            if column_letter:
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
        
        # Sauvegarde
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), 
                              content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="{self._get_filename()}.xlsx"'
        return response
    
    def export_csv(self) -> HttpResponse:
        """Exporte le rapport en CSV."""
        buffer = io.StringIO()
        writer = csv.writer(buffer, delimiter=';', quoting=csv.QUOTE_MINIMAL)
        
        # En-tête
        writer.writerow([self.title])
        writer.writerow([self.description] if self.description else [''])
        writer.writerow([f"Généré le: {datetime.now().strftime('%d/%m/%Y à %H:%M')}"])
        writer.writerow([])  # Ligne vide
        
        # Données selon le type
        if self.data_type == 'general':
            self._create_general_csv_content(writer)
        elif self.data_type in ['product', 'client', 'quality_kor', 'humidity']:
            self._create_table_csv_content(writer)
        
        buffer.seek(0)
        
        response = HttpResponse(buffer.getvalue(), content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="{self._get_filename()}.csv"'
        return response
    
    def _create_general_pdf_content(self) -> List:
        """Crée le contenu PDF pour les rapports généraux."""
        from reportlab.platypus import Table, TableStyle
        from reportlab.lib import colors
        
        story = []
        
        # Tableau des indicateurs - vérifier si self.data est un dict
        if isinstance(self.data, dict):
            data = [
                ['Indicateur', 'Valeur'],
                ['Total Pesées', str(self.data.get('total_pesées', self.data.get('total_pesees', 0)))],
                ['Pesées Complétées', str(self.data.get('pesées_complétées', self.data.get('pesees_completees', 0)))],
                ['Pesées En Cours', str(self.data.get('pesées_en_cours', self.data.get('pesees_en_cours', 0)))],
                ['Pesées Refoulées', str(self.data.get('pesées_refoulées', self.data.get('pesees_refoulees', 0)))],
                ['Poids Total (kg)', f"{float(self.data.get('poids_total', 0)):,.2f}"],
            ]
        else:
            # Si self.data n'est pas un dict, utiliser des valeurs par défaut
            data = [
                ['Indicateur', 'Valeur'],
                ['Total Pesées', '0'],
                ['Pesées Complétées', '0'],
                ['Pesées En Cours', '0'],
                ['Pesées Refoulées', '0'],
                ['Poids Total (kg)', '0.00'],
            ]
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
        return story
    
    def _create_table_pdf_content(self) -> List:
        """Crée le contenu PDF pour les rapports en tableau."""
        from reportlab.platypus import Table, TableStyle
        from reportlab.lib import colors
        
        story = []
        
        if not isinstance(self.data, list) or not self.data:
            story.append(Paragraph("Aucune donnée disponible", getSampleStyleSheet()['Normal']))
            return story
        
        # Préparer les données du tableau
        if self.data_type == 'product':
            headers = ['Produit', 'Nombre de Pesées', 'Poids Total (kg)']
            data = [headers]
            for item in self.data:
                data.append([
                    item.get('produit__nom', 'Non spécifié'),
                    str(item.get('count', 0)),
                    f"{float(item.get('total_weight', 0)):,.2f}"
                ])
        elif self.data_type == 'client':
            headers = ['Client', 'Nombre de Pesées', 'Poids Total (kg)']
            data = [headers]
            for item in self.data:
                data.append([
                    item.get('client__nom', 'Non spécifié'),
                    str(item.get('count', 0)),
                    f"{float(item.get('total_weight', 0)):,.2f}"
                ])
        elif self.data_type == 'quality_kor':
            headers = ['Niveau de Qualité', 'Nombre de Pesées', 'Poids Total (kg)', 'Score Moyen']
            data = [headers]
            for item in self.data:
                data.append([
                    item.get('quality_level_display', item.get('quality_level', 'Non spécifié')),
                    str(item.get('count', 0)),
                    f"{float(item.get('total_weight', 0)):,.2f}",
                    f"{float(item.get('avg_quality_score', 0)):.2f}"
                ])
        elif self.data_type == 'humidity':
            headers = ['Tranche d\'Humidité', 'Nombre de Pesées', 'Poids Total (kg)', 'Humidité Moyenne (%)']
            data = [headers]
            for item in self.data:
                data.append([
                    item.get('humidity_range', 'Non spécifié'),
                    str(item.get('count', 0)),
                    f"{float(item.get('total_weight', 0)):,.2f}",
                    f"{float(item.get('avg_humidity', 0)):.1f}%"
                ])
        
        # Créer le tableau
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
        return story
    
    def _create_general_excel_content(self, ws, row: int) -> int:
        """Crée le contenu Excel pour les rapports généraux."""
        # En-têtes
        ws[f'A{row}'] = 'Indicateur'
        ws[f'B{row}'] = 'Valeur'
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'].font = Font(bold=True)
        row += 1
        
        # Données - vérifier si self.data est un dict
        if isinstance(self.data, dict):
            indicators = [
                ('Total Pesées', self.data.get('total_pesées', self.data.get('total_pesees', 0))),
                ('Pesées Complétées', self.data.get('pesées_complétées', self.data.get('pesees_completees', 0))),
                ('Pesées En Cours', self.data.get('pesées_en_cours', self.data.get('pesees_en_cours', 0))),
                ('Pesées Refoulées', self.data.get('pesées_refoulées', self.data.get('pesees_refoulees', 0))),
                ('Poids Total (kg)', f"{float(self.data.get('poids_total', 0)):,.2f}"),
            ]
        else:
            # Si self.data n'est pas un dict, utiliser des valeurs par défaut
            indicators = [
                ('Total Pesées', 0),
                ('Pesées Complétées', 0),
                ('Pesées En Cours', 0),
                ('Pesées Refoulées', 0),
                ('Poids Total (kg)', '0.00'),
            ]
        
        for indicator, value in indicators:
            ws[f'A{row}'] = indicator
            ws[f'B{row}'] = value
            row += 1
        
        return row
    
    def _create_table_excel_content(self, ws, row: int) -> int:
        """Crée le contenu Excel pour les rapports en tableau."""
        if not isinstance(self.data, list) or not self.data:
            ws[f'A{row}'] = "Aucune donnée disponible"
            return row + 1
        
        # Préparer les en-têtes et données
        if self.data_type == 'product':
            headers = ['Produit', 'Nombre de Pesées', 'Poids Total (kg)']
            for i, header in enumerate(headers):
                ws.cell(row=row, column=i+1, value=header).font = Font(bold=True)
            row += 1
            
            for item in self.data:
                ws.cell(row=row, column=1, value=item.get('produit__nom', 'Non spécifié'))
                ws.cell(row=row, column=2, value=item.get('count', 0))
                ws.cell(row=row, column=3, value=f"{float(item.get('total_weight', 0)):,.2f}")
                row += 1
                
        elif self.data_type == 'client':
            headers = ['Client', 'Nombre de Pesées', 'Poids Total (kg)']
            for i, header in enumerate(headers):
                ws.cell(row=row, column=i+1, value=header).font = Font(bold=True)
            row += 1
            
            for item in self.data:
                ws.cell(row=row, column=1, value=item.get('client__nom', 'Non spécifié'))
                ws.cell(row=row, column=2, value=item.get('count', 0))
                ws.cell(row=row, column=3, value=f"{float(item.get('total_weight', 0)):,.2f}")
                row += 1
                
        elif self.data_type == 'quality_kor':
            headers = ['Niveau de Qualité', 'Nombre de Pesées', 'Poids Total (kg)', 'Score Moyen']
            for i, header in enumerate(headers):
                ws.cell(row=row, column=i+1, value=header).font = Font(bold=True)
            row += 1
            
            for item in self.data:
                ws.cell(row=row, column=1, value=item.get('quality_level_display', item.get('quality_level', 'Non spécifié')))
                ws.cell(row=row, column=2, value=item.get('count', 0))
                ws.cell(row=row, column=3, value=f"{float(item.get('total_weight', 0)):,.2f}")
                ws.cell(row=row, column=4, value=f"{float(item.get('avg_quality_score', 0)):.2f}")
                row += 1
                
        elif self.data_type == 'humidity':
            headers = ['Tranche d\'Humidité', 'Nombre de Pesées', 'Poids Total (kg)', 'Humidité Moyenne (%)']
            for i, header in enumerate(headers):
                ws.cell(row=row, column=i+1, value=header).font = Font(bold=True)
            row += 1
            
            for item in self.data:
                ws.cell(row=row, column=1, value=item.get('humidity_range', 'Non spécifié'))
                ws.cell(row=row, column=2, value=item.get('count', 0))
                ws.cell(row=row, column=3, value=f"{float(item.get('total_weight', 0)):,.2f}")
                ws.cell(row=row, column=4, value=f"{float(item.get('avg_humidity', 0)):.1f}%")
                row += 1
        
        return row
    
    def _create_general_csv_content(self, writer):
        """Crée le contenu CSV pour les rapports généraux."""
        writer.writerow(['Indicateur', 'Valeur'])
        
        # Vérifier si self.data est un dict
        if isinstance(self.data, dict):
            writer.writerow(['Total Pesées', self.data.get('total_pesées', self.data.get('total_pesees', 0))])
            writer.writerow(['Pesées Complétées', self.data.get('pesées_complétées', self.data.get('pesees_completees', 0))])
            writer.writerow(['Pesées En Cours', self.data.get('pesées_en_cours', self.data.get('pesees_en_cours', 0))])
            writer.writerow(['Pesées Refoulées', self.data.get('pesées_refoulées', self.data.get('pesees_refoulees', 0))])
            writer.writerow(['Poids Total (kg)', f"{float(self.data.get('poids_total', 0)):,.2f}"])
        else:
            # Si self.data n'est pas un dict, utiliser des valeurs par défaut
            writer.writerow(['Total Pesées', 0])
            writer.writerow(['Pesées Complétées', 0])
            writer.writerow(['Pesées En Cours', 0])
            writer.writerow(['Pesées Refoulées', 0])
            writer.writerow(['Poids Total (kg)', '0.00'])
    
    def _create_table_csv_content(self, writer):
        """Crée le contenu CSV pour les rapports en tableau."""
        if not isinstance(self.data, list) or not self.data:
            writer.writerow(['Aucune donnée disponible'])
            return
        
        if self.data_type == 'product':
            writer.writerow(['Produit', 'Nombre de Pesées', 'Poids Total (kg)'])
            for item in self.data:
                writer.writerow([
                    item.get('produit__nom', 'Non spécifié'),
                    item.get('count', 0),
                    f"{float(item.get('total_weight', 0)):,.2f}"
                ])
        elif self.data_type == 'client':
            writer.writerow(['Client', 'Nombre de Pesées', 'Poids Total (kg)'])
            for item in self.data:
                writer.writerow([
                    item.get('client__nom', 'Non spécifié'),
                    item.get('count', 0),
                    f"{float(item.get('total_weight', 0)):,.2f}"
                ])
        elif self.data_type == 'quality_kor':
            writer.writerow(['Niveau de Qualité', 'Nombre de Pesées', 'Poids Total (kg)', 'Score Moyen'])
            for item in self.data:
                writer.writerow([
                    item.get('quality_level_display', item.get('quality_level', 'Non spécifié')),
                    item.get('count', 0),
                    f"{float(item.get('total_weight', 0)):,.2f}",
                    f"{float(item.get('avg_quality_score', 0)):.2f}"
                ])
        elif self.data_type == 'humidity':
            writer.writerow(['Tranche d\'Humidité', 'Nombre de Pesées', 'Poids Total (kg)', 'Humidité Moyenne (%)'])
            for item in self.data:
                writer.writerow([
                    item.get('humidity_range', 'Non spécifié'),
                    item.get('count', 0),
                    f"{float(item.get('total_weight', 0)):,.2f}",
                    f"{float(item.get('avg_humidity', 0)):.1f}%"
                ])
    
    def _get_filename(self) -> str:
        """Génère un nom de fichier basé sur le titre et la date."""
        # Nettoyer le titre pour le nom de fichier
        clean_title = "".join(c for c in self.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        clean_title = clean_title.replace(' ', '_')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"{clean_title}_{timestamp}"
