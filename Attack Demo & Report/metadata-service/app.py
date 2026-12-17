from flask import Flask, jsonify
app = Flask(__name__)

# Simulates the AWS Instance Metadata Service (IMDS)
# In real AWS, every EC2 instance can reach this IP
# to retrieve IAM credentials, instance info, etc.
# Real attackers use SSRF to hit this exact endpoint

@app.route('/latest/meta-data/')
def metadata_root():
    return '''instance-id
instance-type
iam/
hostname
local-ipv4
'''

@app.route('/latest/meta-data/instance-id')
def instance_id():
    return "i-0a1b2c3d4e5f67890"

@app.route('/latest/meta-data/hostname')
def hostname():
    return "ip-10-0-1-42.ec2.internal"

@app.route('/latest/meta-data/iam/')
def iam_root():
    return "security-credentials/"

@app.route('/latest/meta-data/iam/security-credentials/')
def credentials_root():
    return "CorpNet-EC2-AdminRole"

@app.route('/latest/meta-data/iam/security-credentials/CorpNet-EC2-AdminRole')
def credentials():
    return jsonify({
        "Code": "Success",
        "Type": "AWS-HMAC",
        "AccessKeyId": "AKIAIOSFODNN7FAKEKEY",
        "SecretAccessKey": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYFAKESECRETKEY",
        "Token": "AQoDYXdzEJr//FAKETOKEN//",
        "Expiration": "2026-12-31T23:59:59Z"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)