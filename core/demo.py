import pymupdf

DEMOS = {
    "Secret Santa — sample rules": [
        "Teams must have 1 to 3 members. Solo participation is allowed. Participants must create a new GitHub repository.",
        "Past projects are prohibited. Participants must provide a repository link and a live demo link. Submissions close on 1 January at 11:59 PM."
    ],
    "Conflicting competition policy — fictional": [
        "Team size must be at least 4 members. Applications must have at most 5 pages.",
        "Team size must be at most 3 members. Applications must have at least 7 pages."
    ],
    "Conditional rules — fictional": [
        "Teams must have at most 3 members. Teams may have at least 4 members if an organizer grants an exception.",
        "Attendance must be at least 75 percent. A project summary is required."
    ]
}

def demo_pages(name):
    return [{"page":i,"text":text} for i,text in enumerate(DEMOS[name],1)]

def demo_pdf(name):
    doc=pymupdf.open()
    for p in demo_pages(name):
        page=doc.new_page()
        page.insert_text((50,50),"Sample document; not official.",fontsize=12)
        result=page.insert_textbox(pymupdf.Rect(50,90,545,770),p["text"],fontsize=12)
        if result<0:
            doc.close()
            raise RuntimeError("Sample page overflow.")
    data=doc.tobytes()
    doc.close()
    return data
