from fpdf import FPDF
import matplotlib.pyplot as plt
import io

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'IELTS/TOEFL Speaking Practice Report', 0, 1, 'C')

    def chapter_title(self, title):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(5)

    def chapter_body(self, body):
        self.set_font('Arial', '', 12)
        self.multi_cell(0, 10, body)
        self.ln()

def generate_report(analysis_results, band_score, recommendations, visualization_img):
    """
    Generates a PDF report with results, graphs, and tips.
    """
    pdf = PDFReport()
    pdf.add_page()

    # Add text results
    pdf.chapter_title('Analysis Results')
    pdf.chapter_body(f"Band Score: {band_score}")
    pdf.chapter_body(f"WPM: {analysis_results['fluency']['wpm']:.1f}")
    pdf.chapter_body(f"Filler Words: {analysis_results['fluency']['filler_count']}")
    pdf.chapter_body(f"Vocabulary Richness: {analysis_results['vocabulary_richness']:.2f}")
    pdf.chapter_body(f"Grammar Errors: {len(analysis_results['grammar']['errors'])}")

    # Add recommendations
    pdf.chapter_title('Recommendations')
    for rec in recommendations:
        pdf.chapter_body(rec)

    # Add visualization (if provided)
    if visualization_img:
        pdf.add_page()
        pdf.chapter_title('Speech Visualization')
        # Note: Adding image to PDF; assume visualization_img is a file path or bytes
        pdf.image(visualization_img, x=10, y=50, w=180)

    return pdf.output(dest='S').encode('latin-1')  # Return bytes for download
