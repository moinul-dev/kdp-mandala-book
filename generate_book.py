import os
import math
import random
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib import colors

# Output directory
os.makedirs("output/mandalas", exist_ok=True)

# 1. Generate 50 Unique, Clean, Closed-Path Symmetrical Mandalas (2550x2550 px @ 300 DPI)
def draw_mandala(filepath, seed, gold_mode=False):
    random.seed(seed)
    size = 2550
    bg_color = (13, 24, 48, 255) if gold_mode else (255, 255, 255, 255)
    fg_color = (212, 175, 55, 255) if gold_mode else (0, 0, 0, 255)

    img = Image.new("RGBA", (size, size), bg_color)
    draw = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2

    symmetries = [8, 10, 12, 16, 18, 20, 24]
    n_sym = random.choice(symmetries)
    num_rings = random.randint(6, 9)
    max_r = 1140
    min_r = 120
    radii = [min_r + (max_r - min_r) * (i / num_rings) for i in range(num_rings + 1)]

    # Outer double border ring
    draw.ellipse([cx - max_r - 25, cy - max_r - 25, cx + max_r + 25, cy + max_r + 25], outline=fg_color, width=10)
    draw.ellipse([cx - max_r, cy - max_r, cx + max_r, cy + max_r], outline=fg_color, width=6)

    for idx in range(num_rings):
        r_in = radii[idx]
        r_out = radii[idx + 1]
        r_mid = (r_in + r_out) / 2
        style = random.choice(["petals", "lotus", "geometric_star", "scallops", "diamonds", "beads"])
        ring_sym = n_sym if idx % 2 == 0 else n_sym * random.choice([1, 2])
        step = 2 * math.pi / ring_sym

        # Base ring circle
        draw.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], outline=fg_color, width=6)

        for i in range(ring_sym):
            a0 = i * step
            a1 = (i + 0.5) * step
            a2 = (i + 1.0) * step

            if style == "petals":
                p0 = (cx + r_in * math.cos(a0), cy + r_in * math.sin(a0))
                p_left = (cx + r_mid * math.cos(a0 + step * 0.15), cy + r_mid * math.sin(a0 + step * 0.15))
                p_tip = (cx + r_out * math.cos(a1), cy + r_out * math.sin(a1))
                p_right = (cx + r_mid * math.cos(a2 - step * 0.15), cy + r_mid * math.sin(a2 - step * 0.15))
                p2 = (cx + r_in * math.cos(a2), cy + r_in * math.sin(a2))
                draw.polygon([p0, p_left, p_tip, p_right, p2], outline=fg_color, width=6)

            elif style == "lotus":
                p0 = (cx + r_in * math.cos(a0), cy + r_in * math.sin(a0))
                p_tip = (cx + r_out * math.cos(a1), cy + r_out * math.sin(a1))
                p2 = (cx + r_in * math.cos(a2), cy + r_in * math.sin(a2))
                p_inner_tip = (cx + (r_in + (r_out - r_in) * 0.55) * math.cos(a1), cy + (r_in + (r_out - r_in) * 0.55) * math.sin(a1))
                draw.polygon([p0, p_tip, p2], outline=fg_color, width=6)
                draw.polygon([p0, p_inner_tip, p2], outline=fg_color, width=5)

            elif style == "geometric_star":
                p0 = (cx + r_in * math.cos(a0), cy + r_in * math.sin(a0))
                p_tip = (cx + r_out * math.cos(a1), cy + r_out * math.sin(a1))
                p2 = (cx + r_in * math.cos(a2), cy + r_in * math.sin(a2))
                draw.line([p0, p_tip, p2], fill=fg_color, width=6)

            elif style == "scallops":
                arc_cx = cx + r_in * math.cos(a1)
                arc_cy = cy + r_in * math.sin(a1)
                arc_r = (r_out - r_in) * 0.85
                bbox = [arc_cx - arc_r, arc_cy - arc_r, arc_cx + arc_r, arc_cy + arc_r]
                deg_start = math.degrees(a1) - 85
                deg_end = math.degrees(a1) + 85
                draw.arc(bbox, start=deg_start, end=deg_end, fill=fg_color, width=6)

            elif style == "diamonds":
                p_in = (cx + r_in * math.cos(a1), cy + r_in * math.sin(a1))
                p_l = (cx + r_mid * math.cos(a0), cy + r_mid * math.sin(a0))
                p_out = (cx + r_out * math.cos(a1), cy + r_out * math.sin(a1))
                p_r = (cx + r_mid * math.cos(a2), cy + r_mid * math.sin(a2))
                draw.polygon([p_in, p_l, p_out, p_r], outline=fg_color, width=6)

            elif style == "beads":
                bx = cx + r_mid * math.cos(a1)
                by = cy + r_mid * math.sin(a1)
                br = min((r_out - r_in) * 0.36, (2 * math.pi * r_mid / ring_sym) * 0.38)
                draw.ellipse([bx - br, by - br, bx + br, by + br], outline=fg_color, width=6)

    # Center core flower
    draw.ellipse([cx - min_r, cy - min_r, cx + min_r, cy + min_r], outline=fg_color, width=7)
    draw.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], outline=fg_color, width=6)

    if not gold_mode:
        img = img.convert("RGB")
    img.save(filepath, dpi=(300, 300))

print("Generating 50 unique mandalas + cover mandala...")
mandala_paths = []
for idx in range(1, 51):
    path = f"output/mandalas/mandala_{idx:02d}.png"
    draw_mandala(path, seed=1000 + idx * 17, gold_mode=False)
    mandala_paths.append(path)

cover_mandala_path = "output/mandalas/cover_mandala_gold.png"
draw_mandala(cover_mandala_path, seed=9999, gold_mode=True)

# 2. Build 104-Page KDP Interior PDF (8.5 x 11 inches, No Bleed)
W, H = 8.5 * inch, 11.0 * inch
c = canvas.Canvas("output/KDP_Interior_104_Pages.pdf", pagesize=(W, H))
c.setTitle("Stress Relief Mandala Coloring Book for Adults")
c.setAuthor("Md Moinul Islam")

# Page 1: Title Page
c.setStrokeColor(colors.black)
c.setLineWidth(2)
c.rect(0.65 * inch, 0.65 * inch, W - 1.3 * inch, H - 1.3 * inch)
c.setLineWidth(0.75)
c.rect(0.73 * inch, 0.73 * inch, W - 1.46 * inch, H - 1.46 * inch)

c.setFont("Helvetica-Bold", 28)
c.drawCentredString(W / 2, 9.35 * inch, "STRESS RELIEF")
c.drawCentredString(W / 2, 8.90 * inch, "MANDALA COLORING BOOK")
c.setFont("Helvetica-Bold", 22)
c.drawCentredString(W / 2, 8.45 * inch, "FOR ADULTS")

c.setFont("Helvetica", 11)
c.drawCentredString(W / 2, 7.95 * inch, "50 Intricate & Relaxing Floral, Geometric, and Mindful Patterns")
c.drawCentredString(W / 2, 7.72 * inch, "for Anxiety Relief, Meditation, and Creativity (Single-Sided Pages)")

c.drawImage(mandala_paths[0], (W - 4.6 * inch) / 2, 2.5 * inch, width=4.6 * inch, height=4.6 * inch)

c.setFont("Helvetica-Bold", 14)
c.drawCentredString(W / 2, 1.55 * inch, "Md Moinul Islam")
c.showPage()

# Page 2: Copyright & Belongs To Page
c.setFont("Helvetica-Bold", 16)
c.drawCentredString(W / 2, 7.6 * inch, "This Coloring Book Belongs To:")
c.setLineWidth(1)
c.line(2.2 * inch, 7.05 * inch, 6.3 * inch, 7.05 * inch)

c.setFont("Helvetica", 10)
c.drawCentredString(W / 2, 2.3 * inch, "Copyright © 2026 Md Moinul Islam. All Rights Reserved.")
c.drawCentredString(W / 2, 2.08 * inch, "No part of this publication may be reproduced, distributed, or transmitted in any form")
c.drawCentredString(W / 2, 1.88 * inch, "without the prior written permission of the author.")
c.drawCentredString(W / 2, 1.60 * inch, "Printed in the United States of America")
c.showPage()

# Page 3: Color Test Page (20 Labeled Boxes)
c.setFont("Helvetica-Bold", 22)
c.drawCentredString(W / 2, 9.75 * inch, "COLOR TEST PAGE")
c.setFont("Helvetica", 11)
c.drawCentredString(W / 2, 9.42 * inch, "Test your markers, gel pens, and colored pencils before you begin coloring.")

labels = [
    "Crimson", "Coral", "Amber", "Sunshine",
    "Lime", "Emerald", "Teal", "Sky Blue",
    "Navy", "Violet", "Lavender", "Magenta",
    "Rose", "Peach", "Tan", "Brown",
    "Warm Gray", "Cool Gray", "Black", "Favorite"
]
cols, rows = 4, 5
box_w, box_h = 1.45 * inch, 1.15 * inch
gap_x, gap_y = 0.35 * inch, 0.42 * inch
start_x = (W - (cols * box_w + (cols - 1) * gap_x)) / 2
start_y = 7.75 * inch

for idx, label in enumerate(labels):
    r = idx // cols
    col = idx % cols
    bx = start_x + col * (box_w + gap_x)
    by = start_y - r * (box_h + gap_y)
    c.setLineWidth(1.2)
    c.rect(bx, by, box_w, box_h)
    c.setFont("Helvetica", 9.5)
    c.drawCentredString(bx + box_w / 2, by - 0.18 * inch, label)
c.showPage()

# Page 4: Intentionally Blank Page
c.showPage()

# Pages 5 to 104: 50 Mandalas (Odd Right-Hand Pages) + 50 Backing Quote Pages (Even Left-Hand Pages)
quotes = [
    "Breathe in calm. Breathe out tension.",
    "Let each color be a moment of peace.",
    "There is beauty in taking your time.",
    "A quiet mind makes room for creativity.",
    "One gentle breath at a time.",
    "Allow yourself to pause and begin again.",
    "Small moments of calm matter.",
    "Let your thoughts settle like petals.",
    "Create without judgment; enjoy the process.",
    "Peace grows in the space you give it."
]

for i in range(50):
    # Odd Page: Mandala Artwork (Safe margin >= 0.75 inch)
    img_size = 6.9 * inch
    c.drawImage(mandala_paths[i], (W - img_size) / 2, (H - img_size) / 2, width=img_size, height=img_size)
    c.showPage()

    # Even Page: Light-Gray Border + Calming Quote at Bottom
    c.setStrokeColor(colors.Color(0.82, 0.82, 0.82))
    c.setLineWidth(1)
    c.rect(0.65 * inch, 0.65 * inch, W - 1.3 * inch, H - 1.3 * inch)
    c.setFillColor(colors.Color(0.35, 0.35, 0.35))
    c.setFont("Helvetica-Oblique", 11)
    c.drawCentredString(W / 2, 1.15 * inch, quotes[i % len(quotes)])
    c.setFillColor(colors.black)
    c.showPage()

c.save()

# 3. Build Full Wrap-Around KDP Paperback Cover PDF (17.4842 x 11.25 inches)
CW, CH = 17.4842 * inch, 11.25 * inch
spine_w = 0.2342 * inch
bleed = 0.125 * inch
trim_w = 8.5 * inch

cov = canvas.Canvas("output/KDP_Full_Cover_104_Pages.pdf", pagesize=(CW, CH))
cov.setTitle("Stress Relief Mandala Coloring Book for Adults - Cover")
cov.setAuthor("Md Moinul Islam")

navy = colors.Color(13/255, 24/255, 48/255)
gold = colors.Color(212/255, 175/255, 55/255)
white = colors.white

# Full Midnight Navy Background
cov.setFillColor(navy)
cov.rect(0, 0, CW, CH, fill=1, stroke=0)

# Front Cover Center X
front_left = bleed + trim_w + spine_w
front_cx = front_left + trim_w / 2

# Gold Decorative Borders on Front Cover
cov.setStrokeColor(gold)
cov.setLineWidth(2.2)
cov.rect(front_left + 0.45 * inch, bleed + 0.45 * inch, trim_w - 0.9 * inch, 11.0 * inch - 0.9 * inch)
cov.setLineWidth(0.8)
cov.rect(front_left + 0.55 * inch, bleed + 0.55 * inch, trim_w - 1.1 * inch, 11.0 * inch - 1.1 * inch)

# Front Cover Typography
cov.setFillColor(gold)
cov.setFont("Helvetica-Bold", 32)
cov.drawCentredString(front_cx, 9.65 * inch, "STRESS RELIEF")
cov.setFillColor(white)
cov.setFont("Helvetica-Bold", 24)
cov.drawCentredString(front_cx, 9.15 * inch, "MANDALA COLORING BOOK")
cov.setFillColor(gold)
cov.setFont("Helvetica-Bold", 20)
cov.drawCentredString(front_cx, 8.72 * inch, "FOR ADULTS")

cov.setFillColor(white)
cov.setFont("Helvetica", 11.5)
cov.drawCentredString(front_cx, 8.25 * inch, "50 Intricate & Relaxing Floral, Geometric, and Mindful Patterns")

# Featured Gold Mandala Centerpiece
cov.drawImage(cover_mandala_path, front_cx - 2.65 * inch, 2.55 * inch, width=5.3 * inch, height=5.3 * inch, mask='auto')

cov.setFillColor(gold)
cov.setFont("Helvetica-Bold", 15)
cov.drawCentredString(front_cx, 1.45 * inch, "Md Moinul Islam")

# Back Cover Layout
back_left = bleed
back_cx = back_left + trim_w / 2

cov.setStrokeColor(gold)
cov.setLineWidth(1.5)
cov.rect(back_left + 0.45 * inch, bleed + 0.45 * inch, trim_w - 0.9 * inch, 11.0 * inch - 0.9 * inch)

cov.setFillColor(gold)
cov.setFont("Helvetica-Bold", 18)
cov.drawCentredString(back_cx, 9.65 * inch, "FIND YOUR MOMENT OF CALM")

cov.setFillColor(white)
cov.setFont("Helvetica", 11.5)
blurb_lines = [
    "Step away from the daily noise and enter a peaceful world of mindful",
    "creativity. This collection of 50 unique mandala patterns invites you",
    "to slow down, focus, and enjoy the simple pleasure of coloring.",
    "",
    "• 50 Original Floral, Lotus, Star & Geometric Mandala Designs",
    "• Single-Sided Pages with Calming Quotes to Prevent Bleed-Through",
    "• Bonus Color Test Page Included for Markers, Pens & Pencils"
]
ty = 9.15 * inch
for line in blurb_lines:
    cov.drawCentredString(back_cx, ty, line)
    ty -= 0.26 * inch

# 2x2 Preview Grid of 4 Sample Mandalas on Back Cover (White Cards with Gold Frame)
sample_indices = [1, 7, 14, 24]
card_size = 2.05 * inch
gap = 0.35 * inch
grid_w = 2 * card_size + gap
grid_x0 = back_cx - grid_w / 2
grid_y0 = 4.65 * inch

for idx, m_idx in enumerate(sample_indices):
    r = idx // 2
    col = idx % 2
    px = grid_x0 + col * (card_size + gap)
    py = grid_y0 - r * (card_size + gap)
    cov.setFillColor(white)
    cov.setStrokeColor(gold)
    cov.setLineWidth(1.5)
    cov.rect(px, py, card_size, card_size, fill=1, stroke=1)
    cov.drawImage(mandala_paths[m_idx], px + 0.08 * inch, py + 0.08 * inch, width=card_size - 0.16 * inch, height=card_size - 0.16 * inch)

# Leave bottom-right barcode area (2.0 x 1.2 inches) clear on Back Cover for KDP Barcode
cov.save()
print("All files generated successfully!")
