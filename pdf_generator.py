from fpdf import FPDF
import io
import datetime

class LeakPDF(FPDF):
    def header(self):
        # Logo or Top Secret Banner
        self.set_font('helvetica', 'B', 15)
        self.set_text_color(200, 0, 0)
        self.cell(0, 10, 'CONFIDENTIAL - EYES ONLY', border=False, align='C', new_x="LMARGIN", new_y="NEXT")
        self.set_font('helvetica', 'B', 12)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, 'BCCI CREATIVE DEPARTMENT / SCRIPTING SUB-COMMITTEE', border=False, align='C', new_x="LMARGIN", new_y="NEXT")
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.set_text_color(128)
        self.cell(0, 10, f'Page {self.page_no()} - Generated {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', align='C')

def generate_script_pdf(script_content: str) -> bytes:
    pdf = LeakPDF()
    pdf.add_page()
    
    # Watermark text (optional fake watermark)
    pdf.set_font("helvetica", "B", 50)
    pdf.set_text_color(240, 240, 240)
    # We can't easily rotate text in standard FPDF without extensions, so we just add a big text
    pdf.set_xy(30, 100)
    pdf.cell(0, 0, 'LEAKED COPY', align='C')
    
    # Reset to top left for actual content
    pdf.set_xy(10, 40)
    
    # Add title
    pdf.set_font('helvetica', 'B', 16)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, 'UPCOMING MATCH SCRIPT (NEXT 3 OVERS)', new_x="LMARGIN", new_y="NEXT", align='L')
    pdf.ln(5)
    
    # Add content
    # We need to handle unicode characters like emojis that might be in the script.
    # fpdf2 supports a lot, but sometimes fails with complex emojis using standard fonts.
    # We'll replace problematic characters or rely on fpdf2's built-in fallback.
    pdf.set_font('helvetica', '', 11)
    
    # Ensure text is encoded properly or strip out hard characters to avoid fpdf crashes
    safe_text = script_content.encode('latin-1', 'replace').decode('latin-1')
    
    pdf.multi_cell(0, 6, safe_text)
    
    # Output to bytes
    return bytes(pdf.output())
