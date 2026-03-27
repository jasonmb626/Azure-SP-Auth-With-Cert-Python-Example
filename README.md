# Azure-SP-Auth-With-Cert-Python-Example
A small example of how to set up and authenticate to an Azure Service Principal with certificate-based authentication and using standard Python (no Azure libs)

## Create a Service Principal/App registration in Azure

* Open the (Azure Portal)[portal.azure.com]
* In the Search Field Choose App registrations
* Click New registration
* Enter a name of your choice ex: SP-Auth-With-Cert-Python-Example
* Under supported account types Single tenant only - Default Directory is fine
* Do not enter a Redirect URI as this is only a small demo and not a web application
* Click Register

## Generate your certs

### One step
```sh
openssl req -x509 -newkey rsa:2048 -nodes -days 365 -keyout privatekey.pem -out public.crt -subj "/C=US/ST=Illinois/L=Chicago/O=jasonbrunelle.com/CN=jasonbrunelle.com"
```

### Or if preferred more granular control

```sh
openssl genrsa -out certificateprivate.key 2048 #Generate your private key with genrsa.
openssl req -new -key certificateprivate.key -out certificate.csr #Generate a certificate signing request (CSR)
openssl x509 -req -days 365 -in certificate.csr -signkey certificateprivate.key -out accesstokenwithcertificate.crt #Generate a self-signed certificate: 
openssl rsa -in certificateprivate.key -pubout -out certificatepublickey.pem #retrieve public key in PEM format from private key. 
```

When generating a certificate signing request (CSR -- step 2 above). You will be prompted to 
enter some information, such as your country, state, city, organization, and common name. 

## Upload your public certificate

Upload your public certificate into the application configuration under 'certificates and secrets'.

## Azure Key Vault

### Create it

### RBAC

### Create example secret

For the demo used example-key as key and example-secret as value

## Python Integration

TODO: Add notes?

## Sources used

https://learn.microsoft.com/en-us/answers/questions/1388776/how-to-get-access-token-using-certificate-based-au

https://stackoverflow.com/questions/50657463/how-to-obtain-value-of-x5t-using-certificate-credentials-for-application-authe

https://cryptography.io/en/latest/x509/reference/