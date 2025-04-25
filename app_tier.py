from model import face_recognition
from io import BytesIO
# from base64 import b64decode
import base64 as b64
import boto3
import json

sqs_req = 'https://sqs.us-east-1.amazonaws.com/975050269767/1230814262-req-queue'
sqs_res = 'https://sqs.us-east-1.amazonaws.com/975050269767/1230814262-resp-queue'

sqs_client = boto3.client('sqs', region_name = 'us-east-1')
s3_client = boto3.client('s3', region_name = 'us-east-1')
    
while True:

    messages = sqs_client.receive_message(QueueUrl = sqs_req,WaitTimeSeconds = 20,MaxNumberOfMessages = 1,VisibilityTimeout = 1)
    
    if('Messages' not in messages):
        continue

    message = messages['Messages'][0]
    message_body = message['Body']
    json_body = json.loads(message_body)
    file_name = json_body['filename']
    img = json_body['image']
    img_binary = b64.b64decode(bytes(img, encoding = 'utf-8'))
    img_bytes = BytesIO(img_binary)

    pred_value = face_recognition.face_match(img_bytes, 'model/data.pt')[0]
    return_body = json.dumps({'filename':file_name, 'prediction':pred_value})
    
    s3_client.put_object(Key = file_name + ".jpg",Body = img_binary,Bucket = '1230814262-in-bucket')
    s3_client.put_object(Key = file_name,Body = pred_value,Bucket = '1230814262-out-bucket')
    sqs_client.send_message(QueueUrl = sqs_res,MessageBody = return_body)
    rect_hdl = message['ReceiptHandle']
    sqs_client.delete_message(QueueUrl = sqs_req,ReceiptHandle = rect_hdl)