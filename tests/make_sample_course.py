#!/usr/bin/env python3
"""Builds a made-up Canvas export full of planted accessibility barriers, plus clean controls.

  python3 tests/make_sample_course.py OUT.imscc

Everything in it is invented. Needs: python-docx, python-pptx, reportlab, Pillow, pikepdf.
"""
import io, sys, zipfile
from html import escape
from PIL import Image, ImageDraw


def img(text, size=(640, 360), bg="white"):
    im = Image.new("RGB", size, bg); d = ImageDraw.Draw(im)
    d.rectangle([40, 250, 120, 320], fill="#2D5BE3"); d.rectangle([160, 180, 240, 320], fill="#1F6B43")
    d.rectangle([280, 90, 360, 320], fill="#C9361F"); d.text((40, 30), text, fill="black")
    b = io.BytesIO(); im.save(b, "PNG"); b.seek(0); return b


def docx_bad():
    import docx
    from docx.shared import Pt, RGBColor
    d = docx.Document(); d.core_properties.title = ""
    p = d.add_paragraph(); r = p.add_run("Field Lab 1: Stream Sampling"); r.bold = True; r.font.size = Pt(18)
    d.add_paragraph("Read the steps before you leave for the site. Bring gloves and a notebook. " * 4)
    p = d.add_paragraph(); p.add_run("Steps").bold = True
    for s in ("- Label each bottle", "- Fill it below the surface", "- Record the time"): d.add_paragraph(s)
    d.add_picture(img("Sample results"))
    t = d.add_table(rows=3, cols=3)
    for i, row in enumerate([("Site", "pH", "Temp"), ("Bridge", "7.1", "16"), ("Outfall", "6.4", "19")]):
        for j, v in enumerate(row): t.cell(i, j).text = v
    p = d.add_paragraph(); r = p.add_run("Late work loses points."); r.font.color.rgb = RGBColor(0xBB, 0xBB, 0xBB)
    b = io.BytesIO(); d.save(b); return b.getvalue()


def docx_good():
    import docx
    from docx.oxml import OxmlElement
    d = docx.Document(); d.core_properties.title = "Safety rules"
    d.add_heading("Safety rules", 1); d.add_paragraph("Work with a partner."); d.add_heading("Before you go", 2)
    d.add_paragraph("Check the weather.", style="List Bullet"); d.add_picture(img("Map"))
    d.element.body.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr")[0].set("descr", "Map of the three sampling sites")
    t = d.add_table(rows=2, cols=2); t.cell(0, 0).text = "Site"; t.cell(0, 1).text = "Risk"; t.cell(1, 0).text = "Bridge"; t.cell(1, 1).text = "Traffic"
    pr = t.rows[0]._tr.get_or_add_trPr(); h = OxmlElement("w:tblHeader"); pr.append(h)
    b = io.BytesIO(); d.save(b); return b.getvalue()


def pptx_bad():
    from pptx import Presentation
    from pptx.util import Inches
    p = Presentation()
    s = p.slides.add_slide(p.slide_layouts[0]); s.shapes.title.text = "Water Quality"
    s = p.slides.add_slide(p.slide_layouts[6]); s.shapes.add_textbox(Inches(1), Inches(1), Inches(5), Inches(1)).text_frame.text = "What we measure"
    s.shapes.add_picture(img("Chart"), Inches(1), Inches(2), Inches(5))
    for _ in range(2):
        s = p.slides.add_slide(p.slide_layouts[5]); s.shapes.title.text = "Results"
    b = io.BytesIO(); p.save(b); return b.getvalue()


def pdf_scan():
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    b = io.BytesIO(); c = canvas.Canvas(b)
    for i in range(6):
        c.drawImage(ImageReader(img(f"Scanned chapter page {i+1}", (600, 780))), 0, 0, 595, 842); c.showPage()
    c.save(); return b.getvalue()


def pdf_untagged():
    from reportlab.pdfgen import canvas
    b = io.BytesIO(); c = canvas.Canvas(b)
    for i in range(2):
        c.drawString(72, 760, "Course schedule and grading policy for the semester"); c.drawString(72, 730, "Week 1: Watersheds. Week 2: Sampling. Week 3: Lab safety."); c.showPage()
    c.save(); return b.getvalue()


def pdf_tagged():
    import pikepdf
    pdf = pikepdf.open(io.BytesIO(pdf_untagged()))
    pdf.Root.MarkInfo = pikepdf.Dictionary(Marked=True)
    pdf.Root.StructTreeRoot = pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.StructTreeRoot,
        K=pikepdf.Array([pdf.make_indirect(pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H1))])))
    pdf.Root.Lang = pikepdf.String("en-US"); pdf.docinfo["/Title"] = "Schedule"
    pdf.Root.ViewerPreferences = pikepdf.Dictionary(DisplayDocTitle=True)
    b = io.BytesIO(); pdf.save(b); return b.getvalue()


F = "$IMS-CC-FILEBASE$/"
PAGES = {
 "welcome": ("Welcome to the Course", "active", True, f'''
<h1>Welcome!</h1>
<p><img src="{F}banner.png" width="640" height="360"></p>
<p><strong>What you will do</strong></p>
<p>- Take water samples<br>- Test them in the lab<br>- Share what you find</p>
<p>The syllabus is <a href="{F}Schedule.pdf?canvas_download=1">here</a>. Watch the intro video <a href="https://www.youtube.com/watch?v=abc12345678">here</a>.</p>
<p><span style="color: #bbbbbb;">Email me any time.</span></p>'''),
 "module-1-sampling": ("Module 1: Sampling", "active", False, f'''
<h2>Sampling basics</h2>
<h4>Why it matters</h4>
<p>Required tasks are <span style="color: #ff0000;">shown in red</span>.</p>
<p><img src="{F}chart1.png" alt="chart1.png"></p>
<table><tbody><tr><td>Site</td><td>pH</td><td>Temp</td></tr><tr><td>Bridge</td><td>7.1</td><td>16</td></tr><tr><td>Outfall</td><td>6.4</td><td>19</td></tr></tbody></table>
<p><iframe src="https://www.youtube.com/embed/xyz12345678" width="560" height="315"></iframe></p>
<p><a href="{F}Field%20Lab%201.docx?canvas_download=1">Field Lab 1</a> and <a href="{F}Week1.pptx?canvas_download=1">slides</a> and <a href="{F}Chapter%203%20scan.pdf?canvas_download=1">Chapter 3</a></p>
<p><video src="{F}lecture1.mp4" controls="controls"></video></p>
<p><img class="equation_image" src="/equation_images/x%5E2" alt="LaTeX: x^2" data-equation-content="x^2"></p>
<p><img src="{F}equation.png" alt="equation"></p>'''),
 "clean-page": ("Module 1: Safety", "active", False, f'''
<h2>Before you go</h2><p>Read the <a href="{F}Safety%20rules.docx">safety rules (Word)</a>.</p>
<ul><li>Gloves</li><li>Boots</li></ul><p><img src="{F}map.png" alt="Map of three sampling sites along Mill Creek"><img src="{F}line.png" alt="" role="presentation"></p>
<table><caption>Risk by site</caption><thead><tr><th scope="col">Site</th><th scope="col">Risk</th></tr></thead><tbody><tr><td>Bridge</td><td>Traffic</td></tr></tbody></table>
<p><strong>Note:</strong> work with a partner. <span style="color: #595959;">Bring water.</span></p>
<p><iframe title="Video: how to rinse a sample bottle" src="https://www.youtube.com/embed/ok123456789"></iframe></p>
<p><strong>Email: <a href="mailto:teacher@school.example">teacher@school.example</a></strong></p><p><strong>Load = power x time</strong></p><p class="phpally-ignore"><strong>Field motto</strong></p>
<p><a href="https://support.google.com/youtube/answer/189278">YouTube accessibility statement</a> and <a href="https://www.youtube.com/howyoutubeworks/our-commitments/">YouTube privacy policy</a></p>'''),
 "old-draft": ("Old draft", "unpublished", False, '<p><img src="x.png"></p><p><a href="https://example.com">click here</a></p>'),
}
SYLLABUS = '''<p style="font-size: 18pt;">Grading</p><table border="1"><tbody><tr><td><strong>Item</strong></td><td><strong>Weight</strong></td></tr><tr><td>Labs</td><td>60%</td></tr><tr><td>Exam</td><td>40%</td></tr></tbody></table>
<p>Policies: https://example.edu/policies/academic/very/long/address</p><p style="font-size: 8px;">Late work loses 10% a day.</p><p><a href="https://example.edu/help"></a></p>'''
FILES = {"banner.png": lambda: img("banner").getvalue(), "chart1.png": lambda: img("pH by site").getvalue(), "equation.png": lambda: img("a = b").getvalue(),
         "map.png": lambda: img("map").getvalue(), "line.png": lambda: img("", (640, 8)).getvalue(), "Field Lab 1.docx": docx_bad, "Safety rules.docx": docx_good,
         "Week1.pptx": pptx_bad, "Chapter 3 scan.pdf": pdf_scan, "Schedule.pdf": pdf_untagged, "Schedule (tagged).pdf": pdf_tagged,
         "old/Handout 2019.doc": lambda: b"\xd0\xcf\x11\xe0legacy", "old/Unused notes.pdf": pdf_untagged, "lecture1.mp4": lambda: b"\x00\x00\x00\x18ftypmp42"}


def main(out):
    NS = 'xmlns="http://canvas.instructure.com/xsd/cccv1p0"'
    z = zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED)
    res, mods = [], []
    for slug, (title, state, front, body) in PAGES.items():
        z.writestr(f"wiki_content/{slug}.html", f'<html><head><title>{title}</title><meta name="identifier" content="g{slug}"/><meta name="workflow_state" content="{state}"/>{"<meta name=" + chr(34) + "front_page" + chr(34) + " content=" + chr(34) + "true" + chr(34) + "/>" if front else ""}</head><body>{body}</body></html>')
        res.append(f'<resource identifier="g{slug}" type="webcontent" href="wiki_content/{slug}.html"><file href="wiki_content/{slug}.html"/></resource>')
        mods.append(f'<item identifier="i{slug}"><content_type>WikiPage</content_type><workflow_state>{state}</workflow_state><title>{title}</title><identifierref>g{slug}</identifierref></item>')
    z.writestr("glab/lab-report.html", '<html><head><title>Lab report</title></head><body><p>Upload your report. See <a href="https://example.org/rubric">click here</a>.</p><p><img src="$IMS-CC-FILEBASE$/chart1.png" alt="image"></p></body></html>')
    z.writestr("glab/assignment_settings.xml", f'<assignment identifier="glab" {NS}><title>Lab report</title><points_possible>50</points_possible><workflow_state>published</workflow_state></assignment>')
    res.append('<resource identifier="glab" type="associatedcontent/imscc_xmlv1p1/learning-application-resource" href="glab/lab-report.html"><file href="glab/lab-report.html"/></resource>')
    q = escape('<p>What does this graph show?</p><p><img src="$IMS-CC-FILEBASE$/chart1.png"></p>')
    z.writestr("gquiz/assessment_meta.xml", f'<quiz identifier="gquiz" {NS}><title>Module 1 quiz</title><description>&lt;p&gt;Ten minutes.&lt;/p&gt;</description><points_possible>10</points_possible><time_limit>10</time_limit><workflow_state>available</workflow_state></quiz>')
    z.writestr("non_cc_assessments/gquiz.xml.qti", f'<questestinterop><assessment ident="gquiz" title="Module 1 quiz"><section><item ident="q1" title="Question 1"><presentation><material><mattext texttype="text/html">{q}</mattext></material></presentation></item></section></assessment></questestinterop>')
    res.append('<resource identifier="gquiz" type="associatedcontent/imscc_xmlv1p1/learning-application-resource" href="gquiz/assessment_meta.xml"><file href="gquiz/assessment_meta.xml"/><file href="non_cc_assessments/gquiz.xml.qti"/></resource>')
    z.writestr("gdisc.xml", '<topic xmlns="http://www.imsglobal.org/xsd/imsccv1p1/imsdt_v1p1"><title>Introduce yourself</title><text texttype="text/html">&lt;p&gt;Post a photo. &lt;u&gt;Reply to two people.&lt;/u&gt;&lt;/p&gt;</text></topic>')
    res.append('<resource identifier="gdisc" type="imsdt_xmlv1p1"><file href="gdisc.xml"/></resource>')
    for n, f in FILES.items():
        z.writestr("web_resources/" + n, f())
        res.append(f'<resource identifier="f{abs(hash(n))}" type="webcontent" href="web_resources/{escape(n)}"><file href="web_resources/{escape(n)}"/></resource>')
    mods.append('<item identifier="ilab"><content_type>Assignment</content_type><workflow_state>active</workflow_state><title>Lab report</title><identifierref>glab</identifierref></item>')
    mods.append('<item identifier="iq"><content_type>Quizzes::Quiz</content_type><workflow_state>active</workflow_state><title>Module 1 quiz</title><identifierref>gquiz</identifierref></item>')
    z.writestr("course_settings/syllabus.html", f"<html><head><title>Syllabus</title></head><body>{SYLLABUS}</body></html>")
    z.writestr("course_settings/course_settings.xml", f'<course identifier="gc" {NS}><title>Environmental Science (sample)</title><course_code>SAMPLE 101</course_code><default_view>wiki</default_view></course>')
    z.writestr("course_settings/module_meta.xml", f'<modules {NS}><module identifier="m1"><title>Module 1</title><workflow_state>active</workflow_state><items>{"".join(mods)}</items></module></modules>')
    z.writestr("imsmanifest.xml", f'<manifest xmlns="http://www.imsglobal.org/xsd/imsccv1p1/imscp_v1p1"><metadata/><organizations/><resources>{"".join(res)}</resources></manifest>')
    z.close()


if __name__ == "__main__":
    main(sys.argv[1])
