import os,secrets,time,hmac,threading
from collections import defaultdict,deque
from datetime import datetime,timezone
from flask import Flask,request,jsonify,session,send_from_directory,abort
app=Flask(__name__,static_folder=None)
app.secret_key=os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(MAX_CONTENT_LENGTH=16384,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE="Strict",SESSION_COOKIE_SECURE=os.environ.get("RENDER")=="true")
password=os.environ.get("ADMIN_PASSWORD","")
lock=threading.RLock()
questions=[]; announcements=[]; opened=True
started=datetime.now(timezone.utc).isoformat()
limits=defaultdict(deque)
def stamp(): return datetime.now(timezone.utc).isoformat()
def rate(key,n,seconds):
    now=time.monotonic()
    with lock:
        q=limits[key]
        while q and q[0]<now-seconds:q.popleft()
        if len(q)>=n:abort(429)
        q.append(now)
def admin():
    if not session.get("admin"):abort(403)
def text(data,key,n):
    v=data.get(key)
    if not isinstance(v,str) or not v.strip() or len(v)>n:abort(400)
    return v.strip()
@app.before_request
def guard():
    if request.path.startswith("/api/"):
        if "csrf" not in session:session["csrf"]=secrets.token_urlsafe(24)
        if request.method=="POST":
            if not hmac.compare_digest(request.headers.get("X-CSRF-Token",""),session["csrf"]):abort(403)
@app.after_request
def headers(r):
    r.headers["X-Content-Type-Options"]="nosniff"
    r.headers["Referrer-Policy"]="same-origin"
    r.headers["X-Frame-Options"]="DENY"
    if request.path.startswith("/api/"):r.headers["Cache-Control"]="no-store"
    return r
@app.errorhandler(400)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(429)
@app.errorhandler(503)
def err(e):return jsonify(error={400:"Invalid input",403:"Not authorized; sign in or reload",404:"Not found",429:"Too many requests; wait and retry",503:"Administrator password not configured"}[e.code]),e.code
@app.get("/healthz")
def health():return jsonify(ok=True)
@app.get("/api/session")
def identity():
    if "learner" not in session:session["learner"]=secrets.token_urlsafe(24)
    return jsonify(csrf=session["csrf"],admin=bool(session.get("admin")),started=started,temporary=True)
@app.post("/api/login")
def login():
    if not password:abort(503)
    rate(("login",request.remote_addr),10,900)
    d=request.get_json(silent=True) or {}
    supplied=d.get("password","")
    if not isinstance(supplied,str) or not hmac.compare_digest(supplied,password):abort(403)
    session["admin"]=True
    return jsonify(ok=True)
@app.post("/api/logout")
def logout():
    session.pop("admin",None)
    return jsonify(ok=True)
@app.get("/api/state")
def state():
    with lock:
        own=[q.copy() for q in questions if session.get("admin") or q["owner"]==session.get("learner")]
        for q in own:q.pop("owner",None)
        return jsonify(questions=own,announcements=announcements,questions_open=opened,started=started)
@app.post("/api/questions")
def ask():
    if not session.get("learner"):abort(403)
    rate(("ask",session["learner"]),10,60)
    d=request.get_json(silent=True) or {}
    topic=text(d,"topic",120);question=text(d,"question",2000)
    with lock:
        if not opened: return jsonify(error="Questions are closed"),409
        if len(questions)>=5000:return jsonify(error="Question capacity reached; contact faculty"),409
        questions.append(dict(id=secrets.token_hex(12),owner=session["learner"],topic=topic,question=question,answer="",status="unanswered",created_at=stamp()))
    return jsonify(ok=True),201
@app.post("/api/reply")
def reply():
    d=request.get_json(silent=True) or {}
    answer=d.get("answer","");status=d.get("status")
    if not isinstance(answer,str) or len(answer)>4000:abort(400)
    faculty=bool(session.get("admin"))
    if faculty and status not in ["unanswered","in progress","resolved"]:abort(400)
    with lock:
        q=next((q for q in questions if q["id"]==d.get("id")),None)
        if q is None:abort(404)
        if not faculty and (not session.get("learner") or q["owner"]!=session["learner"]):abort(403)
        if not faculty and not opened:return jsonify(error="Questions are closed"),409
        if not faculty and not answer.strip():abort(400)
        if answer.strip():
            rate(("message",session.get("learner")),30,60)
            messages=q.setdefault("messages",[])
            if len(messages)>=500:return jsonify(error="Thread limit reached"),409
            if not messages and q.get("answer"):
                messages.append(dict(role="faculty",text=q["answer"],created_at=q["created_at"]))
            messages.append(dict(role="faculty" if faculty else "learner",text=answer.strip(),created_at=stamp()))
            q["answer"]=answer.strip() if faculty else q.get("answer","")
            q["status"]=status if faculty else "unanswered"
        elif faculty:q["status"]=status
    return jsonify(ok=True)
@app.post("/api/offering")
def toggle():
    admin();d=request.get_json(silent=True) or {}
    if not isinstance(d.get("open"),bool):abort(400)
    global opened
    with lock:opened=d["open"]
    return jsonify(ok=True)
@app.post("/api/announcements")
def announce():
    admin();message=text(request.get_json(silent=True) or {},"message",2000)
    with lock:
        announcements.insert(0,dict(message=message,created_at=stamp()))
        del announcements[200:]
    return jsonify(ok=True)
@app.get("/api/export")
def export():
    admin()
    with lock:return jsonify(exported=stamp(),started=started,questions_open=opened,questions=[{k:v for k,v in q.items() if k!="owner"} for q in questions],announcements=announcements)
@app.get("/")
def home():return send_from_directory(app.root_path,"index.html")
@app.get("/<path:name>")
def static(name):
    allowed={"index.html","companion.html","prototype-v1.html","program.html","map.html","questions.html","control-room.html","control.js","control.css","control-config.js"}
    if name not in allowed and not ("/" not in name and name.lower().endswith((".png",".webp",".jpg",".jpeg",".svg"))):abort(404)
    return send_from_directory(app.root_path,name)
