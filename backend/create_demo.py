from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
out = Path(__file__).parent / "data" / "demo_company.pdf"
doc = SimpleDocTemplate(str(out), pagesize=letter)
styles = getSampleStyleSheet(); story=[]
content = [
("Virlanta Labs — 2025 Company Brief", "Virlanta Labs is a fictional software company focused on analytics products for small businesses."),
("Financial Performance", "Revenue reached $4.8 million in 2025, compared with $3.2 million in 2024. The company attributed growth to expansion of its analytics subscription."),
("Products", "The main products are InsightHub, Campaign Lens, and StorePulse. InsightHub is the flagship analytics dashboard."),
("Challenges", "The company identified customer acquisition costs, onboarding complexity, and competition in the analytics market as its main challenges."),
("Marketing Strategy", "The marketing strategy emphasizes educational content, partner referrals, and targeted campaigns for growing local businesses."),
]
for h,p in content:
    story += [Paragraph(h, styles['Heading1']), Paragraph(p, styles['BodyText']), Spacer(1, 20)]
doc.build(story)
print(out)
