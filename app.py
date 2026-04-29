from flask import Flask, jsonify, request
from prometheus_client import Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST
from datetime import datetime
import smtplib
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)

REQUEST_COUNT   = Counter('request_count', 'Nombre total de requetes', ['endpoint'])
ETUDIANTS_TOTAL = Gauge('etudiants_total', 'Nombre total d etudiants')
PAGE_VISITS     = Counter('page_visits_total', 'Nombre de visites de la page')

# Configuration Gmail
GMAIL_USER     = "ellaassoumoujusterenaric@gmail.com"
GMAIL_PASSWORD = "hqnv hrsx azxj onzz"
GMAIL_TO       = "renaryella2003@gmail.com"

etudiants = []
historique = []
next_id = 1

def envoyer_email(sujet, contenu_html):
    def send():
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = sujet
            msg['From']    = GMAIL_USER
            msg['To']      = GMAIL_TO
            msg.attach(MIMEText(contenu_html, 'html'))
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(GMAIL_USER, GMAIL_PASSWORD)
                server.sendmail(GMAIL_USER, GMAIL_TO, msg.as_string())
            print(f"[EMAIL] Envoye : {sujet}")
        except Exception as e:
            print(f"[EMAIL] Erreur : {e}")
    threading.Thread(target=send).start()

def email_ajout(etudiant):
    sujet = f"[LP-DAR] Nouvel etudiant ajoute — {etudiant['prenom']} {etudiant['nom']}"
    html = f"""
    <div style="font-family: 'Segoe UI', sans-serif; max-width: 520px; margin: 0 auto; background: #0d1117; color: #e6edf3; border-radius: 12px; overflow: hidden; border: 1px solid #30363d;">
        <div style="background: #161b22; padding: 24px 28px; border-bottom: 1px solid #30363d;">
            <div style="font-size: 18px; font-weight: 800; color: #e6edf3; letter-spacing: -0.5px;">
                LP-DAR <span style="color: #2f81f7;">Platform</span>
            </div>
            <div style="font-size: 11px; color: #8b949e; margin-top: 2px; letter-spacing: 1px; text-transform: uppercase;">DevOps v1.0 — Notification automatique</div>
        </div>
        <div style="padding: 28px;">
            <div style="display: inline-block; background: rgba(63,185,80,.15); border: 1px solid rgba(63,185,80,.35); color: #3fb950; font-size: 11px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; padding: 4px 12px; border-radius: 4px; margin-bottom: 20px;">
                Ajout etudiant
            </div>
            <div style="font-size: 20px; font-weight: 700; color: #e6edf3; margin-bottom: 20px;">
                {etudiant['prenom']} {etudiant['nom']} a ete ajoute
            </div>
            <table style="width: 100%; border-collapse: collapse; font-size: 13px;">
                <tr style="border-bottom: 1px solid #21262d;">
                    <td style="padding: 10px 0; color: #8b949e; width: 120px;">ID</td>
                    <td style="padding: 10px 0; color: #e6edf3; font-family: monospace; font-weight: 700;">#{str(etudiant['id']).zfill(3)}</td>
                </tr>
                <tr style="border-bottom: 1px solid #21262d;">
                    <td style="padding: 10px 0; color: #8b949e;">Nom</td>
                    <td style="padding: 10px 0; color: #e6edf3; font-weight: 600;">{etudiant['nom']}</td>
                </tr>
                <tr style="border-bottom: 1px solid #21262d;">
                    <td style="padding: 10px 0; color: #8b949e;">Prenom</td>
                    <td style="padding: 10px 0; color: #e6edf3;">{etudiant['prenom']}</td>
                </tr>
                <tr style="border-bottom: 1px solid #21262d;">
                    <td style="padding: 10px 0; color: #8b949e;">Filiere</td>
                    <td style="padding: 10px 0;">
                        <span style="background: rgba(47,129,247,.15); color: #2f81f7; border: 1px solid rgba(47,129,247,.3); padding: 2px 10px; border-radius: 4px; font-size: 11px; font-weight: 700;">{etudiant['filiere']}</span>
                    </td>
                </tr>
                <tr>
                    <td style="padding: 10px 0; color: #8b949e;">Heure</td>
                    <td style="padding: 10px 0; color: #e6edf3; font-family: monospace;">{datetime.now().strftime("%d/%m/%Y a %H:%M:%S")}</td>
                </tr>
            </table>
            <div style="margin-top: 24px; padding: 14px; background: #161b22; border-radius: 8px; border: 1px solid #30363d; font-size: 12px; color: #8b949e;">
                Total etudiants apres ajout : <strong style="color: #2f81f7;">{len(etudiants)}</strong>
            </div>
        </div>
        <div style="padding: 16px 28px; border-top: 1px solid #30363d; font-size: 11px; color: #6e7681; text-align: center;">
            LP-DAR Platform — Infrastructure DevOps © 2025 — Notification automatique
        </div>
    </div>
    """
    envoyer_email(sujet, html)

def email_suppression(etudiant):
    sujet = f"[LP-DAR] Etudiant supprime — {etudiant['prenom']} {etudiant['nom']}"
    html = f"""
    <div style="font-family: 'Segoe UI', sans-serif; max-width: 520px; margin: 0 auto; background: #0d1117; color: #e6edf3; border-radius: 12px; overflow: hidden; border: 1px solid #30363d;">
        <div style="background: #161b22; padding: 24px 28px; border-bottom: 1px solid #30363d;">
            <div style="font-size: 18px; font-weight: 800; color: #e6edf3; letter-spacing: -0.5px;">
                LP-DAR <span style="color: #2f81f7;">Platform</span>
            </div>
            <div style="font-size: 11px; color: #8b949e; margin-top: 2px; letter-spacing: 1px; text-transform: uppercase;">DevOps v1.0 — Notification automatique</div>
        </div>
        <div style="padding: 28px;">
            <div style="display: inline-block; background: rgba(248,81,73,.12); border: 1px solid rgba(248,81,73,.35); color: #f85149; font-size: 11px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; padding: 4px 12px; border-radius: 4px; margin-bottom: 20px;">
                Suppression etudiant
            </div>
            <div style="font-size: 20px; font-weight: 700; color: #e6edf3; margin-bottom: 20px;">
                {etudiant['prenom']} {etudiant['nom']} a ete supprime
            </div>
            <table style="width: 100%; border-collapse: collapse; font-size: 13px;">
                <tr style="border-bottom: 1px solid #21262d;">
                    <td style="padding: 10px 0; color: #8b949e; width: 120px;">ID</td>
                    <td style="padding: 10px 0; color: #e6edf3; font-family: monospace; font-weight: 700;">#{str(etudiant['id']).zfill(3)}</td>
                </tr>
                <tr style="border-bottom: 1px solid #21262d;">
                    <td style="padding: 10px 0; color: #8b949e;">Nom</td>
                    <td style="padding: 10px 0; color: #e6edf3; font-weight: 600;">{etudiant['nom']}</td>
                </tr>
                <tr style="border-bottom: 1px solid #21262d;">
                    <td style="padding: 10px 0; color: #8b949e;">Prenom</td>
                    <td style="padding: 10px 0; color: #e6edf3;">{etudiant['prenom']}</td>
                </tr>
                <tr style="border-bottom: 1px solid #21262d;">
                    <td style="padding: 10px 0; color: #8b949e;">Filiere</td>
                    <td style="padding: 10px 0;">
                        <span style="background: rgba(47,129,247,.15); color: #2f81f7; border: 1px solid rgba(47,129,247,.3); padding: 2px 10px; border-radius: 4px; font-size: 11px; font-weight: 700;">{etudiant['filiere']}</span>
                    </td>
                </tr>
                <tr>
                    <td style="padding: 10px 0; color: #8b949e;">Heure</td>
                    <td style="padding: 10px 0; color: #e6edf3; font-family: monospace;">{datetime.now().strftime("%d/%m/%Y a %H:%M:%S")}</td>
                </tr>
            </table>
            <div style="margin-top: 24px; padding: 14px; background: #161b22; border-radius: 8px; border: 1px solid #30363d; font-size: 12px; color: #8b949e;">
                Total etudiants restants : <strong style="color: #f85149;">{len(etudiants)}</strong>
            </div>
        </div>
        <div style="padding: 16px 28px; border-top: 1px solid #30363d; font-size: 11px; color: #6e7681; text-align: center;">
            LP-DAR Platform — Infrastructure DevOps © 2025 — Notification automatique
        </div>
    </div>
    """
    envoyer_email(sujet, html)

@app.route('/')
def home():
    PAGE_VISITS.inc()
    REQUEST_COUNT.labels(endpoint='/').inc()
    return open('/app/templates/index.html').read()

@app.route('/api/etudiants', methods=['GET'])
def get_etudiants():
    REQUEST_COUNT.labels(endpoint='GET /api/etudiants').inc()
    return jsonify({"status": "success", "count": len(etudiants), "data": etudiants})

@app.route('/api/etudiants', methods=['POST'])
def add_etudiant():
    global next_id
    REQUEST_COUNT.labels(endpoint='POST /api/etudiants').inc()
    data = request.get_json()
    if not data or not data.get('nom') or not data.get('prenom'):
        return jsonify({"error": "nom et prenom requis"}), 400
    etudiant = {
        "id":      next_id,
        "nom":     data['nom'],
        "prenom":  data['prenom'],
        "filiere": data.get('filiere', 'DAR-A')
    }
    etudiants.append(etudiant)
    next_id += 1
    ETUDIANTS_TOTAL.set(len(etudiants))
    historique.append({
        "heure":   datetime.now().strftime("%H:%M:%S"),
        "date":    datetime.now().strftime("%d/%m/%Y"),
        "action":  "AJOUT",
        "nom":     f"{etudiant['prenom']} {etudiant['nom']}",
        "filiere": etudiant['filiere']
    })
    email_ajout(etudiant)
    return jsonify({"status": "created", "data": etudiant}), 201

@app.route('/api/etudiants/<int:etudiant_id>', methods=['DELETE'])
def delete_etudiant(etudiant_id):
    global etudiants
    REQUEST_COUNT.labels(endpoint='DELETE /api/etudiants').inc()
    cible = next((e for e in etudiants if e['id'] == etudiant_id), None)
    if not cible:
        return jsonify({"error": "etudiant non trouve"}), 404
    etudiants = [e for e in etudiants if e['id'] != etudiant_id]
    ETUDIANTS_TOTAL.set(len(etudiants))
    historique.append({
        "heure":   datetime.now().strftime("%H:%M:%S"),
        "date":    datetime.now().strftime("%d/%m/%Y"),
        "action":  "SUPPRESSION",
        "nom":     f"{cible['prenom']} {cible['nom']}",
        "filiere": cible['filiere']
    })
    email_suppression(cible)
    return jsonify({"status": "deleted"}), 200

@app.route('/api/historique', methods=['GET'])
def get_historique():
    return jsonify({"status": "success", "data": list(reversed(historique))})

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
