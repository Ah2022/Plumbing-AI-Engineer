"""A single vector sheet drawn from the two-terminal model. PDF lengths use points."""
def draw_riser(path, model, solved):
    strokes=[]
    def note(x,y,text,size=13):
        t=text.replace("\\","\\\\").replace("(","\\(").replace(")","\\)")
        strokes.append(f"BT /F1 {size} Tf {x} {y} Td ({t}) Tj ET")
    def line(x,y,xx,yy):
        strokes.append(f"{x} {y} m {xx} {yy} l S")
    note(48,780,"Riverside Clinical Pavilion",25)
    note(48,754,"CW-01   /   DOMESTIC WATER RISER   /   TRAINING R1",12)
    note(48,725,"Hydraulic schematic. Elevations relative to break tank datum. NTS.",11)
    heights=[120,175,335,615]
    ys=dict(zip(["S","J","A","B"],heights))
    xs=dict(S=75,J=180,A=375,B=375)
    strokes.append("0.06 0.31 0.51 RG 3 w")
    for pipe in model["pipes"]:
        a,b=pipe["from_node"],pipe["to_node"]
        line(xs[a],ys[a],xs[a],ys[b])
        line(xs[a],ys[b],xs[b],ys[b])
    for n in model["nodes"]:
        key=n["id"]
        x,y=xs[key],ys[key]
        strokes.append(f"{x-3} {y-3} 6 6 re f")
        note(x+8,y+10,f"{key}   +{n['elevation_m']:g} m")
    note(53,92,"S  Break tank and pump")
    note(215,190,"J  Riser junction")
    note(219,357,"P1  DN50 / 46 mm bore / 45 m")
    note(219,637,"P2  DN40 / 36 mm bore / 60 m")
    note(57,225,"P0  DN63 / 58 mm bore / 35 m",11)
    for t in solved["terminals"]:
        y=ys[t["terminal_id"]]-32
        note(216,y,f"Pumped pressure margin {t['margin_m']:+.2f} m",12)
    note(48,52,"Study flows: clinic A 2.0 L/s, upper ward B 1.5 L/s, plant main 3.5 L/s.",11)
    stream="\n".join(strokes).encode("ascii")
    objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length "+str(len(stream)).encode()+b" >>\nstream\n"+stream+b"\nendstream"]
    buf=bytearray(b"%PDF-1.4\n")
    offsets=[0]
    for i,obj in enumerate(objects,1):
        offsets.append(len(buf))
        buf.extend(f"{i} 0 obj\n".encode()+obj+b"\nendobj\n")
    start=len(buf)
    trailer="xref\n0 6\n0000000000 65535 f \n"+"".join(f"{x:010d} 00000 n \n" for x in offsets[1:])
    buf.extend((trailer+f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n").encode())
    path.write_bytes(buf)

