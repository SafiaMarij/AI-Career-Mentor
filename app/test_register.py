import requests

url="http://127.0.0.1:5000/api/register"

data={
    "email":"test@gmail.com",
    "password":"123456"
}

response=requests.post(url,json=data)

print(response.json())