from flask import Flask, request
import boto3
from base64 import b64encode
import json

sqs_req = 'https://sqs.us-east-1.amazonaws.com/975050269767/1230814262-req-queue'
sqs_res = 'https://sqs.us-east-1.amazonaws.com/975050269767/1230814262-resp-queue'

app = Flask(__name__)
sqs_client = boto3.client('sqs', region_name = 'us-east-1')

@app.route('/', methods=['POST'])
def request_handler():
    file = request.files['inputFile']

    image_base64 = b64encode(file.read()).decode('utf-8')
    file_name = file.filename.split('.')[0]

    msg_body = json.dumps({"filename":file_name, "image":image_base64})
    sqs_client.send_message(QueueUrl = sqs_req,MessageBody = msg_body)

    while True:
        messages = sqs_client.receive_message(QueueUrl = sqs_res,WaitTimeSeconds = 5,MaxNumberOfMessages = 10,VisibilityTimeout = 1)
        
        if('Messages' not in messages):
            continue

        for message in messages['Messages']:
            
            msg_body = message['Body']
            res_file_name = json.loads(msg_body)['filename']
            res_pred = json.loads(msg_body)['prediction']

            if file_name == res_file_name:
                rect_hdl = message['ReceiptHandle']
                sqs_client.delete_message(QueueUrl = sqs_res,ReceiptHandle = rect_hdl)
                return "{}:{}".format(res_file_name, res_pred)

if __name__ == '__main__':
    app.run(host = '0.0.0.0', port = 8000, threaded = True)
