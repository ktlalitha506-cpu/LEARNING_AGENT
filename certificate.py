"""
Certificate Generator - Creates PDF certificates for course completion
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.platypus.tableofcontents import TableOfContents
from datetime import datetime
import os

def generate_certificate(student_name, course_name, completion_date, filename='certificate.pdf'):
    """
    Generate a professional PDF certificate.
    
    Args:
        student_name (str): Name of the student
        course_name (str): Name of the course
        completion_date (str or datetime): Date of completion
        filename (str): Output filename
        
    Returns:
        str: Path to generated certificate
    """
    
    # Convert date if necessary
    if isinstance(completion_date, str):
        try:
            completion_date = datetime.strptime(completion_date, '%Y-%m-%d %H:%M:%S')
        except:
            completion_date = datetime.now()
    else:
        completion_date = datetime.now()
    
    # Create landscape letter size PDF
    width, height = landscape(letter)  # 11 x 8.5 inches
    
    # Create canvas
    c = canvas.Canvas(filename, pagesize=landscape(letter))
    
    # Set font sizes
    title_size = 48
    subtitle_size = 28
    text_size = 14
    small_text = 11
    
    # Draw decorative border
    c.setLineWidth(3)
    c.setStrokeColor(colors.HexColor('#1a5f7a'))
    c.rect(0.3*inch, 0.3*inch, width - 0.6*inch, height - 0.6*inch)
    
    # Inner border
    c.setLineWidth(1)
    c.setStrokeColor(colors.HexColor('#ffd700'))
    c.rect(0.5*inch, 0.5*inch, width - 1*inch, height - 1*inch)
    
    # Title
    c.setFont("Helvetica-Bold", title_size)
    c.setFillColor(colors.HexColor('#1a5f7a'))
    c.drawCentredString(width/2, height - 1.5*inch, "Certificate of Completion")
    
    # Decorative line
    c.setStrokeColor(colors.HexColor('#ffd700'))
    c.setLineWidth(2)
    c.line(width*0.2, height - 1.7*inch, width*0.8, height - 1.7*inch)
    
    # Subtitle
    c.setFont("Helvetica", subtitle_size)
    c.setFillColor(colors.HexColor('#333333'))
    c.drawCentredString(width/2, height - 2.3*inch, "This is to certify that")
    
    # Student name
    c.setFont("Helvetica-Bold", 32)
    c.setFillColor(colors.HexColor('#1a5f7a'))
    c.drawCentredString(width/2, height - 3.2*inch, student_name)
    
    # Achievement text
    c.setFont("Helvetica", text_size)
    c.setFillColor(colors.HexColor('#333333'))
    c.drawCentredString(width/2, height - 3.8*inch, "has successfully completed the course:")
    
    # Course name
    c.setFont("Helvetica-Bold", 26)
    c.setFillColor(colors.HexColor('#1a5f7a'))
    c.drawCentredString(width/2, height - 4.4*inch, course_name)
    
    # Achievement details
    c.setFont("Helvetica", small_text)
    c.setFillColor(colors.HexColor('#555555'))
    
    detail_y = height - 5.0*inch
    c.drawCentredString(width/2, detail_y, "with a comprehensive understanding of the course material")
    c.drawCentredString(width/2, detail_y - 0.3*inch, "and demonstrated competency in all required assessments.")
    
    # Completion date
    date_str = completion_date.strftime("%B %d, %Y")
    
    c.setFont("Helvetica", small_text)
    c.drawString(1.5*inch, 1.0*inch, f"Date: {date_str}")
    
    # Signature line
    c.setLineWidth(1)
    c.line(1.5*inch, 0.85*inch, 2.5*inch, 0.85*inch)
    c.setFont("Helvetica", 10)
    c.drawString(1.5*inch, 0.6*inch, "Authorized by")
    c.drawString(1.5*inch, 0.35*inch, "AI Learning Agent")
    
    # Certificate number (generated from timestamp)
    cert_number = f"CERT-{int(completion_date.timestamp())}"
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.HexColor('#999999'))
    c.drawRightString(width - 1.5*inch, 0.5*inch, f"Certificate #: {cert_number}")
    
    # Save certificate
    c.save()
    
    return os.path.abspath(filename)

def generate_certificate_simple(student_name, course_name, completion_date, filename='certificate.pdf'):
    """
    Generate a simple text-based PDF certificate (alternative method).
    
    Args:
        student_name (str): Name of the student
        course_name (str): Name of the course
        completion_date (str or datetime): Date of completion
        filename (str): Output filename
        
    Returns:
        str: Path to generated certificate
    """
    
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.units import inch
    from reportlab.pdfgen import canvas as pdf_canvas
    
    if isinstance(completion_date, str):
        try:
            date_obj = datetime.strptime(completion_date, '%Y-%m-%d %H:%M:%S')
            date_str = date_obj.strftime("%B %d, %Y")
        except:
            date_str = datetime.now().strftime("%B %d, %Y")
    else:
        date_str = completion_date.strftime("%B %d, %Y")
    
    # Create PDF
    c = pdf_canvas.Canvas(filename, pagesize=LETTER)
    width, height = LETTER
    
    # Border
    c.setLineWidth(2)
    c.rect(0.5*inch, 0.5*inch, width - 1*inch, height - 1*inch)
    
    # Title
    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(width/2, height - 1.5*inch, "CERTIFICATE OF COMPLETION")
    
    # Content
    c.setFont("Helvetica", 14)
    c.drawCentredString(width/2, height - 2.5*inch, "This certifies that")
    
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(width/2, height - 3.2*inch, student_name)
    
    c.setFont("Helvetica", 14)
    c.drawCentredString(width/2, height - 3.9*inch, "has successfully completed")
    
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width/2, height - 4.5*inch, course_name)
    
    c.setFont("Helvetica", 12)
    c.drawCentredString(width/2, height - 5.5*inch, f"Date: {date_str}")
    
    c.save()
    
    return os.path.abspath(filename)

if __name__ == "__main__":
    # Test certificate generation
    student_name = "John Doe"
    course_name = "Python Programming"
    completion_date = datetime.now()
    
    # Generate certificate
    cert_path = generate_certificate(student_name, course_name, completion_date)
    print(f"Certificate generated: {cert_path}")
