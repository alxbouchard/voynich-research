"""Optional private inspection grids. No network access or matching key on the sheets."""
import argparse
import io
from pathlib import Path

from corpus import all_orders, validate_files


def export(folder, out):
    import fitz
    from reportlab.pdfgen import canvas
    count = validate_files(folder)
    print("Verified", count, "JPEG files", flush=True)
    for reader, items in all_orders().items():
        dest = out / reader
        dest.mkdir(parents=True, exist_ok=False)
        width, height = 290, 360
        for n in range(0, len(items), 20):
            buf = io.BytesIO()
            pdf = canvas.Canvas(buf, pagesize=(width * 5, height * 4), invariant=1)
            pdf.setTitle("Visibility")
            for j, key in enumerate(items[n:n + 20]):
                x, y = width * (j % 5), height * (3 - j // 5)
                pdf.setFillColorRGB(.94, .96, .97)
                pdf.rect(x + 1, y + 1, width - 2, height - 2, fill=1, stroke=0)
                pdf.setFont("Helvetica-Bold", 15)
                pdf.setFillColorRGB(.04, .16, .22)
                pdf.drawCentredString(x + width / 2, y + 340, f"{n + j + 1:03}")
                result = pdf.drawImage(str(folder / (key + ".jpg")), x+20, y+6,
                                       width-38, 326, preserveAspectRatio=True)
                iw, ih = result
                fac = min((width-38)/iw, 326/ih)
                x0 = x + 20 + (width - 38 - iw * fac) / 2
                y0 = y + 6 + (326 - ih * fac) / 2
                pdf.setStrokeColorRGB(.07, .22, .28)
                pdf.setFont("Helvetica", 9)
                for frac in (0, .5, .6, .7, .8, .9, 1):
                    tick = y0 + (1-frac)*ih*fac
                    pdf.line(x0-4, tick, x0, tick)
                    if frac not in (0, 1):
                        pdf.drawRightString(x0-5, tick-3, str(int(100*frac)))
            pdf.showPage()
            pdf.save()
            with fitz.open(stream=buf.getvalue(), filetype="pdf") as doc:
                doc[0].get_pixmap().save(str(dest / f"{1+n//20:02}.png"))
        print("Ready", reader, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("jpeg", type=Path)
    ap.add_argument("new_directory", type=Path)
    args = ap.parse_args()
    export(args.jpeg, args.new_directory)
