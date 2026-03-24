import sys
from datetime import datetime, timedelta, timezone
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
import base64
import jwt
import requests

def get_x5t_base64_cert_fingerprint_for_azure(cert_file_path):
    """
    Reads an X.509 certificate from a file and returns its Base64url-encoded SHA-1 thumbprint of the X.509 certificate's DER encoding.
    
    Args:
        file_path (str): The path to the certificate file (PEM or DER).
        
    Returns:
        str: The certificate fingerprint in Base64 format.
    """
    with open(cert_file_path, "rb") as f:
        cert_data = f.read()
        
    try:
        # Attempt to load as PEM
        cert = x509.load_pem_x509_certificate(cert_data)
    except ValueError:
        # If PEM fails, attempt to load as DER
        cert = x509.load_der_x509_certificate(cert_data)
        
    fingerprint_bytes = cert.fingerprint(hashes.SHA256())
    # Convert the bytes object to base 64
    base64_fingerprint_bytes = base64.b64encode(fingerprint_bytes)
    return base64_fingerprint_bytes.decode("utf-8")


def load_private_key(private_key_path):
    with open(private_key_path, "rb") as f:
        cert_data = f.read()
    private_key = serialization.load_pem_private_key(cert_data, password=None) 
    return private_key


def generate_jwt(private_key, x5ts256, tenant_id, client_id):
    now = datetime.now(timezone.utc)
    payload = {
      "aud": f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token",
      "exp": (now + timedelta(hours=24)).timestamp(),
      "iss": client_id,
      "jti": "123456",
      "nbf": now.timestamp(),
      "sub": client_id
    }

    return jwt.encode(headers={"x5t#S256":x5ts256}, payload=payload, key=private_key, algorithm='RS256')


def get_kv_value(secret_name: str, access_token: str) -> str:
    ret = requests.get(
        "https://tst-kv-sp-kv.vault.azure.net/secrets/" + secret_name + '?api-version=2025-07-01',
        headers={
            "Authorization": "Bearer " + access_token
        }
    )
    res = ret.json()
    return res['value']


private_key_path = "/home/jason/certificateprivate.key"
private_key = load_private_key(private_key_path)
certificate_path = "/home/jason/accesstokenwithcertificate.crt"
x5ts256 = get_x5t_base64_cert_fingerprint_for_azure(certificate_path)
tenant_id = 'b61d2486-12f9-42a6-a98b-28d79410d72e'
client_id = 'df4c1803-5049-45b0-bb59-8c63d6ecf6ac'
scope = 'cfa8b339-82a2-471a-a3c9-0fc0be7a4093'

assertion_jwt = generate_jwt(private_key, x5ts256, tenant_id, client_id)

ret = requests.post(f'https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token',
    headers={
        "Content-Type": "application/x-www-form-urlencoded"
    },
    data={
        "grant_type": "client_credentials",
        "client_id": client_id,
        "scope": scope + "/.default",
        "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
        "client_assertion": assertion_jwt
    })

res = ret.json()
access_token = res['access_token']

value = get_kv_value('example-key', access_token)
print(value)