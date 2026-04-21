"""
Medical Lab Report Generator
Generates professional PDF reports for diagnosis results
"""

import os
import io
import base64
from datetime import datetime
from typing import Optional, Tuple
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LabReportGenerator:
    """Generate professional medical lab reports with diagnosis results"""
    
    def __init__(self, output_dir: str = "secure_storage/reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_report(
        self,
        report_id: str,
        patient_id: str,
        diagnosis_result: str,
        confidence: float,
        doctor_name: str,
        image_data: Optional[bytes] = None,
        hospital_name: str = "MediScan AI Medical Center",
        notes: str = ""
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Generate a professional PDF lab report
        
        Args:
            report_id: Unique report identifier
            patient_id: Patient ID
            diagnosis_result: Diagnosis result (NORMAL/PNEUMONIA)
            confidence: Confidence score (0-1)
            doctor_name: Name/ID of performing doctor
            image_data: Optional X-ray image bytes
            hospital_name: Hospital name
            notes: Additional notes
        
        Returns:
            Tuple[bool, str, Optional[str]]: (success, message, file_path)
        """
        try:
            # Create PDF file path
            filename = f"report_{report_id}.pdf"
            filepath = os.path.join(self.output_dir, filename)
            
            # Create PDF document
            doc = SimpleDocTemplate(filepath, pagesize=letter, topMargin=0.5*inch)
            elements = []
            
            # Define styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1e40af'),
                spaceAfter=6,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=12,
                textColor=colors.HexColor('#1e40af'),
                spaceAfter=10,
                spaceBefore=10,
                fontName='Helvetica-Bold',
                borderColor=colors.HexColor('#e5e7eb'),
                borderWidth=1,
                borderPadding=5,
                backColor=colors.HexColor('#f3f4f6')
            )
            
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontSize=10,
                leading=14,
                alignment=TA_LEFT
            )
            
            result_normal_style = ParagraphStyle(
                'ResultNormal',
                parent=styles['Normal'],
                fontSize=11,
                textColor=colors.HexColor('#059669'),
                fontName='Helvetica-Bold',
                alignment=TA_CENTER
            )
            
            result_abnormal_style = ParagraphStyle(
                'ResultAbnormal',
                parent=styles['Normal'],
                fontSize=11,
                textColor=colors.HexColor('#dc2626'),
                fontName='Helvetica-Bold',
                alignment=TA_CENTER
            )
            
            # Header
            elements.append(Paragraph("MEDICAL IMAGING LABORATORY REPORT", title_style))
            elements.append(Spacer(1, 0.2*inch))
            
            # Hospital Info
            hospital_info = [
                [Paragraph(f"<b>{hospital_name}</b>", normal_style),
                 Paragraph(f"<b>Report ID:</b> {report_id}", normal_style)],
                [Paragraph("AI-Powered Medical Image Analysis", normal_style),
                 Paragraph(f"<b>Date:</b> {datetime.now().strftime('%B %d, %Y')}", normal_style)]
            ]
            hospital_table = Table(hospital_info, colWidths=[3.5*inch, 3*inch])
            hospital_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            elements.append(hospital_table)
            elements.append(Spacer(1, 0.2*inch))
            
            # Patient Information
            elements.append(Paragraph("PATIENT INFORMATION", heading_style))
            patient_info = [
                [Paragraph("<b>Patient ID:</b>", normal_style), Paragraph(patient_id, normal_style)],
                [Paragraph("<b>Examination Date:</b>", normal_style), 
                 Paragraph(datetime.now().strftime('%B %d, %Y at %I:%M %p'), normal_style)],
                [Paragraph("<b>Performed By:</b>", normal_style), Paragraph(doctor_name, normal_style)],
            ]
            patient_table = Table(patient_info, colWidths=[1.5*inch, 5*inch])
            patient_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f9fafb')]),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            elements.append(patient_table)
            elements.append(Spacer(1, 0.2*inch))
            
            # Add X-ray image if provided
            if image_data:
                elements.append(Paragraph("MEDICAL IMAGE", heading_style))
                try:
                    img_stream = io.BytesIO(image_data)
                    img = RLImage(img_stream, width=5*inch, height=4*inch)
                    img_table = Table([[img]], colWidths=[6.5*inch])
                    img_table.setStyle(TableStyle([
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('VALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ]))
                    elements.append(img_table)
                    elements.append(Spacer(1, 0.15*inch))
                except Exception as e:
                    logger.warning(f"Could not embed image: {e}")
            
            # Diagnosis Results
            elements.append(Paragraph("DIAGNOSIS RESULTS", heading_style))
            
            # Result summary
            result_color = colors.HexColor('#dcfce7') if diagnosis_result == "NORMAL" else colors.HexColor('#fee2e2')
            result_text = f"<b>{diagnosis_result}</b>"
            result_style = result_normal_style if diagnosis_result == "NORMAL" else result_abnormal_style
            
            result_info = [
                [Paragraph("<b>DIAGNOSIS:</b>", normal_style), 
                 Paragraph(result_text, result_style)],
                [Paragraph("<b>CONFIDENCE SCORE:</b>", normal_style),
                 Paragraph(f"{confidence:.1%}", normal_style)],
                [Paragraph("<b>CONCLUSION:</b>", normal_style),
                 Paragraph(
                    f"{'The patient shows normal radiographic findings.' if diagnosis_result == 'NORMAL' else 'Findings consistent with pneumonia are present. Further clinical correlation is recommended.'}",
                    normal_style
                 )],
            ]
            
            result_table = Table(result_info, colWidths=[1.5*inch, 5*inch])
            result_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f9fafb'), colors.white]),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            elements.append(result_table)
            elements.append(Spacer(1, 0.2*inch))
            
            # Additional Notes
            if notes:
                elements.append(Paragraph("CLINICAL NOTES", heading_style))
                elements.append(Paragraph(notes, normal_style))
                elements.append(Spacer(1, 0.2*inch))
            
            # Disclaimer
            elements.append(Spacer(1, 0.2*inch))
            disclaimer_style = ParagraphStyle(
                'Disclaimer',
                parent=styles['Normal'],
                fontSize=8,
                textColor=colors.HexColor('#6b7280'),
                alignment=TA_JUSTIFY,
                borderColor=colors.HexColor('#e5e7eb'),
                borderWidth=1,
                borderPadding=10
            )
            elements.append(Paragraph(
                "<b>DISCLAIMER:</b> This report is generated by an AI-powered system and should be reviewed by a qualified medical professional. "
                "The results are indicative and should not be considered as a definitive diagnosis. Always consult with a healthcare provider for medical advice.",
                disclaimer_style
            ))
            
            # Signature section
            elements.append(Spacer(1, 0.3*inch))
            sig_text = f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')} UTC"
            elements.append(Paragraph(sig_text, ParagraphStyle(
                'Signature',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.HexColor('#9ca3af'),
                alignment=TA_CENTER
            )))
            
            # Build PDF
            doc.build(elements)
            
            logger.info(f"Report generated: {filepath}")
            return True, "Report generated successfully", filepath
        
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            return False, f"Error: {str(e)}", None
