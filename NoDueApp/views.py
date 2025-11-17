from transformers import AutoTokenizer, RagRetriever
import torch
from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
import os
import pickle
import pymysql
from django.core.files.storage import FileSystemStorage
import io
import base64
import numpy as np
import matplotlib.pyplot as plt
import smtplib
import pandas as pd
from datetime import date, datetime
import random
from matplotlib.backends.backend_pdf import PdfPages
import hashlib
import numpy as np
from numpy import dot
from numpy.linalg import norm
import os
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

global uname, dept, df, cleared, student_year, student_name_global, student_course_global

# Initialize global variables
uname = ""
dept = ""
df = []
cleared = "no"
student_year = ""
student_name_global = ""
student_course_global = ""

global tokenizer, retriever, model
tokenizer = AutoTokenizer.from_pretrained("facebook/rag-sequence-nq")
model = RagRetriever.from_pretrained("facebook/rag-sequence-nq", index_name="exact", use_dummy_dataset=True)
#model = RagSequenceForGeneration.from_pretrained("facebook/rag-token-nq", retriever=retriever)

def sendEmail(email, msg):
    em = []
    em.append(email)
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as connection:
        email_address = 'kaleem202120@gmail.com'
        email_password = 'xyljzncebdxcubjq'
        connection.login(email_address, email_password)
        connection.sendmail(from_addr="kaleem202120@gmail.com", to_addrs=em, msg=msg)

def getMail(student):
    email = ""
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select email from student where student_id='"+student+"'")
        rows = cur.fetchall()
        for row in rows:
            email = row[0]
            break
    sendEmail(email, "Your no due certificate generated and can be downloaded by login to appplication")    

def getTotalFee(student, year):
    library = 0
    hostel = 0
    tution = 0
    exam = 0
    lab = 0
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select library_fee,hostel_fee,tution_fee,exam_fee,lab_hod_fee from student where student_id='"+student+"' and course_year='"+year+"'")
        rows = cur.fetchall()
        for row in rows:
            library = row[0]
            hostel = row[1]
            tution = row[2]
            exam = row[3]
            lab = row[4]
            break
    return library, hostel, tution, exam, lab

def getPaidFee(student, year):
    library = 0
    hostel = 0
    tution = 0
    exam = 0
    lab = 0
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select sum(amount) from payments where paying_dept='Accounts' and student_id='"+student+"' and course_year='"+year+"'")
        rows = cur.fetchall()
        for row in rows:
            tution = row[0]
            break
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select sum(amount) from payments where paying_dept='Library' and student_id='"+student+"' and course_year='"+year+"'")
        rows = cur.fetchall()
        for row in rows:
            library = row[0]
            break
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select sum(amount) from payments where paying_dept='Hostel' and student_id='"+student+"' and course_year='"+year+"'")
        rows = cur.fetchall()
        for row in rows:
            hostel = row[0]
            break
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select sum(amount) from payments where paying_dept='Exam Fee Dept' and student_id='"+student+"' and course_year='"+year+"'")
        rows = cur.fetchall()
        for row in rows:
            exam = row[0]
            break
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select sum(amount) from payments where paying_dept='HOD Lab Returns' and student_id='"+student+"' and course_year='"+year+"'")
        rows = cur.fetchall()
        for row in rows:
            lab = row[0]
            break
    if tution is None:
        tution = 0
    if library is None:
        library = 0
    if exam is None:
        exam = 0
    if hostel is None:
        hostel = 0
    if lab is None:
        lab = 0    
    return library, hostel, tution, exam, lab

def getStudentDetails(student_id, year):
    """Get student name and course details from database"""
    student_name = ""
    course = ""
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select student_name, course from student where student_id='"+student_id+"' and course_year='"+year+"'")
        rows = cur.fetchall()
        for row in rows:
            student_name = row[0] if row[0] else ""
            course = row[1] if row[1] else ""
            break
    return student_name, course

def add_border(canvas, doc):
    """Add decorative border to the certificate"""
    canvas.saveState()
    # Outer border
    canvas.setStrokeColor(HexColor('#1a237e'))
    canvas.setLineWidth(3)
    canvas.rect(0.5*inch, 0.5*inch, A4[0]-1*inch, A4[1]-1*inch)
    # Inner decorative border
    canvas.setStrokeColor(HexColor('#283593'))
    canvas.setLineWidth(1)
    canvas.rect(0.6*inch, 0.6*inch, A4[0]-1.2*inch, A4[1]-1.2*inch)
    canvas.restoreState()

def getCertificate(student_id, student_name, course, year, fee_data):
    """Generate a professional No Due Certificate PDF"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, 
                            rightMargin=0.75*inch, leftMargin=0.75*inch,
                            topMargin=0.5*inch, bottomMargin=0.5*inch,
                            onFirstPage=add_border, onLaterPages=add_border)
    
    # Get the path to the logo image
    current_dir = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.join(current_dir, 'static', 'logo_red.png')
    
    # Container for the 'Flowable' objects
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=HexColor('#1a237e'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=18,
        textColor=HexColor('#283593'),
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=12,
        textColor=HexColor('#000000'),
        spaceAfter=12,
        alignment=TA_LEFT,
        fontName='Helvetica'
    )
    
    center_style = ParagraphStyle(
        'CenterStyle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=HexColor('#000000'),
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica'
    )
    
    # College Logo
    elements.append(Spacer(1, 0.3*inch))
    if os.path.exists(logo_path):
        try:
            logo = Image(logo_path, width=3*inch, height=1*inch, kind='proportional')
            # Center the logo using a table
            logo_table = Table([[logo]], colWidths=[A4[0] - 1.5*inch])
            logo_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            elements.append(logo_table)
            elements.append(Spacer(1, 0.3*inch))
        except Exception as e:
            # Fallback to text if image fails to load
            college_name = Paragraph("COLLEGE OF ENGINEERING & TECHNOLOGY", heading_style)
            elements.append(college_name)
            elements.append(Spacer(1, 0.3*inch))
    else:
        # Fallback to text if logo file doesn't exist
        college_name = Paragraph("COLLEGE OF ENGINEERING & TECHNOLOGY", heading_style)
        elements.append(college_name)
        elements.append(Spacer(1, 0.3*inch))
    
    # Certificate Title
    title = Paragraph("NO DUE CERTIFICATE", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.3*inch))
    
    # Certificate Body
    student_display_name = student_name if student_name else f"Student ID: {student_id}"
    course_display = course if course else "the course"
    
    cert_text = f"This is to certify that <b>{student_display_name}</b> (Student ID: <b>{student_id}</b>), " \
                f"pursuing <b>{course_display}</b> in the academic year <b>{year}</b>, has cleared all dues " \
                f"pertaining to the following departments:"
    
    cert_para = Paragraph(cert_text, body_style)
    elements.append(cert_para)
    elements.append(Spacer(1, 0.2*inch))
    
    # Fee Details Table
    header_style = ParagraphStyle(
        'HeaderStyle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.whitesmoke,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    USE_RUPEE_SYMBOL = False  # Set to True to use ₹ symbol
    
    if USE_RUPEE_SYMBOL:
        rupee_char = '₹'  # Unicode U+20B9
        total_header = f'Total Fee ({rupee_char})'
        paid_header = f'Paid Fee ({rupee_char})'
    else:
        # Using 'Rs.' which is universally supported
        total_header = 'Total Fee (Rs.)'
        paid_header = 'Paid Fee (Rs.)'
    
    table_data = [[
        Paragraph('Fee Type', header_style),
        Paragraph(total_header, header_style),
        Paragraph(paid_header, header_style),
        Paragraph('Status', header_style)
    ]]
    
    for row in fee_data[1:]:  # Skip the first row (Student ID row)
        fee_type = str(row[0])
        total_fee = str(row[1]) if len(row) > 1 else "0"
        paid_fee = str(row[2]) if len(row) > 2 else "0"
        status = str(row[3]) if len(row) > 3 else "N/A"
        
        # Format status with color indication
        if status == "Cleared":
            status_text = f'<font color="green"><b>{status}</b></font>'
        else:
            status_text = f'<font color="red"><b>{status}</b></font>'
        
        table_data.append([
            Paragraph(fee_type, body_style),
            Paragraph(total_fee, center_style),
            Paragraph(paid_fee, center_style),
            Paragraph(status_text, center_style)
        ])
    
    # Create table
    fee_table = Table(table_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    fee_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1a237e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), HexColor('#e8eaf6')),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 1), (-1, -1), 11),
    ]))
    
    elements.append(fee_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Declaration
    declaration = Paragraph(
        "This certificate is issued on the basis that all dues have been cleared and verified by the respective departments.",
        body_style
    )
    elements.append(declaration)
    elements.append(Spacer(1, 0.4*inch))
    
    # Certificate Number and Date
    cert_hash = hashlib.sha256((student_id + " No Due Certificate " + year).encode()).hexdigest()[:15]
    cert_date = datetime.now().strftime("%d %B %Y")
    
    cert_info = Paragraph(
        f"<b>Certificate No:</b> {cert_hash}<br/>"
        f"<b>Date of Issue:</b> {cert_date}",
        body_style
    )
    elements.append(cert_info)
    elements.append(Spacer(1, 0.5*inch))
    
    # Signatures section
    signature_data = [
        ['', '', ''],
        ['_________________', '_________________', '_________________'],
        ['Accounts Department', 'Library Department', 'Hostel Department'],
        ['', '', ''],
        ['_________________', '_________________', ''],
        ['Exam Fee Department', 'HOD Lab Returns', ''],
        ['', '', ''],
        ['', '', '_________________'],
        ['', '', 'Registrar/Principal']
    ]
    
    sig_table = Table(signature_data, colWidths=[2.5*inch, 2.5*inch, 2.5*inch])
    sig_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica'),
        ('FONTNAME', (0, 2), (-1, 2), 'Helvetica'),
        ('FONTNAME', (0, 4), (-1, 4), 'Helvetica'),
        ('FONTNAME', (0, 5), (-1, 5), 'Helvetica'),
        ('FONTNAME', (0, 8), (-1, 8), 'Helvetica-Bold'),
    ]))
    
    elements.append(sig_table)
    
    # Build PDF
    doc.build(elements)
    
    # Get the value of the BytesIO buffer
    pdf_data = buffer.getvalue()
    buffer.close()
    
    name = f"{student_id}_no_due_certificate.pdf"
    return name, pdf_data

def Download(request):
    if request.method == 'GET':
        global uname, dept, df, cleared, student_year, student_name_global, student_course_global
        if cleared == "yes":
            # Get student details if not already stored
            try:
                if not student_name_global or not student_course_global or not student_year:
                    student_name_global, student_course_global = getStudentDetails(uname, student_year)
            except:
                student_name_global, student_course_global = getStudentDetails(uname, student_year)
            
            name, data = getCertificate(uname, student_name_global, student_course_global, student_year, df)
            response = HttpResponse(data, content_type='application/pdf')
            response['Content-Disposition'] = 'attachment; filename='+name
            return response
        else:
            output = "<font size=3 color=red>Due is NOT Cleared</font>"
            context= {'data':output}
            return render(request,'StudentScreen.html', context) 

def GenerateNoDueAction(request):
    if request.method == 'POST':
        global uname, dept, df, cleared, student_year, student_name_global, student_course_global
        student = request.POST.get('t1', False)
        year = request.POST.get('t2', False)
        student_year = year
        # Get student details
        student_name_global, student_course_global = getStudentDetails(student, year)
        inputs = tokenizer(student+" "+year, return_tensors="pt")
        input_ids = inputs["input_ids"]
        #due_detect = model.question_encoder(input_ids)[0]
        output = '<font size=3 color=black>Student Id = '+student+"</font><br/>"
        output += '<font size=3 color=black>Course Year = '+year+"</font><br/><br/>"
        output+='<table border=1 align=center width=100%><tr><th><font size="3" color="black">Fee Type</th><th><font size="3" color="black">Total Fee</th>'
        output+='<th><font size="3" color="black">Paid Fee</th><th><font size="3" color="black">Due Status</th></tr>'
        total_library, total_hostel, total_tution, total_exam, total_lab = getTotalFee(student, year)
        paid_library, paid_hostel, paid_tution, paid_exam, paid_lab = getPaidFee(student, year)
        status = "none"
        df = []
        signed = student+" No Due Certificate"
        df.append(["Student Id", student, "Year : "+year, "Signed : "+hashlib.sha256(signed.encode()).hexdigest()[0:15]])
        if total_library != 0 and total_hostel != 0 and  total_tution != 0 and  total_exam != 0 and  total_lab != 0:
            output+='<tr><td><font size="3" color="black">Tution Fee</td><td><font size="3" color="black">'+str(total_tution)+'</td><td><font size="3" color="black">'+str(paid_tution)+'</td>' 
            if paid_tution >= total_tution:
                output+='<td><font size="3" color="Green">Cleared</td></tr>'
                signed = "Cleared"
            else:
                output+='<td><font size="3" color="red">Not Cleared</td></tr>'
                status = "Pending"
                signed = "Not Cleared"
            df.append(["Tution Fee", total_tution, paid_tution, signed])    
            output+='<tr><td><font size="3" color="black">Library Fee</td><td><font size="3" color="black">'+str(total_library)+'</td><td><font size="3" color="black">'+str(paid_library)+'</td>' 
            if paid_library >= total_library:
                output+='<td><font size="3" color="Green">Cleared</td></tr>'
                signed = "Cleared"
            else:
                output+='<td><font size="3" color="red">Not Cleared</td></tr>'
                status = "Pending"
                signed = "Not Cleared"
            df.append(["Library Fee", total_library, paid_library, signed])     
            output+='<tr><td><font size="3" color="black">Hostel Fee</td><td><font size="3" color="black">'+str(total_hostel)+'</td><td><font size="3" color="black">'+str(paid_hostel)+'</td>' 
            if paid_hostel >= total_hostel:
                output+='<td><font size="3" color="Green">Cleared</td></tr>'
                signed = "Cleared"
            else:
                status = "Pending"
                signed = "Not Cleared"
                output+='<td><font size="3" color="red">Not Cleared</td></tr>'
            df.append(["Hostel Fee", total_hostel, paid_hostel, signed]) 
            output+='<tr><td><font size="3" color="black">Exam Fee</td><td><font size="3" color="black">'+str(total_exam)+'</td><td><font size="3" color="black">'+str(paid_exam)+'</td>' 
            if paid_exam >= total_exam:
                signed = "Cleared"
                output+='<td><font size="3" color="Green">Cleared</td></tr>'
            else:
                status = "Pending"
                signed = "Not Cleared"
                output+='<td><font size="3" color="red">Not Cleared</td></tr>'
            df.append(["Exam Fee", total_exam, paid_exam, signed])     
            output+='<tr><td><font size="3" color="black">Lab Returns HOD Fee</td><td><font size="3" color="black">'+str(total_lab)+'</td><td><font size="3" color="black">'+str(paid_lab)+'</td>' 
            if paid_lab >= total_lab:
                signed = "Cleared"
                output+='<td><font size="3" color="Green">Cleared</td></tr>'
            else:
                status = "Pending"
                signed = "Not Cleared"
                output+='<td><font size="3" color="red">Not Cleared</td></tr>'
            df.append(["Lab Returns HOD Fee",total_lab, paid_lab, signed])
            if status == "none":
                cleared = "yes"
                getMail(uname)
            else:
                cleared = "no"
        else:
            output = '<font size=3 color=red>No Fee Structure Found</font><br/>'
            cleared = "no"
        context= {'data':output}
        return render(request, 'StudentScreen.html', context)    

def GenerateNoDue(request):
    if request.method == 'GET':
        global uname
        output = '<tr><td><font size="3" color="black">Student&nbsp;ID</td><td><input type="text" name="t1" size="30" value="'+uname+'" readonly/></td></tr>'
        context= {'data1':output}
        return render(request, 'GenerateNoDue.html', context)        

def ViewStudents(request):
    if request.method == 'GET':
        output = ''
        output+='<table border=1 align=center width=100%><tr><th><font size="3" color="black">Student ID</th><th><font size="3" color="black">Student Name</th>'
        output+='<th><font size="3" color="black">Course Name</th><th><font size="3" color="black">Course Year</th>'
        output+='<th><font size="3" color="black">Library Fee</th><th><font size="3" color="black">Hostel Fee</th>'
        output+='<th><font size="3" color="black">Tution Fee</th>'
        output+='<th><font size="3" color="black">Exam Fee</th><th><font size="3" color="black">Lab Returns HOD Fee</th></tr>'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select * from student")
            rows = cur.fetchall()
            for row in rows:
                output+='<tr>'
                output+='<td><font size="3" color="black">'+row[0]+'</td><td><font size="3" color="black">'+str(row[1])+'</td>'
                output+='<td><font size="3" color="black">'+row[5]+'</td><td><font size="3" color="black">'+row[6]+'</td>'
                output+='<td><font size="3" color="black">'+str(row[8])+'</td><td><font size="3" color="black">'+str(row[9])+'</td>'
                output+='<td><font size="3" color="black">'+str(row[10])+'</td>'
                output+='<td><font size="3" color="black">'+str(row[11])+'</td>'
                output+='<td><font size="3" color="black">'+str(row[12])+'</td></tr>'
        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'EmployeeScreen.html', context) 

def AcceptFeeAction(request):
    if request.method == 'POST':
        global uname, dept
        student = request.POST.get('t1', False)
        fee = request.POST.get('t2', False)
        year = request.POST.get('t3', False)
        dd = str(date.today())
        query = "INSERT INTO payments VALUES('"+student+"','"+year+"','"+dept+"','"+fee+"','"+dd+"')"
        db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        db_cursor = db_connection.cursor()
        db_cursor.execute(query)
        db_connection.commit()
        status = "<font size=3 color=red>Database error occured</font>"
        if db_cursor.rowcount == 1:
            status = "<font size=3 color=blue>"+dept+" fee successfully accepted from student "+student+"</font>"
        context= {'data': status}
        return render(request, 'EmployeeScreen.html', context)

def AcceptFee(request):
    if request.method == 'GET':
        output = '<tr><td><font size="3" color="black">Choose&nbsp;Student&nbsp;ID</td><td><select name="t1">'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select student_id from student")
            rows = cur.fetchall()
            for row in rows:
                output += '<option value="'+row[0]+'">'+row[0]+'</option>'
        output += "</select></td></tr>"
        if dept == "Accounts":
            output += '<tr><td><font size="3" color="black"><b>Tution&nbsp;Fee</b></td><td><input name="t2" type="number" size="20"/></td></td></tr>'            
        if dept == "Library":
            output += '<tr><td><font size="3" color="black"><b>Library&nbsp;Fee</b></td><td><input name="t2" type="number" size="20"/></td></td></tr>'	
        if dept == "Hostel":
            output += '<tr><td><font size="3" color="black"><b>Hostel&nbsp;Fee</b></td><td><input name="t2" type="number" size="20"/></td></td></tr>'
        if dept == "Exam Fee Dept":
            output += '<tr><td><font size="3" color="black"><b>Exam&nbsp;Fee</b></td><td><input name="t2" type="number" size="20"/></td></td></tr>'
        if dept == "HOD Lab Returns":
            output += '<tr><td><font size="3" color="black"><b>Lab&nbsp;Returns&nbsp;Fee</b></td><td><input name="t2" type="number" size="20"/></td></td></tr>'
        context= {'data1': output}    
        return render(request, 'AcceptFee.html', context)

def UpdateFeeAction(request):
    if request.method == 'POST':
        global uname, dept
        student = request.POST.get('t1', False)
        fee = request.POST.get('t2', False)
        year = request.POST.get('t3', False)
        column = ""
        if dept == "Accounts":
            column = 'tution_fee'
        if dept == "Library":
            column = 'library_fee'	
        if dept == "Hostel":
            column = 'hostel_fee'
        if dept == "Exam Fee Dept":
            column = 'exam_fee'
        if dept == "HOD Lab Returns":
            column = 'lab_hod_fee'
        query = "update student set "+column+" = "+column+" + "+fee+" where student_id='"+student+"' and course_year='"+year+"'"
        db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        db_cursor = db_connection.cursor()
        db_cursor.execute(query)
        db_connection.commit()
        status = "<font size=3 color=red>Database error occured</font>"
        if db_cursor.rowcount == 1:
            status = "<font size=3 color=blue>Selected student fee successfully updated</font>"
        context= {'data': status}
        return render(request, 'EmployeeScreen.html', context)

def UpdateFee(request):
    if request.method == 'GET':
        output = '<tr><td><font size="3" color="black">Choose&nbsp;Student&nbsp;ID</td><td><select name="t1">'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select student_id from student")
            rows = cur.fetchall()
            for row in rows:
                output += '<option value="'+row[0]+'">'+row[0]+'</option>'
        output += "</select></td></tr>"
        if dept == "Accounts":
            output += '<tr><td><font size="3" color="black"><b>Tution&nbsp;Fee</b></td><td><input name="t2" type="number" size="20"/></td></td></tr>'
        if dept == "Library":
            output += '<tr><td><font size="3" color="black"><b>Library&nbsp;Fee</b></td><td><input name="t2" type="number" size="20"/></td></td></tr>'	
        if dept == "Hostel":
            output += '<tr><td><font size="3" color="black"><b>Hostel&nbsp;Fee</b></td><td><input name="t2" type="number" size="20"/></td></td></tr>'
        if dept == "Exam Fee Dept":
            output += '<tr><td><font size="3" color="black"><b>Exam&nbsp;Fee</b></td><td><input name="t2" type="number" size="20"/></td></td></tr>'
        if dept == "HOD Lab Returns":
            output += '<tr><td><font size="3" color="black"><b>Lab&nbsp;Returns&nbsp;Fee</b></td><td><input name="t2" type="number" size="20"/></td></td></tr>'
        context= {'data1': output}    
        return render(request, 'UpdateFee.html', context)

def EmployeeLogin(request):
    if request.method == 'GET':
       return render(request, 'EmployeeLogin.html', {})

def AdminLogin(request):
    if request.method == 'GET':
       return render(request, 'AdminLogin.html', {})    

def StudentLogin(request):
    if request.method == 'GET':
       return render(request, 'StudentLogin.html', {})

def AddEmployee(request):
    if request.method == 'GET':
       return render(request, 'AddEmployee.html', {})

def AddStudent(request):
    if request.method == 'GET':
       return render(request, 'AddStudent.html', {})    

def index(request):
    if request.method == 'GET':
        return render(request, 'index.html', {})   

def AdminLoginAction(request):
    if request.method == 'POST':
        global uname
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        if username == 'admin' and password == 'admin':
            context= {'data':'welcome '+username}
            return render(request, 'AdminScreen.html', context)
        else:
            context= {'data':'login failed'}
            return render(request, 'AdminLogin.html', context)

def EmployeeLoginAction(request):
    if request.method == 'POST':
        global uname, dept
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        role = request.POST.get('t3', False)
        index = 0
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        with con:    
            cur = con.cursor()
            cur.execute("select username, password FROM employees where username='"+username+"' and password='"+password+"' and user_role='"+role+"'")
            rows = cur.fetchall()
            for row in rows:
                uname = username
                dept = role
                index = 1
                break		
        if index == 1:
            context= {'data':'welcome '+username}
            return render(request, 'EmployeeScreen.html', context)
        else:
            context= {'data':'login failed'}
            return render(request, 'EmployeeLogin.html', context)        
    
def StudentLoginAction(request):
    if request.method == 'POST':
        global uname
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        index = 0
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        with con:    
            cur = con.cursor()
            cur.execute("select student_id, password FROM student")
            rows = cur.fetchall()
            for row in rows:
                if row[0] == username and password == row[1]:
                    uname = username
                    index = 1
                    break		
        if index == 1:
            context= {'data':'welcome '+username}
            return render(request, 'StudentScreen.html', context)
        else:
            context= {'data':'login failed'}
            return render(request, 'StudentLogin.html', context)

def ViewPaymentAction(request):
    if request.method == 'POST':
        global uname
        student = request.POST.get('t1', False)
        output = ''
        output+='<table border=1 align=center width=100%><tr><th><font size="3" color="black">Student ID</th><th><font size="3" color="black">Course Year</th>'
        output+='<th><font size="3" color="black">Department Fee</th><th><font size="3" color="black">Paid Amount</th>'
        output+='<th><font size="3" color="black">Payment Date</th></tr>'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select * from payments where student_id='"+student+"'")
            rows = cur.fetchall()
            for row in rows:
                output+='<tr>'
                output+='<td><font size="3" color="black">'+row[0]+'</td><td><font size="3" color="black">'+str(row[1])+'</td>'
                output+='<td><font size="3" color="black">'+row[2]+'</td><td><font size="3" color="black">'+row[3]+'</td>'
                output+='<td><font size="3" color="black">'+row[4]+'</td></tr>'
        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'AdminScreen.html', context)

def ViewPayments(request):
    if request.method == 'GET':
        output = '<tr><td><font size="3" color="black">Choose&nbsp;Student&nbsp;ID</td><td><select name="t1">'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select student_id from student")
            rows = cur.fetchall()
            for row in rows:
                output += '<option value="'+row[0]+'">'+row[0]+'</option>'
        output += "</select></td></tr>"
        context= {'data1':output}
        return render(request, 'ViewPayments.html', context)

def ViewEmployees(request):
    if request.method == 'GET':
        output = ''
        output+='<table border=1 align=center width=100%><tr><th><font size="3" color="black">Employee Name</th><th><font size="3" color="black">Gender</th>'
        output+='<th><font size="3" color="black">Contact No</th><th><font size="3" color="black">Email ID</th>'
        output+='<th><font size="3" color="black">Qualification</th><th><font size="3" color="black">Experience</th>'
        output+='<th><font size="3" color="black">User Dept Role</th>'
        output+='<th><font size="3" color="black">Username</th><th><font size="3" color="black">Password</th></tr>'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select * from employees")
            rows = cur.fetchall()
            for row in rows:
                output+='<tr>'
                output+='<td><font size="3" color="black">'+row[0]+'</td><td><font size="3" color="black">'+str(row[1])+'</td>'
                output+='<td><font size="3" color="black">'+row[2]+'</td><td><font size="3" color="black">'+row[3]+'</td>'
                output+='<td><font size="3" color="black">'+row[4]+'</td><td><font size="3" color="black">'+row[5]+'</td>'
                output+='<td><font size="3" color="black">'+row[6]+'</td>'
                output+='<td><font size="3" color="black">'+row[7]+'</td>'
                output+='<td><font size="3" color="black">'+row[8]+'</td></tr>'
        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'AdminScreen.html', context)    

def AddEmployeeAction(request):
    if request.method == 'POST':
        emp_name = request.POST.get('t1', False)
        gender = request.POST.get('t2', False)
        contact = request.POST.get('t3', False)
        email = request.POST.get('t4', False)
        qualification = request.POST.get('t5', False)
        experience = request.POST.get('t6', False)
        role = request.POST.get('t7', False)
        username = request.POST.get('t8', False)
        password = request.POST.get('t9', False)
        status = "none"
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        with con:    
            cur = con.cursor()
            cur.execute("select username FROM employees")
            rows = cur.fetchall()
            for row in rows:
                if row[0] == username:
                    status = "Username already exists"
                    break
        if status == "none":
            db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
            db_cursor = db_connection.cursor()
            student_sql_query = "INSERT INTO employees VALUES('"+emp_name+"','"+gender+"','"+contact+"','"+email+"','"+qualification+"','"+experience+"','"+role+"','"+username+"','"+password+"')"
            db_cursor.execute(student_sql_query)
            db_connection.commit()
            print(db_cursor.rowcount, "Record Inserted")
            if db_cursor.rowcount == 1:
                status = "<font size=3 color=blue>Employee details added with User Role as "+role+"</font>"
        context= {'data': status}
        return render(request, 'AddEmployee.html', context)

def AddStudentAction(request):
    if request.method == 'POST':
        student = request.POST.get('t1', False)
        gender = request.POST.get('t2', False)
        contact = request.POST.get('t3', False)
        email = request.POST.get('t4', False)
        course = request.POST.get('t5', False)
        year = request.POST.get('t6', False)
        tution = request.POST.get('t7', False)
        password = request.POST.get('t8', False)
        library = request.POST.get('t9', False)
        hostel = request.POST.get('t10', False)
        exam = request.POST.get('t11', False)
        hod = request.POST.get('t12', False)
        status = "<font size=3 color=red>Database error occured</font>"
        student_id = student[0:4]+str(random.randint(1000, 9999))
        db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = 'root', database = 'nodue',charset='utf8')
        db_cursor = db_connection.cursor()
        student_sql_query = "INSERT INTO student VALUES('"+student_id+"','"+student+"','"+gender+"','"+contact+"','"+email+"','"+course+"','"+year+"','"+password+"','"+library+"','"+hostel+"','"+tution+"','"+exam+"','"+hod+"')"
        db_cursor.execute(student_sql_query)
        db_connection.commit()
        print(db_cursor.rowcount, "Record Inserted")
        if db_cursor.rowcount == 1:
            status = "<font size=3 color=blue>Student details added with Student ID as "+student_id+"</font>"
        context= {'data': status}
        return render(request, 'AddStudent.html', context)
    
