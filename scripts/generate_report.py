import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from cassandra.cluster import Cluster
from pymongo import MongoClient

CASSANDRA_HOST = '127.0.0.1'
KEYSPACE = 'smart_city'
MONGO_URI = 'mongodb://127.0.0.1:27017/'
MONGO_DB = 'smart_city'

def get_cassandra_data():
    try:
        cluster = Cluster([CASSANDRA_HOST])
        session = cluster.connect(KEYSPACE)
        
        # Get counts
        sensors_count = session.execute("SELECT COUNT(*) FROM sensors").one()[0]
        readings_count = session.execute("SELECT COUNT(*) FROM sensor_readings").one()[0]
        
        # Get latest performance metrics
        perf_rows = session.execute("SELECT test_name, throughput FROM performance_metrics")
        perf_data = {}
        for row in perf_rows:
            perf_data[row.test_name] = round(row.throughput, 2)
            
        # Get consistency metrics
        cons_rows = session.execute("SELECT consistency_level, read_latency, write_latency FROM consistency_metrics")
        cons_data = {}
        for row in cons_rows:
            # -1.0 indicates failure
            w_lat = f"{row.write_latency:.4f}s" if row.write_latency >= 0 else "Failed (Unavailable)"
            r_lat = f"{row.read_latency:.4f}s" if row.read_latency >= 0 else "Failed (Unavailable)"
            cons_data[row.consistency_level] = {"write": w_lat, "read": r_lat}
            
        return sensors_count, readings_count, perf_data, cons_data
    except Exception as e:
        print(f"Error fetching from Cassandra: {e}")
        return 0, 0, {}, {}

def generate_pdf():
    sensors_count, readings_count, perf_data, cons_data = get_cassandra_data()
    
    doc = SimpleDocTemplate("Performance_Report.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    Story = []
    
    title_style = styles['Title']
    h2_style = styles['Heading2']
    normal_style = styles['Normal']
    
    Story.append(Paragraph("Smart City Performance Report", title_style))
    Story.append(Spacer(1, 12))
    
    # 1. Basic Stats
    Story.append(Paragraph("1. Data Overview", h2_style))
    Story.append(Paragraph(f"<b>Total Sensors:</b> {sensors_count}", normal_style))
    Story.append(Paragraph(f"<b>Total Readings:</b> {readings_count}", normal_style))
    Story.append(Spacer(1, 12))
    
    # 2. Performance (Cassandra vs MongoDB)
    Story.append(Paragraph("2. Throughput Analysis (Cassandra vs MongoDB)", h2_style))
    
    perf_table_data = [['Database / Operation', 'Throughput (records/sec)']]
    for test_name, throughput in perf_data.items():
        perf_table_data.append([test_name, str(throughput)])
        
    if len(perf_table_data) == 1:
        perf_table_data.append(['No data', 'No data'])
        
    t1 = Table(perf_table_data, colWidths=[250, 150])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    Story.append(t1)
    Story.append(Spacer(1, 12))
    
    # 3. Consistency Results
    Story.append(Paragraph("3. Consistency Testing Results", h2_style))
    Story.append(Paragraph("Note: In a single-node setup with Replication Factor=3, QUORUM and ALL will fail due to Unavailable nodes.", normal_style))
    Story.append(Spacer(1, 6))
    
    cons_table_data = [['Consistency Level', 'Write Latency', 'Read Latency']]
    # Order them
    levels = ['ONE', 'QUORUM', 'ALL']
    for level in levels:
        if level in cons_data:
            cons_table_data.append([level, cons_data[level]['write'], cons_data[level]['read']])
            
    if len(cons_table_data) == 1:
        cons_table_data.append(['No data', '', ''])
        
    t2 = Table(cons_table_data, colWidths=[150, 150, 150])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    Story.append(t2)
    Story.append(Spacer(1, 24))
    
    # 4. Screenshots
    Story.append(Paragraph("4. Dashboard Screenshots", h2_style))
    
    placeholder_style = ParagraphStyle(
        'Placeholder',
        parent=styles['Normal'],
        textColor=colors.gray,
        alignment=1, # Center
        spaceBefore=50,
        spaceAfter=50
    )
    
    # Draw a box for placeholder
    placeholder_data = [[Paragraph("<i>[Insert Dashboard Screenshots Here]</i>", placeholder_style)]]
    t3 = Table(placeholder_data, colWidths=[450], rowHeights=[200])
    t3.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOX', (0, 0), (-1, -1), 1, colors.gray),
        ('BACKGROUND', (0, 0), (-1, -1), colors.whitesmoke)
    ]))
    Story.append(t3)
    
    doc.build(Story)
    print("Report generated successfully as Performance_Report.pdf")

if __name__ == '__main__':
    print("Generating Performance Report...")
    generate_pdf()
