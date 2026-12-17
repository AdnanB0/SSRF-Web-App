from flask import Flask
app = Flask(__name__)

@app.route('/')
def admin_panel():
    return '''
    <h1>CorpNet Internal Administration Panel</h1>
    <p><strong>WARNING: Authorized Personnel Only</strong></p>
    <hr>
    <h3>System Credentials</h3>
    <p>Database Host: 10.0.0.5</p>
    <p>Database User: prod_admin</p>
    <p>Database Password: C0rpS3cur3Pass!</p>
    <hr>
    <h3>Internal API Keys</h3>
    <p>Stripe Secret Key: sk_live_fakekey123456</p>
    <p>SendGrid API Key: SG.fakekey.abcdefgh</p>
    <hr>
    <h3>Employee Records</h3>
    <p>HR Database Backup: /var/backups/employees_2026.sql</p>
    '''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)